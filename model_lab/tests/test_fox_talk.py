"""Mouth warp and lip-sync timing. Skipped where bpy is not installed."""

import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("bpy")
pytest.importorskip("skimage")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))

import talk  # noqa: E402

T = np.linspace(-0.9, 0.9, 13)
X = T * talk.W0
UPPER = talk.U0 + talk.LIFT0 * T ** 2
LOWER = UPPER - talk.GAP0 * talk.gap(T)
Y = np.full_like(X, -1.1)


def lips(name):
    m = talk.vec(name)
    return talk.warp(np.c_[X, Y, UPPER], m), talk.warp(np.c_[X, Y, LOWER], m)


@pytest.mark.parametrize("name", ["rest", "MBP"])
def test_closed_shapes_bring_the_lips_together(name):
    up, lo = lips(name)
    assert np.abs(up[:, 2] - lo[:, 2]).max() < 1e-6


def test_shapes_differ_as_expected():
    def size(name):
        up, lo = lips(name)
        return (up[:, 2] - lo[:, 2]).max(), np.ptp(up[:, 0])
    assert size("A")[0] > size("slight")[0] > 0
    assert size("U")[1] < size("O")[1] < size("A")[1] < size("E")[1]


def test_the_rest_of_the_head_does_not_move():
    far = np.array([[0.9, 0.2, 6.5], [0, 1.0, 6.0], [0.4, -0.5, 6.6]])
    assert np.allclose(talk.warp(far, talk.vec("A")), far)


def speech():
    """Two loud stretches with a pause, and a short silence before each stop consonant."""
    e = np.zeros(440)
    e[12:150] = e[210:410] = 0.8
    for i in (88, 245, 280, 310, 365, 373, 389):
        e[i:i + 3] = 0.0
    return e


def test_syllables_are_ordered_and_a_sensible_length():
    _, words, spans = talk.align(speech())
    assert [w[0] for w in words] == [w for part in talk.SYLLABLES for w, _ in part]
    assert all(0.05 < b - a < 0.6 for _, a, b in words)
    assert words[5][1] == pytest.approx(spans[1][0] * 0.01, abs=0.02)


def test_mouth_closes_for_lip_sounds_and_in_the_pause():
    e = speech()
    keys, _, _ = talk.align(e)
    times = np.arange(0, 4.6, 0.01)
    m = talk.mouth_track(keys, e, times)
    assert m[(times > 1.7) & (times < 1.95), 0].max() < 0.03
    for t, shape in keys:
        if shape == "MBP":
            assert np.interp(t - 0.03, times, m[:, 0]) < 0.08
    assert m[:, 0].max() > 0.6
