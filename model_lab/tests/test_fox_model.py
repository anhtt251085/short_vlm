"""Builds the Blender Fox at low density. Skipped where bpy is not installed (see blender/requirements.txt)."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("bpy")
pytest.importorskip("skimage")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))

import bpy  # noqa: E402
import fox_model  # noqa: E402


@pytest.fixture(scope="module")
def rig():
    return fox_model.build(density=0.02)[1]


def visible(name):
    return not bpy.data.objects[name].hide_render


@pytest.mark.parametrize("pose", list(fox_model.POSES))
def test_every_pose_shows_one_face_and_one_paw_per_hand(rig, pose):
    fox_model.apply_pose(rig, pose)
    assert sum(visible(f"head_{k}") for k in ("closed", "open", "worried")) == 1
    for tag in "LR":
        assert sum(visible(f"paw_{k}.{tag}") for k in ("relaxed", "open", "fist")) == 1
        assert sum(visible(f"brow_{k}.{tag}") for k in ("calm", "worried", "raised")) == 1
        assert visible(f"lid_open.{tag}") != visible(f"lid_shut.{tag}")


def test_arms_reach_their_targets_and_idle_resets(rig):
    fox_model.apply_pose(rig, "happy")
    for tag in "LR":
        want = fox_model.POSES["happy"][tag]["wrist"]
        assert (rig.pose.bones[f"hand.{tag}"].head - fox_model.Vector(want)).length < 0.02
    fox_model.apply_pose(rig, "celebrate")
    assert rig.location.z > 0
    fox_model.apply_pose(rig, "idle")
    assert rig.location.z == 0
    assert (rig.pose.bones["head"].matrix.translation - rig.data.bones["head"].matrix_local.translation).length < 1e-4


def test_everything_follows_the_rig(rig):
    loose = [o.name for o in bpy.data.collections["Fox"].objects if o != rig and o.parent != rig]
    assert loose == []
