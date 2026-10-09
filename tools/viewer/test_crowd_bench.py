"""CPU checks for rejecting false pacing results and stale build inputs."""
import json
from pathlib import Path
import pytest
from tools.viewer import crowd_web_bench as bench

def sampled_log(samples, *, real_seconds=None, virtual_seconds=None, max_real_delta=None,
                requested=12.0, phase_start=0.0, phase_end=0.0, first_tick=1200.0):
    """Summaries of explicit sample intervals, not an invented frame total."""
    ordered = sorted(samples)
    count = len(samples)
    elapsed = sum(samples)/1000
    real_seconds = elapsed-phase_end+phase_start if real_seconds is None else real_seconds
    virtual_seconds = real_seconds if virtual_seconds is None else virtual_seconds
    max_real_delta = max(samples)/1000 if max_real_delta is None else max_real_delta
    percentile = lambda percent: ordered[(count*percent+99)//100-1]
    slow = sum(value > 1000/60 for value in samples)
    return (f'frame-stats: viewport 1280x720\n'
            f'frame-stats: {count} frames over ticks {first_tick:.6f}..{first_tick+60*virtual_seconds:.6f} at 60 ticks/s: '
            f'mean {sum(samples)/count:.6f} ms, p99 {percentile(99):.6f} ms, worst {max(samples):.6f} ms\n'
            f'frame-stats: pacing p50 {percentile(50):.6f} ms, p95 {percentile(95):.6f} ms, over 16.67 ms {slow}/{count}\n'
            f'frame-stats: sample elapsed {elapsed:.6f} s, requested {requested:.6f} s; clock real {real_seconds:.6f} s, '
            f'virtual {virtual_seconds:.6f} s, max real delta {max_real_delta:.6f} s, clamp 0.250000 s, '
            f'phase start {phase_start:.6f} s, phase end {phase_end:.6f} s\n')


LOG = sampled_log([16.0]*300+[22.0]*270+[40.0]*24+[50.0]*6)


def validate(log, *, requested=12, first_tick=1200):
    return bench.validate_result(log, requested_seconds=requested,
                                 requested_first_tick=first_tick)


def test_valid_sample_derived_totals():
    result = validate(LOG)
    assert result['total_frames'] == 600
    assert result['mean_ms'] == 20
    assert result['elapsed_seconds'] == 12
    assert result['p50_ms'] == 16 and result['p95_ms'] == 22 and result['p99_ms'] == 40


@pytest.mark.parametrize('first', [0.0, 0.1, 1.0, 1200.0, 1200.00001, 16777217.0])
def test_requested_first_tick_uses_actual_f32_argument(first):
    import struct
    actual = struct.unpack('f', struct.pack('f', first))[0]
    log = sampled_log([20.0]*600, first_tick=actual)
    assert validate(log, first_tick=first)['first_tick'] == pytest.approx(actual)


@pytest.mark.parametrize('actual', [1.0, 1199.0, 1200.000001, 1201.0])
def test_coherent_sample_at_a_different_start_is_rejected(actual):
    log = sampled_log([20.0]*600, first_tick=actual)
    with pytest.raises(ValueError, match='requested start'):
        validate(log)


@pytest.mark.parametrize('first', [-1.0, float('nan'), float('inf'), 1e100])
def test_invalid_requested_first_tick_is_rejected(first):
    with pytest.raises(ValueError, match='first tick'):
        validate(LOG, first_tick=first)


def test_requested_start_and_reported_start_cannot_be_omitted():
    with pytest.raises(TypeError, match='requested_first_tick'):
        bench.validate_result(LOG, requested_seconds=12)
    with pytest.raises(ValueError, match='unambiguous measurement'):
        validate(LOG.replace('1200.000000..', '..'))


@pytest.mark.parametrize('first', ['nan', 'inf', '-1.000000'])
def test_nonfinite_or_negative_reported_first_tick_is_rejected(first):
    with pytest.raises(ValueError, match='unambiguous measurement'):
        validate(LOG.replace('ticks 1200.000000..', f'ticks {first}..'))


@pytest.mark.parametrize('log', [LOG.replace('1280x720', '1280x577'),
    LOG.replace('600 frames', '0 frames'), LOG.replace('300/600', '300/599'),
    LOG.replace('1200.000000..1920.000000', '1200.000000..1200.000000'),
    LOG.replace('60 ticks/s', '480 ticks/s'),
    LOG.replace('mean 20.000000', 'mean nan'), LOG.replace('mean 20.000000', 'mean 999.000000'),
    LOG.replace('p95 22.000000', 'p95 41.000000'),
    LOG.split('frame-stats: pacing')[0], LOG + 'ERROR renderer failed',
    LOG + 'benchmark asset failed', LOG + 'lost readiness',
    LOG.replace('mean 20.000000', 'mean 0.010000'),
    LOG.replace('1200.000000..1920.000000', '1200.000000..1201.000000'),
    LOG.replace('requested 12.000000', 'requested 2.000000'),
    LOG.replace('sample elapsed 12.000000', 'sample elapsed 1.000000'),
    LOG.replace('clock real 12.000000', 'clock real 1.000000'),
    LOG.replace('virtual 12.000000', 'virtual 1.000000'),
    LOG.replace('clamp 0.250000', 'clamp 0.000001'),
    LOG.replace('max real delta 0.050000', 'max real delta 0.000001'),
    LOG.replace('phase end 0.000000', 'phase end 1.000000'),
    LOG+LOG])
def test_rejects_false_success(log):
    with pytest.raises(ValueError):
        validate(log)


def test_clamped_playback_is_not_mistaken_for_elapsed_wall_time():
    # Twelve one-second frame stalls advance only 12 * .25 engine seconds.
    log = sampled_log([1000.0]*12, virtual_seconds=3.0)
    assert validate(log)['engine_virtual_seconds'] == 3
    assert validate(log)['last_tick'] == 1380


@pytest.mark.parametrize('samples', [
    [1000.0]+[20.0]*550,
    [500.0]+[20.0]*575,
    [251.0]+[20.0]*587+[9.0],
])
def test_actual_maximum_stall_requires_playback_clock_loss(samples):
    real = sum(samples)/1000
    virtual = sum(min(value/1000, .25) for value in samples)
    assert virtual < real
    result = validate(sampled_log(samples, virtual_seconds=virtual))
    assert result['engine_virtual_seconds'] == pytest.approx(virtual)
    with pytest.raises(ValueError, match='actual clamp and real clock'):
        validate(sampled_log(samples, virtual_seconds=real))


def test_recorded_clock_endpoint_offsets_are_consumed():
    log = sampled_log([16.0]*750, phase_start=.000001, phase_end=.000002)
    assert validate(log)['elapsed_seconds'] == 12


@pytest.mark.parametrize('samples', [[20.0]*600, [16.0]*750, [1.0]*12000,
                                   [30.0]*400, [100.0]*120])
def test_actual_uniform_samples_cover_quantile_rank_and_slow_count_boundaries(samples):
    assert validate(sampled_log(samples))['total_frames'] == len(samples)


def test_impossible_mean_is_rejected_even_when_elapsed_matches_it():
    # Time consistency alone is insufficient: all frames are reportedly slow.
    log = sampled_log([20.0]*600, requested=.006)
    log = log.replace('mean 20.000000', 'mean 0.010000').replace('sample elapsed 12.000000', 'sample elapsed 0.006000')
    with pytest.raises(ValueError, match='Mean contradicts'):
        validate(log, requested=.006)


def test_quantile_and_slow_count_disagreement_is_rejected():
    with pytest.raises(ValueError, match='Quantiles and slow-frame count'):
        validate(LOG.replace('300/600', '600/600'))


def test_requested_boundary_refuses_early_completion_or_extra_frames():
    for log in [sampled_log([20.0]*599), sampled_log([20.0]*602)]:
        with pytest.raises(ValueError, match='duration boundary'):
            validate(log)


def test_six_decimal_rounding_is_allowed_only_within_printed_units():
    rounded = sampled_log([16.0000006]*750)
    assert validate(rounded)['elapsed_seconds'] == 12
    with pytest.raises(ValueError, match='Frame count and mean'):
        validate(rounded.replace('mean 16.000001', 'mean 15.999997'))



def test_varied_sample_arrays_preserve_clamped_clock_and_quantile_consistency():
    import random
    generator = random.Random(71)
    for _ in range(100):
        samples = []
        while sum(samples) < 12000:
            samples.append(generator.uniform(1, 500))
        virtual = sum(min(value/1000, .25) for value in samples)
        assert validate(sampled_log(samples, virtual_seconds=virtual))['total_frames'] == len(samples)


def test_build_record_consumes_exact_source_and_bytes(tmp_path, monkeypatch):
    artifact = tmp_path / 'viewer'
    artifact.write_bytes(b'actual binary')
    log = tmp_path / 'build.log'
    log.write_bytes(b'Retained fixture build transcript, not a compiled viewer.')
    record = tmp_path / 'build.json'
    monkeypatch.setattr(bench.producer, 'source_revision', lambda root: 'current')
    contents = {'source_commit': 'current', 'build_log': str(log),
                'build_log_sha256': bench.producer.digest(log),
                'artifacts': {'binary/viewer': bench.producer.digest(artifact)}}
    record.write_text(json.dumps(contents))
    assert bench.bind_inputs(record, {'binary/viewer': artifact})['source_commit'] == 'current'
    artifact.write_bytes(b'old binary')
    with pytest.raises(ValueError, match='artifact differs'):
        bench.bind_inputs(record, {'binary/viewer': artifact})
    contents['source_commit'] = 'old'
    record.write_text(json.dumps(contents))
    with pytest.raises(ValueError, match='source differs'):
        bench.bind_inputs(record, {'binary/viewer': artifact})


@pytest.mark.parametrize('mutation', ['missing-path', 'missing-digest', 'missing-file', 'empty-log', 'changed-log'])
def test_build_record_requires_unchanged_nonempty_retained_log(tmp_path, monkeypatch, mutation):
    log = tmp_path / 'build.log'
    log.write_bytes(b'Retained fixture transcript')
    artifact = tmp_path / 'viewer'
    artifact.write_bytes(b'fixture binary')
    contents = {'source_commit': 'current', 'build_log': str(log),
                'build_log_sha256': bench.producer.digest(log),
                'artifacts': {'binary/viewer': bench.producer.digest(artifact)}}
    if mutation == 'missing-path':
        del contents['build_log']
    elif mutation == 'missing-digest':
        del contents['build_log_sha256']
    elif mutation == 'missing-file':
        log.unlink()
    elif mutation == 'empty-log':
        log.write_bytes(b'')
        contents['build_log_sha256'] = bench.producer.digest(log)
    else:
        log.write_bytes(b'Changed transcript')
    record = tmp_path / 'build.json'
    record.write_text(json.dumps(contents))
    monkeypatch.setattr(bench.producer, 'source_revision', lambda root: 'current')
    with pytest.raises(ValueError, match='build log'):
        bench.bind_inputs(record, {'binary/viewer': artifact})


@pytest.mark.parametrize('dimensions', [[1280, 720, 1280, 720], [1280, 577, 1280, 577], [1280, 720, 640, 360]])
def test_actual_canvas_is_checked_through_owned_cdp_reply(dimensions):
    import threading
    driver = bench.BenchmarkBrowser.__new__(bench.BenchmarkBrowser)
    driver.state_lock = threading.Lock()
    driver.lines = [LOG, 'frame-stats: load 1.00 s']
    driver.ui = lambda: {}
    driver.call = lambda method, **kwargs: {'result': {'value': dimensions}}
    if dimensions == [1280, 720, 1280, 720]:
        assert 'frame-stats: load' in driver.measure(1)
    else:
        with pytest.raises(RuntimeError, match='page/canvas'):
            driver.measure(1)
