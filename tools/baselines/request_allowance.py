"""Conservative modeled allowances for fully supplied text Responses requests.

Reserve before each SDK attempt, including summaries and retries. By default,
reservations are never refunded. Opt-in settlement replaces a reservation with
the verified token cost exactly once; unknown usage retains the full hold. It relies on
text tokenization and the provider honoring its declared output and usage
contract; it does not reconcile an external invoice.
"""
from decimal import Decimal
import json


class AllowanceExhausted(RuntimeError):
    pass


class RequestAllowance:
    def __init__(self, limit_usd, price, *, settle_request_usage=False):
        if type(settle_request_usage) is not bool:
            raise ValueError('settle_request_usage must be a boolean')
        self.limit = Decimal(str(limit_usd))
        if not self.limit.is_finite() or self.limit <= 0:
            raise ValueError('request allowance must be positive and finite')
        self.input_prices = tuple(Decimal(str(value)) for value in (
            price.input_per_mtok, price.cache_read_per_mtok, price.cache_write_per_mtok))
        self.input_price = max(self.input_prices)
        self.output_price = Decimal(str(price.output_per_mtok))
        if any(not value.is_finite() or value < 0 for value in (*self.input_prices, self.output_price)):
            raise ValueError('request allowance requires finite nonnegative prices')
        self.reserved = Decimal(0)
        self.output_tokens = 0
        self.attempts = 0
        self.halted = None
        self.known_output_ids = set()
        self.known_encrypted_reasoning = {}
        self.settle_request_usage = bool(settle_request_usage)
        self.settled = Decimal(0)
        self.outstanding = {}
        self.settled_response_ids = set()

    @property
    def committed(self):
        return self.settled + sum(self.outstanding.values(), Decimal(0))

    def reserve(self, request):
        if self.halted:
            raise AllowanceExhausted(self.halted)
        if request.get('previous_response_id') or request.get('conversation'):
            raise AllowanceExhausted('request allowance requires fully supplied stateless history')
        cap = request.get('max_output_tokens')
        if type(cap) is not int or cap <= 0 or not isinstance(request.get('input'), list):
            raise AllowanceExhausted('request allowance needs explicit input and output limits')
        if any(tool.get('type') != 'function' for tool in request.get('tools', [])):
            raise AllowanceExhausted('request allowance supports custom function tools only')
        reasoning_ids = set()
        for item in request['input']:
            kind = item.get('type', 'message') if isinstance(item, dict) else None
            if kind == 'message':
                content = item.get('content')
                if not isinstance(content, str) and not (
                        isinstance(content, list) and all(isinstance(block, dict)
                        and block.get('type') in ('input_text', 'output_text')
                        and isinstance(block.get('text'), str) for block in content)):
                    raise AllowanceExhausted('request allowance accepts text content only')
            elif kind == 'reasoning':
                if item.get('id') not in self.known_output_ids:
                    raise AllowanceExhausted('unknown reasoning reference in request allowance')
                if item.get('id') in reasoning_ids:
                    raise AllowanceExhausted('request allowance needs unique by-ID reasoning references')
                encrypted = item.get('encrypted_content')
                # Mantle can attach ciphertext even in by-ID mode. Admit only
                # the unchanged field from that verified output, never an
                # external or altered encrypted history. Its bytes enter the
                # serialized bound; prior output also covers opaque replay.
                if 'encrypted_content' in item and (not isinstance(encrypted, str) or not encrypted
                        or self.known_encrypted_reasoning.get(item['id']) != encrypted):
                    raise AllowanceExhausted('encrypted reasoning differs from its verified provider output')
                reasoning_ids.add(item['id'])
            elif kind == 'function_call_output':
                if not isinstance(item.get('output'), str):
                    raise AllowanceExhausted('request allowance accepts text tool outputs only')
            elif kind == 'function_call':
                if not isinstance(item.get('arguments'), str):
                    raise AllowanceExhausted('request allowance needs serialized function arguments')
            else:
                raise AllowanceExhausted('unsupported input item in request allowance')
        # UTF-8 bytes conservatively bound byte-level text tokens. The extra
        # 4096 covers message/tool framing; all prior generated output covers
        # hidden reasoning replayed by ID. No image/file/built-in tool requests
        # or external item references are admitted by the caller.
        encoded = json.dumps(request, ensure_ascii=False, allow_nan=False, sort_keys=True).encode('utf-8')
        inputs = len(encoded) + 4096 + self.output_tokens
        bound = (self.input_price * inputs + self.output_price * cap) / Decimal(1000000)
        committed = self.committed if self.settle_request_usage else self.reserved
        if committed + bound > self.limit:
            self.halted = 'conservative request allowance exhausted before provider call'
            raise AllowanceExhausted(self.halted)
        self.reserved += bound
        self.attempts += 1
        reservation = dict(request_index=self.attempts, input_token_upper_bound=inputs,
                    output_token_limit=cap, reserved_upper_usd=float(bound),
                    cumulative_reserved_upper_usd=float(self.reserved),
                    allowance_usd=float(self.limit))
        if self.settle_request_usage:
            self.outstanding[self.attempts] = bound
            reservation.update(settle_request_usage=True,
                               prior_output_tokens=self.output_tokens,
                               settled_cost_usd=float(self.settled),
                               outstanding_reserved_upper_usd=float(sum(self.outstanding.values(), Decimal(0))),
                               committed_upper_usd=float(self.committed))
        return reservation

    def observe(self, reservation, usage, *, served_matches, output_ids=(), completed=True, response_id=None,
                output_items=()):
        if self.settle_request_usage and reservation.get('request_index') not in self.outstanding:
            self.halted = 'request allowance reservation was already settled or is unknown'
        elif self.settle_request_usage and completed is not True:
            self.halted = 'provider response was not completed'
        elif self.settle_request_usage and (not isinstance(response_id, str) or not response_id.strip()
                                           or response_id in self.settled_response_ids):
            self.halted = 'provider response ID is absent or was already settled'
        elif not served_matches:
            self.halted = 'served model is absent or differs from the requested model'
        elif usage is None:
            self.halted = 'provider response lacks usable token accounting'
        else:
            values = (usage.prompt_tokens, usage.completion_tokens, usage.cached_tokens,
                      usage.cache_write_tokens, usage.reasoning_tokens)
            if (any(type(value) is not int or value < 0 for value in values)
                    or usage.prompt_tokens == 0
                    or usage.cached_tokens + usage.cache_write_tokens > usage.prompt_tokens
                    or usage.reasoning_tokens > usage.completion_tokens
                    or usage.prompt_tokens > reservation['input_token_upper_bound']
                    or usage.completion_tokens > reservation['output_token_limit']):
                self.halted = 'provider token accounting violates the request allowance bound'
            else:
                if self.settle_request_usage:
                    uncached = usage.prompt_tokens - usage.cached_tokens - usage.cache_write_tokens
                    actual = (self.input_prices[0] * uncached
                              + self.input_prices[1] * usage.cached_tokens
                              + self.input_prices[2] * usage.cache_write_tokens
                              + self.output_price * usage.completion_tokens) / Decimal(1000000)
                    held = self.outstanding[reservation['request_index']]
                    if actual > held:
                        self.halted = 'verified token cost exceeds its request allowance reservation'
                        return self.halted
                    self.settled += actual
                    self.settled_response_ids.add(response_id)
                    del self.outstanding[reservation['request_index']]
                    reservation.update(settled_request_cost_usd=float(actual),
                                       committed_after_response_usd=float(self.committed))
                self.output_tokens += usage.completion_tokens
                self.known_output_ids.update(output_ids)
                for item in output_items:
                    if item.get('type') == 'reasoning' and item.get('id') in self.known_output_ids:
                        encrypted = item.get('encrypted_content')
                        if isinstance(encrypted, str) and encrypted:
                            self.known_encrypted_reasoning[item['id']] = encrypted
        return self.halted

    def failure(self):
        self.halted = 'provider request failed with unknown usage; allowance remains reserved'

    def snapshot(self):
        result = dict(allowance_usd=float(self.limit), cumulative_reserved_upper_usd=float(self.reserved),
                      request_attempts=self.attempts, halted=self.halted)
        if self.settle_request_usage:
            result.update(settle_request_usage=True, settled_cost_usd=float(self.settled),
                          outstanding_reserved_upper_usd=float(sum(self.outstanding.values(), Decimal(0))),
                          committed_upper_usd=float(self.committed), prior_output_tokens=self.output_tokens)
        return result
