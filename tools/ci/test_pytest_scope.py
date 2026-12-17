"""Automatic CI must never execute a local research validation by accident."""
import os
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tomllib

import pytest

SCRIPT = Path(__file__).with_name('run_pytest_files.py')
ROOT = SCRIPT.parents[2]


def witness_horizons(command, root):
    """Resolve the actual episode horizons selected by a witness check."""
    args = shlex.split(command)
    reference = json.loads((root / args[args.index('--check') + 1]).read_text())
    conditions = reference['conditions']
    selected = (args[args.index('--conditions') + 1].split(',')
                if '--conditions' in args else conditions)
    return {name: tomllib.loads((root / 'episodes' / f'{name}.toml').read_text())['max_ticks']
            for name in selected}


def test_ci_witnesses_have_bounded_horizons():
    import yaml
    workflow = yaml.safe_load((ROOT / '.github/workflows/ci.yml').read_text())
    commands = [step['run'] for job in workflow['jobs'].values()
                for step in job.get('steps', [])
                if 'tools/engine/witness.py' in step.get('run', '')]
    assert commands, 'The determinism checks must remain in CI'
    for command in commands:
        horizons = witness_horizons(command, ROOT)
        assert horizons and max(horizons.values()) <= 3500, horizons


def test_witness_horizon_guard_handles_implicit_condition_selection(tmp_path):
    (tmp_path / 'episodes').mkdir()
    (tmp_path / 'episodes' / 'long.toml').write_text('max_ticks = 18000\n')
    (tmp_path / 'reference.json').write_text(json.dumps({'conditions': {'long': {}}}))
    assert witness_horizons('python tools/engine/witness.py --check reference.json', tmp_path) == {'long': 18000}


def test_exhaustive_rng_sweep_stays_out_of_automatic_rust_tests():
    import re
    source = (ROOT / 'thaw-sim/src/main.rs').read_text()
    assert re.search(r'#\[ignore\s*=\s*"[^"]+"\]\s*fn switched_off_mechanics_full_horizon\s*\(', source)
    short = re.search(r'fn switched_off_mechanics_draw_nothing\s*\(\)\s*\{\s*check_switched_off_mechanics\((\d+)\)', source)
    assert short and int(short.group(1)) <= 128


@pytest.mark.parametrize('mixed', [False, True])
def test_ci_runner_excludes_local_validation_even_when_explicitly_requested(tmp_path, mixed):
    proof = tmp_path / 'proof-ran'
    smoke = tmp_path / 'smoke-ran'
    test_file = tmp_path / 'test_scope.py'
    text = ('import pytest\nfrom pathlib import Path\n'
            '@pytest.mark.local_validation\n'
            'def test_full_playthrough():\n'
            f'    Path({str(proof)!r}).touch()\n'
            '    raise AssertionError("research proof executed in CI")\n')
    if mixed:
        text += f'def test_short_regression():\n    Path({str(smoke)!r}).touch()\n'
    test_file.write_text(text)
    (tmp_path / 'pytest.ini').write_text('[pytest]\nmarkers =\n    local_validation: local research proof\n')
    env = dict(os.environ, PYTHON=sys.executable, PYTEST_JOBS='1', CI='true',
               PYTEST_ADDOPTS='-m local_validation')
    result = subprocess.run([sys.executable, str(SCRIPT), str(test_file)], cwd=tmp_path,
                            env=env, capture_output=True, text=True, timeout=15)
    assert not proof.exists(), result.stdout + result.stderr
    assert smoke.exists() is mixed
    assert result.returncode == (0 if mixed else 1), result.stdout + result.stderr
    assert 'deselected' in result.stdout


def test_default_pytest_selection_excludes_local_proofs(tmp_path):
    proof = tmp_path / 'proof-ran'
    test_file = tmp_path / 'test_local_only.py'
    test_file.write_text('import pytest\nfrom pathlib import Path\n'
                         '@pytest.mark.local_validation\n'
                         'def test_local_proof():\n'
                         f'    Path({str(proof)!r}).touch()\n'
                         '    raise AssertionError("local proof executed by default")\n')
    env = dict(os.environ)
    env.pop('PYTEST_ADDOPTS', None)
    result = subprocess.run([sys.executable, '-m', 'pytest', '-c', str(ROOT / 'pytest.ini'),
                             '-q', str(test_file)], env=env, cwd=tmp_path,
                            capture_output=True, text=True, timeout=15)
    assert result.returncode == 5 and not proof.exists(), result.stdout + result.stderr
    assert '1 deselected' in result.stdout


# Full-horizon proofs; a None function marks the whole file local-only.
LOCAL_PROOFS = [
    ('openreward/test_python_api.py', 'test_few_line_episode_reaches_authoritative_terminal'),
    ('openreward/test_python_api.py', 'test_two_granted_scientists_win_the_custom_research_mission_deterministically'),
    ('openreward/test_python_api.py', 'test_multi_tick_step_stops_at_the_terminal_tick'),
    ('openreward/test_hybrid_team.py', 'test_slow_goal_change_redirects_real_team_and_replays'),
    ('openreward/test_gymnasium_team.py', 'test_full_episode_has_one_authoritative_team_result'),
    ('openreward/test_gymnasium_team.py', 'test_full_single_seat_episode_result'),
    ('openreward/test_pettingzoo_parallel.py', 'test_short_free_episode_ends_with_authoritative_team_score'),
    ('openreward/test_catalog_research.py', 'test_generated_research_goal_from_numeric_catalog'),
    ('tools/experiments/test_pollution_cleanup_winnability.py', None),
    ('tools/experiments/test_weather_supply_winnability.py', None),
    ('tools/experiments/test_storage_handoff_winnability.py', None),
    ('tools/baselines/test_survival_witnesses.py', None),
    ('tools/test_g3_full_supply_episode.py', None),
    ('tools/test_nansen_first_supply.py', None),
    ('tools/experiments/test_fog_sighting_winnability.py', None),
    ('tools/experiments/test_flood_recovery.py', 'test_recovery_completes_original_supply_mission'),
    ('tools/experiments/test_flood_navigation.py',
     'test_route_aware_supply_beats_a_fixed_route_only_during_flood'),
    ('tools/experiments/test_quake_repair_winnability.py', None),
    ('tools/experiments/test_repel_coordination_winnability.py', None),
    ('tools/baselines/test_model_infrastructure_tools.py',
     'test_model_only_public_build_and_repair_completes_and_replays'),
    ('tools/baselines/test_llm_agent_fake_loop.py',
     'test_seed_carrier_supply_completes_through_model_tools'),
    ('tools/baselines/test_llm_agent_fake_loop.py',
     'test_flood_route_supply_completes_through_model_tools'),
    ('tools/seat/test_scripted_crew.py',
     'test_companions_work_and_send_delivered_radio_without_gaining_player_control'),
    ('tools/seat/test_scripted_crew.py', 'test_companion_actions_replay_exactly'),
    ('tools/test_g3_sample_supply.py', 'test_targeted_reference_changes_raw_choice_without_changing_verifier'),
    ('tools/test_g3_sample_supply.py', 'test_gated_spawn_ore_task_delivers_and_passive_control_fails'),
    ('tools/test_g3_sample_supply.py', 'test_visible_spawn_ore_shortens_trip_and_verifier_accepts'),
    ('tools/test_generated_research_heldout.py',
     'test_public_smoke_graphs_have_live_goal_and_passive_separation'),
    ('tools/test_generated_research_heldout.py',
     'test_policy_uses_acting_seat_capacity_override'),
    ('tools/test_generated_research_policy.py',
     'test_filtered_seat_policy_wins_full_episode_against_passive_team'),
    ('tools/test_generated_research_policy.py',
     'test_filtered_seat_policy_can_choose_and_finish_a_generated_branch'),
    ('tools/test_generated_research_policy.py',
     'test_deeper_generated_choices_finish_in_the_simulator'),
    ('tools/worlds/test_fauna_mission.py',
     'test_one_scientist_wins_beside_two_feeding_species_and_replays'),
    ('tools/worlds/test_fauna_mission.py',
     'test_seed_carrier_enables_isolated_supply_and_replays'),
    ('tools/worlds/test_generate.py',
     'test_research_fieldwork_requires_research_and_control_before_a_legal_win'),
    ('tools/worlds/test_capture.py', None),
    ('tools/test_generate_tech_graph.py',
     'test_public_generated_research_goal_has_legal_action_path'),
    ('tools/test_verify_generated_research.py',
     'test_playability_check_requires_repeatable_win_and_passive_control'),
    ('tools/test_r7_reference.py', 'test_classic_live_ci_sentinel'),
    ('tools/baselines/test_llm_agent_per_agent.py',
     'test_heuristic_policy_outlives_roundrobin_on_latstress_in_both_architectures'),
    ('tools/baselines/test_corruption_policy.py',
     'test_the_detector_files_nothing_on_a_long_null_twin_at_the_sensitive_rung'),
    ('tools/baselines/test_corruption_policy.py', 'test_every_policy_plays_the_stock_heuristic_without_a_schedule'),
    ('tools/baselines/test_corruption_policy.py', 'test_the_oracle_files_at_onset_and_o_late_at_its_latency'),
    ('tools/baselines/test_corruption_policy.py',
     'test_the_detector_files_after_the_first_spoiled_deposit_and_never_on_the_null_twin'),
    ('tools/baselines/test_corruption_policy.py', 'test_the_drain_cue_catches_an_assimilated_scientist_at_the_station'),
    ('tools/baselines/test_corruption_policy.py', 'test_d2_files_on_the_quiet_member_and_never_on_its_null_twin'),
    ('tools/baselines/test_corruption_policy.py', 'test_the_sweep_files_after_teammate_deposits_inside_its_span_only'),
    ('tools/baselines/test_corruption_policy.py', 'test_a_false_accuser_files_once_on_a_clean_teammate'),
]


@pytest.mark.parametrize('relative,function', LOCAL_PROOFS)
def test_full_horizon_proof_keeps_its_local_only_marker(relative, function):
    path = ROOT / relative
    if not path.exists():
        pytest.skip('local proof is not present in this revision')
    import importlib.util
    spec = importlib.util.spec_from_file_location('weather_local_validation_scope', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    target = getattr(module, function) if function else module
    assert any(mark.name == 'local_validation' for mark in target.pytestmark), (
        'Full-horizon proofs must remain local-only')


def test_every_test_file_is_listed_in_ci_or_says_why_not():
    """A test file no job names never runs, and nothing reports that.

    Each tracked test file must be named in ci.yml (in a job's list, or in an
    exclusion note with its reason), sit under a directory the paper job runs
    whole, or be a whole-file local proof in LOCAL_PROOFS.
    """
    listed = subprocess.run(['git', 'ls-files', '*test_*.py'], cwd=ROOT,
                            capture_output=True, text=True)
    if listed.returncode != 0:
        pytest.skip('not a git checkout')
    workflow = (ROOT / '.github' / 'workflows' / 'ci.yml').read_text()
    local_only = {relative for relative, function in LOCAL_PROOFS if function is None}
    missing = [
        name for name in listed.stdout.split()
        if Path(name).name.startswith('test_')
        and not name.startswith(('tools/paper/', 'paper/'))
        and name not in local_only
        and name not in workflow
    ]
    assert missing == [], 'add these to a ci.yml tier, or say there why not: ' + ', '.join(missing)
