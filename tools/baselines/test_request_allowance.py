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


def test_settlement_releases_unused_hold_but_never_exceeds_the_limit():
    sample = RequestAllowance(1, PRICE)
    bound = Decimal(str(sample.reserve(request())["reserved_upper_usd"]))
    budget = RequestAllowance(str(bound * 2), PRICE, settle_request_usage=True)
    usage = Usage(prompt_tokens=20, completion_tokens=1, cached_tokens=10)
    attempts = 0
    while True:
        try:
            reservation = budget.reserve(request())
        except AllowanceExhausted:
            break
        assert budget.committed <= budget.limit
        assert budget.observe(reservation, usage, served_matches=True, response_id=f"response-{attempts}") is None
        attempts += 1
        assert budget.committed == budget.settled
        assert budget.committed <= budget.limit
    assert attempts > 2
    assert budget.reserved > budget.limit
    expected = (Decimal('2.2') * 10 + Decimal('.22') * 10 + Decimal('11')) / Decimal(1000000)
    assert budget.settled == expected * attempts
    assert budget.snapshot()["outstanding_reserved_upper_usd"] == 0


@pytest.mark.parametrize("damage", ["missing", "mismatch", "zero_prompt", "overflow", "transport", "incomplete"])
def test_unverified_settlement_keeps_the_entire_hold(damage):
    budget = RequestAllowance(1, PRICE, settle_request_usage=True)
    reservation = budget.reserve(request())
    held = budget.committed
    usage = Usage(prompt_tokens=20, completion_tokens=1)
    if damage == "transport":
        budget.failure()
    else:
        if damage == "missing": usage = None
        elif damage == "zero_prompt": usage = Usage(prompt_tokens=0)
        elif damage == "overflow": usage = Usage(prompt_tokens=99999999)
        assert budget.observe(reservation, usage, served_matches=damage != "mismatch", completed=damage != "incomplete",
                              response_id="response-1")
    assert budget.committed == held
    assert budget.settled == 0
    with pytest.raises(AllowanceExhausted): budget.reserve(request())


def test_duplicate_settlement_cannot_release_a_second_hold():
    budget = RequestAllowance(1, PRICE, settle_request_usage=True)
    first = budget.reserve(request())
    budget.observe(first, Usage(prompt_tokens=20, completion_tokens=1), served_matches=True, response_id="response-1")
    second = budget.reserve(request())
    committed = budget.committed
    assert budget.observe(first, Usage(prompt_tokens=20, completion_tokens=1), served_matches=True, response_id="response-1")
    assert budget.committed == committed
    assert second["request_index"] in budget.outstanding


def test_duplicate_hidden_reasoning_references_are_refused():
    budget = RequestAllowance(1, PRICE)
    reservation = budget.reserve(request())
    budget.observe(reservation, Usage(prompt_tokens=20, completion_tokens=80), served_matches=True, output_ids=['r1'])
    body = request()
    body['input'] += [dict(type='reasoning', id='r1'), dict(type='reasoning', id='r1')]
    with pytest.raises(AllowanceExhausted, match='unique'):
        budget.reserve(body)


def test_sdk_capture_and_settlement_preserve_request_and_summary_identity():
    calls = []
    def respond(**body):
        calls.append(deepcopy(body))
        made = response('summary' if len(calls) == 2 else 'turn')
        made.id = f'actual-{len(calls)}'
        return made
    client = SimpleNamespace(responses=SimpleNamespace(create=respond))
    p = MantleProvider(model=MODEL, profile='unused', client_factory=lambda: client,
        conversation_mode='stateless', reasoning_replay='by_id', cache_mode='off',
        context_budget_tokens=9000, max_output_tokens=100, request_allowance_usd=1,
        settle_request_usage=True, capture_sdk_requests=True)
    first = p.complete([dict(role='user', content='start')], [])
    p._compact_next = True
    second = p.complete([dict(role='user', content='next')], [])
    assert len(calls) == 3
    assert first.request_meta['sdk_request'] == calls[0]
    assert second.request_meta['summary_sdk_request'] == calls[1]
    assert second.request_meta['sdk_request'] == calls[2]
    assert second.request_meta['summary_sdk_response']['id'] == 'actual-2'
    assert second.request_meta['sdk_response']['id'] == 'actual-3'
    assert second.request_meta['summary_sdk_response']['incomplete_details'] is None
    assert type(second.request_meta['compaction_wall_ns']) is int
    for name in ('sdk_request_timing', 'summary_sdk_request_timing'):
        span = second.request_meta[name]
        assert span['elapsed_ns'] == span['end_ns'] - span['start_ns'] >= 0
    assert p.request_allowance.committed == p.request_allowance.settled
    assert not p.request_allowance.outstanding


def test_incomplete_sdk_response_retains_full_hold_before_any_release():
    calls = []
    def respond(**body):
        calls.append(body)
        made = response()
        made.status = "incomplete"
        return made
    client = SimpleNamespace(responses=SimpleNamespace(create=respond))
    p = MantleProvider(model=MODEL, profile="unused", client_factory=lambda: client,
        conversation_mode="stateless", reasoning_replay="by_id", cache_mode="off",
        context_budget_tokens=9000, max_output_tokens=100, request_allowance_usd=1,
        settle_request_usage=True, capture_sdk_requests=True)
    first = p.complete([dict(role="user", content="start")], [])
    assert first.request_meta["request_allowance_error"] == "provider response was not completed"
    assert p.request_allowance.settled == 0
    assert p.request_allowance.committed == p.request_allowance.reserved > 0
    with pytest.raises(ProviderAllowanceExhausted):
        p.complete([dict(role="user", content="continue")], [])
    assert len(calls) == 1


@pytest.mark.parametrize("bad_id", [None, "", " ", "response-1"])
def test_missing_or_repeated_response_identity_retains_the_new_hold(bad_id):
    budget = RequestAllowance(1, PRICE, settle_request_usage=True)
    first = budget.reserve(request())
    assert budget.observe(first, Usage(prompt_tokens=20, completion_tokens=1),
                          served_matches=True, response_id="response-1") is None
    second = budget.reserve(request())
    before = budget.committed
    assert budget.observe(second, Usage(prompt_tokens=20, completion_tokens=1),
                          served_matches=True, response_id=bad_id)
    assert budget.committed == before
    assert second["request_index"] in budget.outstanding
    with pytest.raises(AllowanceExhausted):
        budget.reserve(request())


@pytest.mark.parametrize("damage", [None, "altered", "unknown", "duplicate"])
def test_known_provider_encrypted_field_is_accepted_only_unchanged(damage):
    budget = RequestAllowance(1, PRICE, settle_request_usage=True)
    first = budget.reserve(request())
    item = dict(type="reasoning", id="reasoning-1", summary=[], content=[], encrypted_content="opaque-provider-output")
    assert budget.observe(first, Usage(prompt_tokens=20, completion_tokens=29), served_matches=True,
        response_id="response-1", output_ids=[item["id"]], output_items=[item]) is None
    body = request()
    body["input"].append(deepcopy(item))
    if damage == "altered": body["input"][-1]["encrypted_content"] = "opaque-altered-output"
    elif damage == "unknown": body["input"][-1]["id"] = "unknown"
    elif damage == "duplicate": body["input"].append(deepcopy(item))
    if damage:
        with pytest.raises(AllowanceExhausted): budget.reserve(body)
    else:
        second = budget.reserve(body)
        import json
        expected = len(json.dumps(body, ensure_ascii=False, allow_nan=False, sort_keys=True).encode("utf-8")) + 4096 + 29
        assert second["input_token_upper_bound"] == expected


def test_sdk_reasoning_with_known_encrypted_field_survives_real_history_replay():
    calls = []
    def respond(**body):
        calls.append(deepcopy(body))
        made = response()
        made.id = f"response-{len(calls)}"
        made.output = [SimpleNamespace(type="reasoning", id=f"reasoning-{len(calls)}", summary=[],
                                       content=[], encrypted_content=f"opaque-{len(calls)}")]
        return made
    client = SimpleNamespace(responses=SimpleNamespace(create=respond))
    p = MantleProvider(model=MODEL, profile="unused", client_factory=lambda: client,
        conversation_mode="stateless", reasoning_replay="by_id", cache_mode="off",
        context_budget_tokens=9000, max_output_tokens=100, request_allowance_usd=1,
        settle_request_usage=True, capture_sdk_requests=True)
    for turn in range(3):
        p.complete([dict(role="user", content=f"turn {turn}")], [])
    assert len(calls) == 3
    previous = next(item for item in calls[1]["input"] if item.get("type") == "reasoning")
    assert previous["id"] == "reasoning-1"
    assert previous["encrypted_content"] == "opaque-1"
    assert p.request_allowance.halted is None
    assert p.request_allowance.committed == p.request_allowance.settled


@pytest.mark.parametrize("encrypted", [None, "", False, 0, [], {}])
def test_falsey_encrypted_field_cannot_replace_the_verified_provider_blob(encrypted):
    budget = RequestAllowance(1, PRICE, settle_request_usage=True)
    reservation = budget.reserve(request())
    item = dict(type="reasoning", id="r1", encrypted_content="opaque")
    budget.observe(reservation, Usage(prompt_tokens=20, completion_tokens=10), served_matches=True,
                   response_id="response-1", output_ids=["r1"], output_items=[item])
    body = request()
    body["input"].append(dict(type="reasoning", id="r1", encrypted_content=encrypted))
    with pytest.raises(AllowanceExhausted, match="encrypted reasoning differs"):
        budget.reserve(body)
