"""Tests for tools/levels/level_configs.py (phase-1 workstream S1)."""

from __future__ import annotations

import copy
import hashlib
import math
from pathlib import Path

import pytest

from tools.levels import level_configs as lc


BASE = lc.load_config(lc.BASE_CONFIG)


def numeric_differences(expected, actual, path="$", rel_tol=1e-9):
    """Structural diff that treats nearly-equal floats as equal.

    The committed _Nx variants were written by hand, so float products
    (0.0023 * 6 vs the literal 0.0138) can differ in the last ulp.
    """
    if isinstance(expected, dict) and isinstance(actual, dict):
        out = []
        for key in sorted(set(expected) | set(actual)):
            if key not in expected or key not in actual:
                out.append(f"{path}.{key}: missing on one side")
                continue
            out.extend(
                numeric_differences(
                    expected[key], actual[key], f"{path}.{key}", rel_tol
                )
            )
        return out
    if isinstance(expected, list) and isinstance(actual, list):
        out = []
        if len(expected) != len(actual):
            return [f"{path}: length {len(expected)} vs {len(actual)}"]
        for index, (e, a) in enumerate(zip(expected, actual)):
            out.extend(numeric_differences(e, a, f"{path}[{index}]", rel_tol))
        return out
    if isinstance(expected, float) or isinstance(actual, float):
        if not math.isclose(expected, actual, rel_tol=rel_tol, abs_tol=1e-12):
            return [f"{path}: {expected!r} vs {actual!r}"]
        return []
    if expected != actual:
        return [f"{path}: {expected!r} vs {actual!r}"]
    return []


@pytest.mark.parametrize("factor", (2, 4, 6))
def test_compress_reproduces_committed_variants(factor):
    committed = lc.load_config(
        lc.ROOT / "episodes" / f"route_phased_{factor}x.toml"
    )
    generated = lc.compress(BASE, factor)
    assert numeric_differences(generated, committed) == []


def test_divide_ticks_rounding_matches_variants():
    assert lc._divide_ticks(15, 6) == 3  # 2.5 rounds up
    assert lc._divide_ticks(20, 6) == 3  # 3.33 rounds down
    assert lc._divide_ticks(30, 4) == 8  # 7.5 rounds up
    assert lc._divide_ticks(15, 12) == 1  # 1.25 rounds down
    assert lc._divide_ticks(1, 12) == 1  # floor of 1 tick


def test_level0_zeroes_thaw_and_relaxes_drains_only():
    compressed = lc.compress(BASE, 6)
    level0 = lc.build_config(BASE, lc.LevelSpec(0, 6))
    assert level0["thaw"]["thaw_rate"] == 0.0
    assert level0["thaw"]["acceleration"] == 0.0
    expected = copy.deepcopy(compressed)
    expected["thaw"]["thaw_rate"] = 0.0
    expected["thaw"]["acceleration"] = 0.0
    # L0 = compress -> zero thaw -> relax all three drains by the holdability
    # factor, and nothing else.
    for lane in lc.LANES:
        expected["outpost"][lane]["drain_rate"] *= lc.drain_relax(
            lc.LevelSpec(0, 6)
        )
    assert numeric_differences(level0, expected) == []


def test_primary_1x_keeps_base_tick_physics_exact():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, 1))
    for field in lc.COUNT_FIELDS + lc.SPEED_FIELDS:
        assert lc._get(level0, field) == lc._get(BASE, field)
    assert level0["params"]["tick_compression"] == BASE["params"][
        "tick_compression"
    ]
    assert lc.drain_relax(lc.LevelSpec(0, 1)) == 0.75
    assert lc.drain_relax(lc.LevelSpec(0, 6)) == 0.80


def test_level0_drains_relaxed_below_naive_compression():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, 6))
    naive = lc.compress(BASE, 6)
    for lane in lc.LANES:
        assert level0["outpost"][lane]["drain_rate"] == pytest.approx(
            naive["outpost"][lane]["drain_rate"]
            * lc.LEGACY_LEVEL0_DRAIN_RELAX
        )
        assert (
            level0["outpost"][lane]["drain_rate"]
            < naive["outpost"][lane]["drain_rate"]
        )


def test_level1_scales_only_power_drain():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, 12))
    level1 = lc.build_config(BASE, lc.LevelSpec(1, 12))
    assert math.isclose(
        level1["outpost"]["power"]["drain_rate"],
        level0["outpost"]["power"]["drain_rate"] * lc.LAMBDA_1,
        rel_tol=1e-12,
    )
    expected = copy.deepcopy(level0)
    expected["outpost"]["power"]["drain_rate"] = level1["outpost"]["power"][
        "drain_rate"
    ]
    assert numeric_differences(level1, expected) == []


def test_level0_keeps_all_lanes_reachable_without_thaw():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, 6))
    ungated_types = {
        node["resource_type"]
        for node in level0["resources"]
        if node.get("requires_thaw_level", 0.0) == 0.0
    }
    assert {"geothermal_ore", "cryo_crystal", "xenoflora_sample"} <= (
        ungated_types
    )


def test_fast_l0_scales_movement_only():
    # For L0 the fast transform multiplies movement_speed and changes nothing
    # else (no lambda applies), so the economy is identical to non-fast L0.
    plain = lc.build_config(BASE, lc.LevelSpec(0, 6))
    fast = lc.build_config(BASE, lc.LevelSpec(0, 6, fast=True))
    assert fast["params"]["movement_speed"] == pytest.approx(
        plain["params"]["movement_speed"] * lc.FAST_MOVEMENT_MULT
    )
    expected = copy.deepcopy(plain)
    expected["params"]["movement_speed"] = fast["params"]["movement_speed"]
    assert numeric_differences(fast, expected) == []


def test_fast_l1_differs_by_movement_and_recalibrated_lambda():
    # The fast L1 differs from non-fast L1 in TWO fields: movement_speed (the
    # cadence dial) and power drain_rate (the R1-recalibrated FAST_LAMBDA_1
    # vs LAMBDA_1). Everything else is identical.
    plain = lc.build_config(BASE, lc.LevelSpec(1, 6))
    fast = lc.build_config(BASE, lc.LevelSpec(1, 6, fast=True))
    assert fast["params"]["movement_speed"] == pytest.approx(
        plain["params"]["movement_speed"] * lc.FAST_MOVEMENT_MULT
    )
    # fast L1 power drain uses FAST_LAMBDA_1; non-fast uses LAMBDA_1. Both are
    # the SAME L0 base power drain scaled by their respective lambdas.
    l0_power = lc.build_config(BASE, lc.LevelSpec(0, 6))[
        "outpost"]["power"]["drain_rate"]
    assert fast["outpost"]["power"]["drain_rate"] == pytest.approx(
        l0_power * lc.FAST_LAMBDA_1
    )
    assert plain["outpost"]["power"]["drain_rate"] == pytest.approx(
        l0_power * lc.LAMBDA_1
    )
    # everything except movement_speed and power drain is identical
    expected = copy.deepcopy(plain)
    expected["params"]["movement_speed"] = fast["params"]["movement_speed"]
    expected["outpost"]["power"]["drain_rate"] = (
        fast["outpost"]["power"]["drain_rate"]
    )
    assert numeric_differences(fast, expected) == []


def test_fast_l1_lambda_is_recalibrated_below_nonfast():
    # R1 recalibration: the fast L1 escalation is milder than the non-fast
    # (phase-1/2) one, and its power drain sits between L0 and non-fast L1.
    assert lc.FAST_LAMBDA_1 < lc.LAMBDA_1
    l0 = lc.build_config(BASE, lc.LevelSpec(0, 6, fast=True))
    l1 = lc.build_config(BASE, lc.LevelSpec(1, 6, fast=True))
    l1_nonfast = lc.build_config(BASE, lc.LevelSpec(1, 6))
    p0 = l0["outpost"]["power"]["drain_rate"]
    p1 = l1["outpost"]["power"]["drain_rate"]
    p1n = l1_nonfast["outpost"]["power"]["drain_rate"]
    assert p0 < p1 < p1n


def test_fast_family_only_at_6x():
    fast_specs = [s for s in lc.SPECS if s.fast]
    assert {(s.level, s.compression) for s in fast_specs} == {(0, 6), (1, 6)}
    assert [s.filename for s in fast_specs] == [
        "level0_6x_fast.toml",
        "level1_6x_fast.toml",
    ]


def test_fast_config_committed_and_verifies():
    # The generated fast configs are committed under episodes/ and pass the
    # structural verifier against their declared transforms.
    for name in ("level0_6x_fast.toml", "level1_6x_fast.toml"):
        path = lc.OUTPUT_DIR / name
        assert path.exists(), f"{name} must be committed"
        lc.verify_config(BASE, lc.load_config(path), lc.SPEC_BY_FILENAME[name])


def test_generate_and_verify_round_trip(tmp_path):
    lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    verified = lc.verify_matrix(lc.BASE_CONFIG, tmp_path)
    assert [p.name for p in verified] == sorted(
        spec.filename for spec in lc.SPECS + lc.ECON_SPECS
    )


def test_verify_rejects_tampered_config(tmp_path):
    paths = lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    target = paths[0]
    text = target.read_text(encoding="utf-8")
    tampered = text.replace("initial_buffer = 25.0", "initial_buffer = 90.0")
    assert tampered != text
    target.write_text(tampered, encoding="utf-8")
    with pytest.raises(lc.VerificationError):
        lc.verify_matrix(lc.BASE_CONFIG, tmp_path)


def test_verify_rejects_unexpected_file(tmp_path):
    lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    (tmp_path / "level0_99x.toml").write_text("# stray\n", encoding="utf-8")
    with pytest.raises(lc.VerificationError):
        lc.verify_matrix(lc.BASE_CONFIG, tmp_path)


def test_undeclared_spec_rejected():
    with pytest.raises(lc.VerificationError):
        lc.build_config(BASE, lc.LevelSpec(7, 6))


def test_candidates_are_scratch_only(tmp_path):
    written = lc.generate_candidates(lc.BASE_CONFIG, tmp_path)
    assert len(written) == len(lc.COMPRESSIONS) * len(lc.CANDIDATE_LAMBDAS)
    for path in written:
        assert path.name.startswith("candidate_")


def test_legacy_experiment_artifacts_are_byte_locked():
    manifest = lc.ROOT / "episodes" / "legacy_experiment_artifacts.sha256"
    entries = [
        line.split(None, 1)
        for line in manifest.read_text().splitlines()
        if line and not line.startswith("#")
    ]
    assert entries
    for expected, relative_path in entries:
        payload = (lc.ROOT / relative_path).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == expected, relative_path


# Economy-gradient family (EconSpec): level0_1x with every subsystem drain
# multiplied by m, optionally with every resource node's quantity_max and
# regen_rate multiplied by a supply factor s, optionally with buffer_max
# lowered to 50.

ECON_IDS = [spec.stem for spec in lc.ECON_SPECS]


def _econ_spec(stem):
    return next(spec for spec in lc.ECON_SPECS if spec.stem == stem)


def _body_lines(path):
    return [
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if not line.startswith("#")
    ]


def _value(line):
    return float(line.split("=", 1)[1])


def test_econ_specs_are_the_declared_grid():
    assert [spec.stem for spec in lc.ECON_SPECS] == [
        "econ_m120_1x",
        "econ_m128_1x",
        "econ_m133_1x",
        "econ_m140_1x",
        "econ_m120_b50_1x",
        "econ_m133_b50_1x",
        "econ_m180_s150_1x",
        "econ_m200_s200_1x",
        "econ_m160_s130_b50_1x",
    ]
    # The drains-only grid stops at the 1.41 stock ceiling; only the
    # supply-scaled members step past it.
    assert max(
        spec.multiplier for spec in lc.ECON_SPECS if spec.supply is None
    ) == 1.40
    assert all(spec.multiplier > 1.41 for spec in lc.ECON_SPECS if spec.supply)
    assert max(spec.multiplier for spec in lc.ECON_SPECS) == 2.00
    assert {spec.buffer_max for spec in lc.ECON_SPECS} == {
        None,
        lc.ECON_REDUCED_BUFFER_MAX,
    }
    assert {spec.supply for spec in lc.ECON_SPECS} == {None, 1.50, 2.00, 1.30}
    assert lc.ECON_REDUCED_BUFFER_MAX == 50.0


def test_econ_supply_stems_carry_m_then_s_then_buffer():
    assert lc.EconSpec(1.80, supply=1.50).stem == "econ_m180_s150_1x"
    assert lc.EconSpec(2.00, supply=2.00).stem == "econ_m200_s200_1x"
    assert (
        lc.EconSpec(1.60, buffer_max=50.0, supply=1.30).stem
        == "econ_m160_s130_b50_1x"
    )
    # The existing drains-only stems are unchanged by the new field.
    assert lc.EconSpec(1.20).stem == "econ_m120_1x"
    assert lc.EconSpec(4 / 3, buffer_max=50.0).stem == "econ_m133_b50_1x"


@pytest.mark.parametrize("spec", lc.ECON_SPECS, ids=ECON_IDS)
def test_econ_config_is_level0_1x_with_scaled_drains(spec):
    level0 = lc.build_config(BASE, lc.LevelSpec(0, lc.PRIMARY_COMPRESSION))
    econ = lc.build_econ_config(BASE, spec)
    expected = copy.deepcopy(level0)
    for lane in lc.LANES:
        expected["outpost"][lane]["drain_rate"] *= spec.multiplier
        if spec.buffer_max is not None:
            expected["outpost"][lane]["buffer_max"] = spec.buffer_max
    if spec.supply is not None:
        for node in expected["resources"]:
            node["quantity_max"] *= spec.supply
            node["regen_rate"] *= spec.supply
    assert numeric_differences(econ, expected) == []
    for lane in lc.LANES:
        assert (
            econ["outpost"][lane]["initial_buffer"]
            == level0["outpost"][lane]["initial_buffer"]
        )


def test_econ_m133_restores_pre_relaxation_drains():
    econ = lc.build_econ_config(BASE, _econ_spec("econ_m133_1x"))
    assert econ["thaw"]["thaw_rate"] == 0.0
    for lane in lc.LANES:
        assert econ["outpost"][lane]["drain_rate"] == pytest.approx(
            BASE["outpost"][lane]["drain_rate"], rel=1e-12
        )


@pytest.mark.parametrize("spec", lc.ECON_SPECS, ids=ECON_IDS)
def test_committed_econ_config_differs_from_level0_1x_in_declared_lines_only(
    spec,
):
    path = lc.OUTPUT_DIR / spec.filename
    assert path.exists(), f"{spec.filename} must be committed"
    lines = path.read_text(encoding="utf-8").splitlines()
    header, transform = lines[1], lines[2]
    assert repr(spec.multiplier) in header
    if spec.supply is None:
        assert "quantity_max" not in header
        assert "scale_supply" not in transform
    else:
        assert f"quantity_max and regen_rate x {spec.supply!r}" in header
        assert f"scale_supply({spec.supply!r})" in transform
    level0 = _body_lines(lc.OUTPUT_DIR / "level0_1x.toml")
    econ = _body_lines(path)
    assert len(level0) == len(econ)
    changed = [(a, b) for a, b in zip(level0, econ) if a != b]
    drain = [(a, b) for a, b in changed if a.startswith("drain_rate = ")]
    buffer = [(a, b) for a, b in changed if a.startswith("buffer_max = ")]
    stock = [(a, b) for a, b in changed if a.startswith("quantity_max = ")]
    regen = [(a, b) for a, b in changed if a.startswith("regen_rate = ")]
    assert len(changed) == len(drain) + len(buffer) + len(stock) + len(regen)
    assert len(drain) == 3
    for before, after in drain:
        assert _value(after) == pytest.approx(
            _value(before) * spec.multiplier, rel=1e-12
        )
    if spec.buffer_max is None:
        assert buffer == []
    else:
        assert len(buffer) == 3
        for before, after in buffer:
            assert _value(before) == 100.0
            assert _value(after) == spec.buffer_max
    if spec.supply is None:
        assert stock == [] and regen == []
    else:
        node_count = len(lc.load_config(path)["resources"])
        assert node_count == 8
        assert len(stock) == len(regen) == node_count
        for before, after in stock + regen:
            assert _value(after) == pytest.approx(
                _value(before) * spec.supply, rel=1e-12
            )


def test_committed_econ_configs_verify():
    for spec in lc.ECON_SPECS:
        lc.verify_econ_config(
            BASE,
            lc.load_config(lc.OUTPUT_DIR / spec.filename),
            lc.ECON_SPEC_BY_FILENAME[spec.filename],
        )


def test_generate_and_verify_round_trip_covers_econ(tmp_path):
    written = lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    econ_names = {spec.filename for spec in lc.ECON_SPECS}
    assert econ_names <= {p.name for p in written}
    verified = lc.verify_matrix(lc.BASE_CONFIG, tmp_path)
    assert econ_names <= {p.name for p in verified}
    target = tmp_path / "econ_m140_1x.toml"
    text = target.read_text(encoding="utf-8")
    tampered = text.replace("buffer_max = 100.0", "buffer_max = 60.0")
    assert tampered != text
    target.write_text(tampered, encoding="utf-8")
    with pytest.raises(lc.VerificationError, match="econ_m140_1x.toml"):
        lc.verify_matrix(lc.BASE_CONFIG, tmp_path)


def test_verify_rejects_unexpected_econ_file(tmp_path):
    lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    (tmp_path / "econ_m150_1x.toml").write_text("# stray\n", encoding="utf-8")
    with pytest.raises(lc.VerificationError, match="unexpected: econ_m150_1x"):
        lc.verify_matrix(lc.BASE_CONFIG, tmp_path)


def test_verify_reports_missing_econ_file(tmp_path):
    lc.generate_configs(lc.BASE_CONFIG, tmp_path)
    (tmp_path / "econ_m128_1x.toml").unlink()
    with pytest.raises(lc.VerificationError, match="missing: econ_m128_1x"):
        lc.verify_matrix(lc.BASE_CONFIG, tmp_path)


def test_undeclared_econ_spec_rejected():
    with pytest.raises(lc.VerificationError):
        lc.build_econ_config(BASE, lc.EconSpec(1.50))
    with pytest.raises(lc.VerificationError):
        lc.build_econ_config(BASE, lc.EconSpec(1.20, buffer_max=25.0))
    with pytest.raises(lc.VerificationError):
        lc.build_econ_config(BASE, lc.EconSpec(1.80, supply=1.60))
    with pytest.raises(lc.VerificationError):
        lc.build_econ_config(BASE, lc.EconSpec(1.80))


def test_scale_supply_touches_only_resource_stock_and_regen():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, lc.PRIMARY_COMPRESSION))
    scaled = lc.scale_supply(level0, 1.5)
    expected = copy.deepcopy(level0)
    for node in expected["resources"]:
        node["quantity_max"] *= 1.5
        node["regen_rate"] *= 1.5
    assert numeric_differences(scaled, expected) == []
    for before, after in zip(level0["resources"], scaled["resources"]):
        assert after["quality"] == before["quality"]
        assert after["harvest_noise"] == before["harvest_noise"]
        assert after["requires_thaw_level"] == before["requires_thaw_level"]
        assert after["zone_id"] == before["zone_id"]
    assert scaled["outpost"] == level0["outpost"]
    with pytest.raises(lc.VerificationError, match="supply factor"):
        lc.scale_supply(level0, 0.0)


def test_supply_scaled_econ_keeps_the_drains_only_outpost():
    # Supply scaling leaves the outpost (initial buffers, capacities, drains)
    # exactly as the drains-only transform sets it, so the do-nothing death
    # tick is a function of m alone.
    level0 = lc.build_config(BASE, lc.LevelSpec(0, lc.PRIMARY_COMPRESSION))
    spec = _econ_spec("econ_m180_s150_1x")
    econ = lc.build_econ_config(BASE, spec)
    assert econ["outpost"] == lc.relax_drains(level0, spec.multiplier)["outpost"]
    b50 = lc.build_econ_config(BASE, _econ_spec("econ_m160_s130_b50_1x"))
    for lane in lc.LANES:
        assert b50["outpost"][lane]["buffer_max"] == 50.0
        assert (
            b50["outpost"][lane]["initial_buffer"]
            == level0["outpost"][lane]["initial_buffer"]
        )


def test_set_buffer_max_rejects_capacity_below_initial_buffer():
    level0 = lc.build_config(BASE, lc.LevelSpec(0, lc.PRIMARY_COMPRESSION))
    with pytest.raises(lc.VerificationError, match="initial_buffer"):
        lc.set_buffer_max(level0, 10.0)
