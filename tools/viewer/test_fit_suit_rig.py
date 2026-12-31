"""The crew suits are seated on their skeleton, and stay the suits they were."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_suit_rig as fit
from optimize_glb_png import unpack_glb

MESH = Path(__file__).resolve().parents[2] / "thaw-viewer/assets/mesh"
ROLES = ("engineer", "surveyor", "biologist", "cartographer")


@pytest.fixture(scope="module", params=ROLES)
def suit(request):
    """Rig, body points at the first idle frame, joints and weights."""
    data = (MESH / f"thaw_scientist_{request.param}.glb").read_bytes()
    document, binary = unpack_glb(data)
    rig = fit.Rig(document, binary)
    body, = (p for mesh in document["meshes"] for p in mesh["primitives"]
             if document["materials"][p["material"]].get("name") == fit.BODY)
    fields = {k: fit.read(document, binary, v) for k, v in body["attributes"].items()}
    bind = fit.read(document, binary, document["skins"][0]["inverseBindMatrices"])
    bind = bind.reshape(-1, 4, 4).transpose(0, 2, 1)
    world = rig.world(rig.first_frame("Idle_Neutral"))
    palette = np.array([world[i] for i in rig.joints]) @ bind
    joints = fields["JOINTS_0"].astype(int)
    at = fit.applied(fit.blended(palette, joints, fields["WEIGHTS_0"]), fields["POSITION"])
    return data, rig, world, at, joints, fields["WEIGHTS_0"]


def carried(rig, joints, amounts, *starts):
    """The share of each point's weight on the right joints that start so."""
    mine = np.array([n.endswith(".R") and n.startswith(starts) for n in rig.names])
    return (amounts * mine[joints]).sum(1)


def test_the_arm_bends_where_the_suit_does(suit):
    _, rig, world, _, _, _ = suit
    assert np.linalg.norm(world[rig.at["UpperArm.R"]][:3, 3] - fit.SHOULDER) < 1e-3
    upper, fore = (world[rig.at[b]][:3, 3] - world[rig.at[a]][:3, 3]
                   for a, b in (("UpperArm.R", "LowerArm.R"), ("LowerArm.R", "Wrist.R")))
    assert np.linalg.norm(upper) == pytest.approx(
        np.linalg.norm(fit.ELBOW - fit.SHOULDER), abs=2e-3)
    assert np.linalg.norm(fore) == pytest.approx(np.linalg.norm(fit.WRIST - fit.ELBOW), abs=2e-3)


def test_the_glove_is_past_the_wrist_and_the_boot_on_the_foot(suit):
    _, rig, world, at, joints, amounts = suit
    wrist, elbow = (world[rig.at[n]][:3, 3] for n in ("Wrist.R", "LowerArm.R"))
    fingers = carried(rig, joints, amounts, "Middle") > 0.9
    assert fingers.sum() > 100
    along = (at[fingers] - wrist) @ (wrist - elbow) / np.linalg.norm(wrist - elbow)
    assert along.min() > 0.03
    soles = (at[:, 1] < 0.06) & (at[:, 0] < 0)
    assert carried(rig, joints, amounts, "Foot")[soles].min() > 0.99


def test_points_in_one_place_move_as_one(suit):
    _, _, _, at, joints, amounts = suit
    full = np.zeros((len(at), joints.max() + 1))
    np.put_along_axis(full, joints, 0, 1)
    np.add.at(full, (np.arange(len(at))[:, None], joints), amounts)
    _, place = np.unique(np.round(at / 1e-5).astype(int), axis=0, return_inverse=True)
    order = np.argsort(place.reshape(-1), kind="stable")
    same = np.diff(place.reshape(-1)[order]) == 0
    apart = np.abs(np.diff(full[order], axis=0)).max(1)[same]
    assert same.sum() > 5000 and apart.max() < 0.02


def test_a_fitted_suit_is_not_fitted_again(suit):
    with pytest.raises(ValueError, match="already fitted"):
        fit.fit(suit[0])
