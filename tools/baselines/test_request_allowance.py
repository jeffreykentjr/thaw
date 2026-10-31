"""Reserve a conservative bound before each actual SDK request, at zero cost."""
from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace

import pytest

from tools.baselines.llm_pricing import Price
from tools.baselines.request_allowance import AllowanceExhausted, RequestAllowance
from tools.baselines.llm_providers import MantleProvider, ProviderAllowanceExhausted, Usage

MODEL = 'openai.gpt-6-sol'
PRICE = Price(2.2, 11, .22, 2.75)


def request():
    return dict(model=MODEL, input=[dict(role='user', content='choose one action')],
                tools=[], max_output_tokens=100)


def test_reservation_precedes_requests_and_has_no_floating_point_overshoot():
    body = request()
    sample = RequestAllowance(1, PRICE)
    first = sample.reserve(body)
    cap = sample.reserved * 3
    budget = RequestAllowance(str(cap), PRICE)
    for _ in range(3):
        budget.reserve(body)
    assert budget.reserved == cap
    with pytest.raises(AllowanceExhausted):
        budget.reserve(body)
    assert budget.attempts == 3
    assert Decimal(str(budget.snapshot()['cumulative_reserved_upper_usd'])) <= cap
    assert first['input_token_upper_bound'] > len('choose one action')


def test_hidden_reasoning_is_bounded_by_previously_generated_output():
    budget = RequestAllowance(1, PRICE)
    reservation = budget.reserve(request())
    budget.observe(reservation, Usage(prompt_tokens=20, completion_tokens=80, reasoning_tokens=70),
                   served_matches=True, output_ids=['reasoning1'])
    body = request()
    body['input'].append(dict(type='reasoning', id='reasoning1', summary=[]))
    second = budget.reserve(body)
    fresh = RequestAllowance(1, PRICE)
    fresh.known_output_ids.add('reasoning1')
    assert second['input_token_upper_bound'] == fresh.reserve(body)['input_token_upper_bound'] + 80


@pytest.mark.parametrize('damage', ['previous', 'external_reasoning', 'image', 'tool_image', 'builtin', 'uncapped'])
def test_incomplete_or_nontext_requests_are_refused_before_reservation(damage):
    body = request()
    if damage == 'previous': body['previous_response_id'] = 'unknown'
    elif damage == 'external_reasoning': body['input'].append(dict(type='reasoning', id='unknown'))
    elif damage == 'image': body['input'][0]['content'] = [dict(type='input_image', image_url='url')]
    elif damage == 'tool_image': body['input'] = [dict(type='function_call_output', output=[])]
    elif damage == 'builtin': body['tools'] = [dict(type='web_search')]
    else: body['max_output_tokens'] = None
    budget = RequestAllowance(1, PRICE)
    with pytest.raises(AllowanceExhausted): budget.reserve(body)
    assert budget.attempts == 0 and budget.reserved == 0


@pytest.mark.parametrize('usage,match', [
    (None, True), (Usage(prompt_tokens=-1), True), (Usage(completion_tokens=101), True),
    (Usage(prompt_tokens=0, completion_tokens=1), True),
    (Usage(prompt_tokens=10, cached_tokens=8, cache_write_tokens=8), True),
    (Usage(prompt_tokens=10, completion_tokens=1, reasoning_tokens=2), True),
    (Usage(prompt_tokens=999999), True), (Usage(prompt_tokens=10), False),
])
def test_unverifiable_responses_halt_all_later_requests(usage, match):
    budget = RequestAllowance(1, PRICE)
    reserved = budget.reserve(request())
    assert budget.observe(reserved, usage, served_matches=match)
    with pytest.raises(AllowanceExhausted): budget.reserve(request())
    assert budget.attempts == 1


def test_failed_request_keeps_its_allowance_and_prevents_another_sdk_attempt():
    budget = RequestAllowance(1, PRICE)
    budget.reserve(request())
    before = budget.reserved
    budget.failure()
    with pytest.raises(AllowanceExhausted): budget.reserve(request())
    assert budget.reserved == before


def provider(respond, limit=1):
    client = SimpleNamespace(responses=SimpleNamespace(create=respond))
    return MantleProvider(model=MODEL, profile='unused', client_factory=lambda: client,
        conversation_mode='stateless', reasoning_replay='by_id', cache_mode='off',
        context_budget_tokens=9000, max_output_tokens=100, request_allowance_usd=limit)


def response(text='ok', tokens=20):
    return SimpleNamespace(id='r1', model=MODEL, status='completed', output_text=text,
        output=[], incomplete_details=None,
        usage=SimpleNamespace(input_tokens=20, output_tokens=tokens))


def test_exhausted_allowance_calls_no_sdk_and_preserves_completed_summary_usage():
    calls = []
    p = None
    def respond(**kwargs):
        calls.append(deepcopy(kwargs))
        if len(calls) == 2:
            # The summary consumes the last permitted reservation; the normal
            # turn must not reach the SDK, and its summary must remain billable.
            p.request_allowance.limit = p.request_allowance.reserved
        return response('summary' if len(calls) == 2 else 'first')
    p = provider(respond)
    p.complete([dict(role='user', content='start')], [])
    p._compact_next = True
    with pytest.raises(ProviderAllowanceExhausted) as caught:
        p.complete([dict(role='user', content='continue')], [])
    assert len(calls) == 2
    assert caught.value.compaction_usage.prompt_tokens == 20
    assert caught.value.compaction_usage.completion_tokens == 20
    assert caught.value.compaction_meta['summary_served_model'] == MODEL
    assert caught.value.compaction_meta['request_allowance']['request_attempts'] == 2


def test_sdk_failure_does_not_automatically_spend_on_another_request():
    calls = []
    def fail(**kwargs):
        calls.append(kwargs)
        raise TimeoutError('unknown usage')
    p = provider(fail)
    from tools.baselines.llm_providers import ProviderRequestError
    with pytest.raises(ProviderRequestError): p.complete([dict(role='user', content='start')], [])
    with pytest.raises(ProviderAllowanceExhausted): p.complete([dict(role='user', content='start')], [])
    assert len(calls) == 1
