"""Builds the Blender Fox at low density. Skipped where bpy is not installed (see blender/requirements.txt)."""

import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("bpy")
pytest.importorskip("skimage")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))

import bpy  # noqa: E402
import fox_model  # noqa: E402


@pytest.fixture(scope="module")
def rig():
    return fox_model.build()[1]


def visible(name):
    return not bpy.data.objects[name].hide_render


@pytest.mark.parametrize("pose", list(fox_model.POSES))
def test_every_pose_shows_one_face_and_one_paw_per_hand(rig, pose):
    fox_model.apply_pose(rig, pose)
    assert visible("head") and visible("tongue") == (fox_model.POSES[pose].get("mouth", "closed") != "closed")
    for tag in "LR":
        assert sum(visible(f"paw_{k}.{tag}") for k in fox_model.PAWS) == 1


def test_arms_reach_their_targets_and_idle_resets(rig):
    fox_model.apply_pose(rig, "idle")
    for tag in "LR":
        want = fox_model.POSES["idle"][tag]["wrist"]
        assert (rig.pose.bones[f"hand.{tag}"].head - fox_model.Vector(want)).length < 0.02
    fox_model.apply_pose(rig, "celebrate")
    fox_model.apply_pose(rig, "idle")
    assert abs(rig.location.z - fox_model.LEG) < 1e-6      # feet on the floor
    bpy.context.view_layer.update()
    sole = bpy.data.objects["sole.L"]
    assert abs(min((sole.matrix_world @ v.co).z for v in sole.data.vertices)) < 0.03


def test_everything_follows_the_rig(rig):
    loose = [o.name for o in bpy.data.collections["Fox"].objects if o != rig and o.parent != rig]
    assert loose == []


def test_blink_closes_the_eyes_and_opens_them_again(rig):
    lid = bpy.data.objects["lid_upper.L"].data
    low = lambda: min(v.co.z for v in lid.vertices)
    fox_model.set_lids()
    start = low()
    fox_model.set_lids(blink=1.0)
    assert low() < start - 0.15
    fox_model.set_lids()
    assert low() == pytest.approx(start, abs=1e-6)


def test_expressions_move_brows_and_lids_gradually(rig):
    points = lambda tag: np.array([p.co[:3] for p in bpy.data.objects[f"brow.{tag}"].data.splines[0].points])
    fox_model.set_expression("neutral")
    start = points("L")
    fox_model.set_expression("raised", 0.5)
    half = points("L")
    fox_model.set_expression("raised")
    full = points("L")
    assert (full[:, 2] - start[:, 2]).min() > 0.05                                    # the whole brow goes up
    assert np.allclose(half[:, 2], (start[:, 2] + full[:, 2]) / 2, atol=0.01)         # and is halfway at half strength
    fox_model.set_expression("worry")
    worry = points("L")
    assert worry[0, 2] > start[0, 2] and worry[-1, 2] < start[-1, 2]                  # inner end up, outer end down
    fox_model.set_expression("neutral")
    assert np.allclose(points("L"), start, atol=1e-5)
