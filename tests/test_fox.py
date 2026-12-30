import json
import math
import subprocess

import numpy as np
import pytest

from app import fox
from app.illustrate import POSES, PROPS
from app.schemas import Beat, Brief, Visual

pytestmark = pytest.mark.skipif(not fox.available(), reason="Fox picture library not present")


def brief(*beats, **kw):
    return Brief(hook="h", cta="c", beats=[Beat(on_screen=o, voiceover=v, visual=Visual(pose=p, prop=q)) for o, v, p, q in beats], **kw)


def test_library_covers_every_pose_and_prop_the_brief_can_ask_for():
    for name in [*POSES, "explain"]:
        p = fox.pose(name)
        assert {"rest", "MBP", "A", "O", "U", "E", "FV", "slight"} <= set(p.mouths)
        assert p.eyes or name == "happy"          # the happy eyes are always closed
    for name in PROPS:
        assert name == "none" or fox.prop_picture(name) is not None


def test_mouth_choice_returns_the_shape_itself():
    p = fox.pose("idle")
    for name in ("MBP", "A", "O", "U", "E", "FV"):
        assert p.nearest_mouth(fox.lipsync.vec(name)) == name


def test_captions_keep_written_numbers_and_balance_lines():
    text = "Giảm 20% chi phí, rồi để dành cho ba tháng tới."
    units = fox.lipsync.to_units(text)
    words = fox.word_times(text, fox.spread(units, 5.0), "vi")
    assert [w[0] for w in words] == text.split()
    assert words[1][2] - words[1][1] > words[0][2] - words[0][1]      # "20%" takes four syllables to say
    lines = fox.chunks(words)
    assert " ".join(w[0] for g in lines for w in g) == text
    assert all(1 < len(g) <= 4 for g in lines)


@pytest.mark.parametrize("colour", ["#1f2a44", "#000000", "#ffffff", "#8b0000"])
def test_background_is_always_light(colour):
    assert fox.light(colour) @ (0.30, 0.59, 0.11) > 140


def tone(text, lang, path):
    """Stand-in voice: a wobbling tone about as long as the text takes to say."""
    sec = 0.22 * sum(1 for u in fox.lipsync.to_units(text, language=lang) if u.text)
    t = np.arange(int(sec * fox.RATE)) / fox.RATE
    f = path.with_suffix(".tone.wav")
    fox.write_wav(f, 0.5 * np.sin(2 * math.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * math.pi * 4 * t)))
    return f


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return {s["codec_type"]: s for s in json.loads(out)["streams"]}


@pytest.mark.parametrize("lang, a, b", [("vi", "Bạn bán được 5 đơn mỗi ngày.", "Hãy ghi lại chi phí."), ("en", "You sell 5 orders a day.", "Write down every cost.")])
def test_video_with_voice(tmp_path, lang, a, b):
    out = tmp_path / "v.mp4"
    br = brief(("One", a, "worried", "question"), ("Two", b, "celebrate", "none"))
    assert fox.render(br, lang, tmp_path, out, 10, None, True, tone) is True
    s = probe(out)
    assert (s["video"]["width"], s["video"]["height"]) == (1080, 1920)
    assert abs(float(s["video"]["duration"]) - float(s["audio"]["duration"])) < 0.15


def test_mouth_moves_with_the_voice_and_rests_between_scenes(tmp_path):
    br = brief(("One", "Bán hàng mỗi ngày.", "idle", "coins"), ("Two", "Ghi lại chi phí.", "idle", "none"))
    scenes, times, track, _, _, voiced = fox.plan(br, "vi", tmp_path, 10, True, tone)
    assert voiced
    talking = (times > scenes[0]["talk"][0][0]) & (times < scenes[0]["talk"][-1][1])
    assert track[talking, 0].max() > 0.5
    gap = (scenes[0]["talk"][-1][1] + scenes[1]["talk"][0][0]) / 2
    assert track[np.argmin(abs(times - gap)), 0] < 0.05


def test_failed_voice_still_gives_a_captioned_silent_video(tmp_path):
    br = brief(("One", "Bán hàng.", "idle", "none"), ("Two", "Ghi chép.", "happy", "clock"))
    scenes, times, track, sound, _, voiced = fox.plan(br, "vi", tmp_path, 9, True, lambda *a: None)
    assert not voiced and sound.max() == 0 and track[:, 0].max() == 0
    assert 8 <= times[-1] <= 10
    assert all(s["captions"] for s in scenes)
