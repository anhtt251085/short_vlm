"""Mouth warp and lip-sync timing. Skipped where bpy is not installed."""

import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("bpy")
pytest.importorskip("skimage")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))

import talk  # noqa: E402

def lip_edges(name):
    return talk.fm.lips(np.linspace(-0.3, 0.3, 25), talk.vec(name))


@pytest.mark.parametrize("name", ["rest", "MBP"])
def test_closed_shapes_bring_the_lips_together(name):
    up, lo = lip_edges(name)
    assert np.abs(up - lo).max() < 1e-9


def test_shapes_differ_as_expected():
    def size(name):
        up, lo = lip_edges(name)
        return (up - lo).max(), talk.vec(name)[1]
    assert size("A")[0] > size("slight")[0] > 0
    assert size("U")[1] < size("O")[1] < size("A")[1] <= size("E")[1]


def test_opening_the_mouth_leaves_the_upper_head_alone():
    far = np.array([[0.7, 0.2, 6.6], [0, 0.9, 6.3], [0.3, -0.6, 6.7]], np.float32)
    assert np.allclose(talk.fm.head_sdf(far, talk.vec("A")), talk.fm.head_sdf(far), atol=2e-3)


def fake_speech(units, unit=0.045, hop=0.01):
    """Loudness for a text with known word times: silence at pauses, a dip before each stop consonant."""
    rng = np.random.default_rng(0)
    e, times = [], []
    for i, u in enumerate(units):
        if u.text:
            n = int(u.size * unit * rng.uniform(0.8, 1.25) / hop)
            times.append((u.text, len(e) * hop, (len(e) + n) * hop))
            x = np.full(n, 0.8)
            if u.stop:
                x[:3] = 0.0
            e += list(x)
        elif i in (0, len(units) - 1):
            e += [0.0] * 15
        elif u.pause:
            e += [0.0] * (55 if u.pause == 1 else 28)
    return np.array(e), times


TEXTS = [
    talk.LINE,
    "Chào các bạn, mình là Cáo. Hôm nay có 3 cách giảm 20% chi phí marketing!",
    "Đừng vội mở rộng. Hãy giữ khách hàng cũ, quản lý dòng tiền, rồi mới tăng quảng cáo.",
]


@pytest.mark.parametrize("text", TEXTS)
def test_words_land_close_to_their_true_times(text):
    units = talk.to_units(text)
    e, times = fake_speech(units)
    spans = talk.align(e, units)
    assert len(spans) == len(units)
    assert all(a[2] == b[1] for a, b in zip(spans, spans[1:]))            # no gaps or overlaps
    err = np.array([abs(s[1] - t[1]) for s, t in zip([s for s in spans if s[0]], times)])
    assert err.mean() < 0.06 and err.max() < 0.25


def test_mouth_closes_for_lip_sounds_and_in_pauses():
    units = talk.to_units(TEXTS[0])
    e, _ = fake_speech(units)
    spans = talk.align(e, units)
    keys, parts = talk.mouth_keys(units, spans), talk.phrases(spans)
    times = np.arange(0, len(e) * 0.01, 0.01)
    m = talk.mouth_track(keys, e, times)
    assert len(parts) == 2
    assert m[(times > parts[0][1] + 0.18) & (times < parts[1][0] - 0.12), 0].max() < 0.05
    for t, shape in keys:
        if shape == "MBP":
            assert np.interp(t - 0.03, times, m[:, 0]) < 0.12
    assert m[:, 0].max() > 0.45


def test_too_little_audio_is_reported():
    with pytest.raises(ValueError, match="too short"):
        talk.align(np.full(20, 0.5), talk.to_units(TEXTS[2]))


def test_gestures_and_blinks():
    parts = [(0.2, 1.5), (2.1, 4.0), (4.8, 12.0)]
    assert talk.gesture(1.0, parts) == 0 and talk.gesture(3.0, parts) == 1 and talk.gesture(6.0, parts) == 0
    b = talk.blink_times(parts, 13.0)
    assert b == sorted(b) and max(np.diff(b)) <= 4.0 and min(np.diff(b)) > 0.8


@pytest.mark.parametrize("offset", [0.0, 0.01, 0.02, 0.03])
def test_lip_closure_is_never_lost_between_video_frames(offset):
    units = talk.to_units("Ba mẹ mua bán.")
    e, _ = fake_speech(units)
    keys = talk.mouth_keys(units, talk.align(e, units))
    times = np.arange(offset, len(e) * 0.01, 1 / 24)
    m = talk.mouth_track(keys, e, times)
    for t in [t for t, shape in keys if shape == "MBP"]:
        assert m[np.abs(times - t + 0.03) < 0.025, 0].min() < 0.06


def test_mouth_moves_smoothly_between_sounds():
    units = talk.to_units(TEXTS[2])
    e, _ = fake_speech(units)
    times = np.arange(0, len(e) * 0.01, 1 / 30)
    m = talk.mouth_track(talk.mouth_keys(units, talk.align(e, units)), e, times)
    assert np.abs(np.diff(m[:, 1])).max() < 0.05          # lip width glides
    assert np.abs(np.diff(m[:, 0], 2)).max() < 0.55       # no sudden jerks of the jaw
