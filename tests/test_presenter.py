import json
import math
import subprocess

import numpy as np
import pytest

from app import presenter as fox
from app.illustrate import POSES, PROPS
from app.schemas import Beat, Brief, Visual

pytestmark = pytest.mark.skipif(not fox.available(), reason="Fox picture library not present")


def brief(*beats, **kw):
    return Brief(hook="h", cta="c", beats=[Beat(on_screen=o, voiceover=v, visual=Visual(pose=p, prop=q)) for o, v, p, q in beats], **kw)


def test_library_covers_every_pose_and_prop_the_brief_can_ask_for():
    f = fox.character()
    for name in [*POSES, "explain"]:
        assert fox.ACTING[name][0] in f.faces
        for k in range(1, f.steps + 1):
            assert f"{name}_{k}" in f.boxes and (name not in f.front or f"{name}_{k}_hand" in f.boxes)
    for name in PROPS:
        assert name == "none" or fox.thing(name) is not None


def test_mouth_blends_smoothly_and_hits_the_library_pictures():
    f = fox.character()
    exact = [f.opens[3], f.lips[1], 0, 0, 0, 0]
    for mood, q in ((-1, 0), (0, 1), (1, 2)):
        assert np.allclose(f.mouth_picture(exact, mood), f.mouths[q, 1, 3], atol=0.01)
    walk = [f.mouth_picture([o, 0.30, 0, 0, 0, 0], 0.5) for o in np.linspace(0, 1, 41)]
    steps = [np.abs(b - a).mean() for a, b in zip(walk, walk[1:])]
    assert max(steps) < 0.12 * sum(steps)


def test_expressions_grow_out_of_the_neutral_face():
    f = fox.character()
    for e in f.expressions:
        walk = [f.eye_picture(e, k) for k in np.linspace(0, 1, 13)]
        assert np.array_equal(walk[0], f.faces["neutral"][0])
        steps = [np.abs(b - a).mean() for a, b in zip(walk, walk[1:])]
        assert max(steps) < 0.25 * sum(steps)


def test_turning_keeps_the_neck_in_place_and_moves_by_the_nod():
    im = np.zeros((101, 101, 4), np.uint8)
    im[48:53, 48:53] = 255
    out, (x0, y0) = fox.Presenter._turn(im, (20, 30), (70, 80), 30, (4, -7))
    out = out[..., 3].astype(float)
    y, x = np.mgrid[:out.shape[0], :out.shape[1]]
    assert abs((out * x).sum() / out.sum() + x0 - 74 * fox.SIZE) < 0.1 and abs((out * y).sum() / out.sum() + y0 - 73 * fox.SIZE) < 0.1
    im = np.zeros((101, 101, 4), np.uint8)
    im[18:23, 48:53] = 255                       # a point above the pivot leans to the right
    out, (x0, _) = fox.Presenter._turn(im, (0, 0), (50, 50), 10)
    out = out[..., 3].astype(float)
    assert (out * x).sum() / out.sum() + x0 > 54 * fox.SIZE


def test_emotions_and_gestures_never_jump():
    t = np.arange(0, 12, 1 / fox.FPS)
    poses = [("idle", "worried", "thinking", "celebrate")[min(int(x // 3), 3)] for x in t]
    level = 0.5 + 0.5 * np.sin(t * 25)
    acts = fox.perform(t, poses, level, [(0.3, 2.8), (3.3, 5.8), (6.3, 8.8), (9.3, 11.5)], np.tile(fox.lipsync.vec("rest"), (len(t), 1)), [1.5])
    get = lambda q: np.array([a[q] for a in acts])
    assert np.abs(np.diff(get("mood"))).max() < 0.15 and np.ptp(get("mood")) > 1.5
    assert np.abs(np.diff(get("tilt"))).max() < 0.6 and np.abs(get("tilt")).max() < 9
    assert np.abs(np.diff(get("nod")[:, 1])).max() < 5
    for name, amount in (("gesture", "reach"), ("face", "amount")):
        for a, b in zip(acts, acts[1:]):
            assert abs(a[amount] - b[amount]) < 0.30
            if a[name] != b[name]:                       # only ever changes at rest
                assert max(a[amount], b[amount]) < 0.05
    assert [a["gesture"] for a in acts][::len(acts) // 4 + 1] and acts[-1]["gesture"] == "celebrate"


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


def test_headline_stays_above_the_ears_with_even_lines():
    long = "Quán cà phê của Minh đông khách ngày khai trương rồi vắng dần"
    for text in ("Theo dõi Cáo nhé!", "Minh định giảm giá", "Quán cà phê của Minh đông khách…", long):
        assert 135 + max(0, (300 - fox.headline(text, "#ffb703").height) // 2) + fox.headline(text, "#ffb703").height <= 460
    f = fox.font(82)
    assert fox.headline("Minh định giảm giá nửa thực đơn", "#ffb703").width < f.getlength("Minh định giảm giá nửa") + 140


def test_a_layer_outside_the_picture_is_left_out():
    from PIL import Image
    frame = Image.new("RGB", (100, 100), "white")
    for x, y in ((-60, 10), (120, 10), (10, -60), (10, 120)):
        fox.Presenter._lay(frame, np.full((40, 40, 4), 255, np.uint8), x, y)
    assert np.asarray(frame).min() == 255
