"""What makes people stop and stay: the opening, the sound, clothes and exercises that match the words, and grand places."""
import json
import subprocess

import numpy as np
import pytest

from app import actors, director, hook, sound, world, writer
from app.actors import LOOKS, OUTFITS
from app.schemas import Act, Beat, Brief, Episode, Role, Visual


def script(story, character="leopard"):
    return writer.plain_script(Episode(id="0" * 12, story=story, character=character, outfit=""))


def loudness(f):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(out.rsplit("I:", 1)[1].split("LUFS")[0]), float(out.rsplit("Peak:", 1)[1].split("dBFS")[0])


def voice(seconds=8, rate=24000):
    t = np.arange(rate * seconds) / rate
    return (0.3 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * t / 4) > 0)).astype(np.float32)


@pytest.mark.parametrize("style", ["fox", "buffalo"])
def test_the_sound_track_is_as_loud_as_phones_expect(tmp_path, style):
    out = tmp_path / "x.wav"
    sound.mix(voice(), 24000, [(0, "open"), (2, "cut"), (5, "joy")], [(0, 0), (4, 2)], [(0, 8, "cafe", False)], style, tmp_path, out)
    level, peak = loudness(out)
    assert abs(level - sound.LOUD) < 1.5 and peak <= -0.5


def test_a_video_without_a_voice_still_has_music(tmp_path):
    sound.mix(np.zeros(24000 * 6, np.float32), 24000, [(0, "open")], [(0, 1)], [], "cat", tmp_path, tmp_path / "x.wav")
    assert loudness(tmp_path / "x.wav")[0] > -20


def test_music_steps_back_while_somebody_speaks(tmp_path, monkeypatch):
    """The same music, heard with the voice taken out again, is quieter under the words than in the pause."""
    heard = {}
    monkeypatch.setattr(sound, "music", lambda s, m, k: np.full((int(s * sound.SR), 2), 0.1, np.float32) * np.sin(2 * np.pi * 3000 * np.arange(int(s * sound.SR)) / sound.SR)[:, None].astype(np.float32))
    sound.mix(voice(), 24000, [], [(0, 1)], [], "fox", tmp_path, tmp_path / "x.wav")
    import wave
    with wave.open(str(tmp_path / "x.wav")) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)[:, 0].astype(float)
    for name, at in (("speaking", 1.0), ("pause", 3.0)):
        part = a[int(at * sound.SR): int((at + .4) * sound.SR)]
        f = np.abs(np.fft.rfft(part * np.hanning(len(part)))); heard[name] = f[round(3000 * .4)]
    assert heard["pause"] > 1.5 * heard["speaking"]


def test_every_character_has_music_of_their_own():
    from app.cast import CAST
    assert set(sound.STYLES) == set(CAST) and len({v[:4] for v in sound.STYLES.values()}) == len(CAST)


@pytest.mark.parametrize("kind", ["open", "cut", "pop", "big", "joy", "sad", "shock", "tap", "step", "coin", "end"])
def test_every_effect_sounds_and_ends_quietly(kind):
    a = sound.cue(kind)
    assert np.abs(a).max() > 0.05 and np.abs(a[-200:]).max() < 0.05


def test_the_strongest_word_of_the_opening_is_in_colour():
    assert hook.strongest("8/10 khách nói cùng một điều".split()) == {0}
    assert hook.strongest("Quán cà phê vắng dần".split()) == {1, 2}


def test_opening_line_arrives_word_by_word_and_fits():
    from app.presenter import font, wrap
    for text in ("Lưng cứng?", "Một tháng sau khai trương quán vắng dần và không ai quay lại nữa"):
        shown = hook.title(text, (255, 180, 0), font, wrap)
        ink = [np.asarray(shown(n))[..., 3].astype(bool).sum() for n in range(1, shown.words + 1)]
        assert ink == sorted(ink) and ink[0] < ink[-1] or shown.words == 1
        a = np.asarray(shown(shown.words))[..., 3]
        assert a[:, :8].max() < 40 and a[:, -8:].max() < 40 and shown(1).height < 520


def test_cues_never_pile_up():
    scenes = [dict(start=i * 3.0, end=i * 3.0 + 3, beat=Beat(on_screen="x", voiceover="x", visual=Visual(pose="idle"))) for i in range(3)]
    acting = [[(0.0, [Act(who="Lan", action="cheer", feeling="joy")])], [], []]
    things = [[world.Moment(0.1, 2, "coins", "", False)], [world.Moment(3.0, 5, "gift", "", True)], []]
    cues, moods, places = hook.listen(scenes, acting, things, [], [world.Shot(0, "cafe", False)], 9.0)
    times = [t for t, _ in cues]
    assert min(np.diff(times)) > 0.25 and cues[0] == (0.0, "open") and "end" in [c for _, c in cues]
    assert moods[-1][1] == 2 and places == [(0, 9.0, "cafe", False)]


@pytest.mark.parametrize("look", list(LOOKS))
@pytest.mark.parametrize("outfit", list(OUTFITS))
def test_everybody_can_wear_everything_or_the_nearest_thing(look, outfit):
    a = actors.Actor(look, outfit, "red")
    f = np.full((480, 460, 3), 210, np.uint8)
    for action in ("walk", "sit", "sleep"):
        a.draw(f, np.array([[230, 0, 200], [0, -230, 440], [0, 0, 1.0]]), action, "happy", 1.0, 1.0)
    assert (f != 210).any(-1).mean() > 0.05


def test_new_clothes_stay_on_until_the_next_change():
    b = script("Lan mặc váy xanh đi làm. Lan nói chuyện với khách. Buổi tối Lan mặc áo dài đến đám cưới. Lan chào mọi người.")
    worn = [x.visual.actors[0].wears for x in b.beats if x.visual.actors]
    assert worn[0] == "dress" and worn[1] == "dress" and worn[2:] == ["aodai"] * len(worn[2:]) and len(worn) >= 3


@pytest.mark.parametrize("words,action", [("Nam squat mười lần", "squat"), ("Nam vươn vai rồi cười", "stretch"), ("Nam chạy bộ quanh hồ", "jog"), ("Nam giữ plank hai mươi giây", "plank"), ("Nam hít thở sâu một phút", "breathe")])
def test_the_exercise_that_is_named_is_the_one_shown(words, action):
    b = script(words + ". Nam thấy khỏe hơn nhiều.", "tiger")
    assert b.beats[0].visual.actors[0].action == action and b.cast[0].outfit == "sport"


def test_a_king_of_the_past_looks_like_one():
    b = script("Vua Lý Thái Tổ hỏi các quan có nên dời đô không. Các quan đồng ý.", "buffalo")
    assert [r.outfit for r in b.cast][:2] == ["king", "mandarin"] and not LOOKS[b.cast[0].look].female
    assert world.find_place("Vua hỏi các quan".split()) == "palace" and world.find_place("Trong bảo tàng có một chiếc trống đồng".split()) == "museum"


def test_kings_are_not_seen_where_the_word_means_something_else():
    b = script("Chị Mai mở quán cơm. Khách khen quán ngon.", "fox")
    assert all(r.outfit not in ("king", "mandarin", "ancient") for r in b.cast)


def test_free_hands_and_no_dress_for_men():
    roles = [Role(name="Nam", look="man", outfit="sport")]
    b = Brief(hook="x", cta="x", cast=roles, beats=[Beat(on_screen="x", voiceover="x", visual=Visual(actors=[Act(who="Nam", action="squat", holds="book", wears="dress")]))])
    director.repair(b)
    a = b.beats[0].visual.actors[0]
    assert a.holds == "" and a.wears == ""


def test_ai_writer_is_told_how_to_open_and_how_to_dress_people():
    from app.cast import CAST
    p = writer.system_prompt(CAST["leopard"])
    assert "two seconds" in p and all(o in p for o in OUTFITS)
    act = json.dumps(writer.SCRIPT)
    assert '"wears"' in act and '"colour"' in act


def test_numbers_written_as_words_count_as_given():
    from app.review import spelled
    assert spelled("Tám người, hai mươi lăm nghìn, mười phút, one hour") >= {"8", "25", "10", "1"} and "9" not in spelled("Tám người")


def test_nobody_talks_with_closed_eyes():
    a = actors.Actor("man", "sport", "blue")
    assert {a.face("joy", t / 7, True, "shut") for t in range(40)} == {("shut", "smile")}


def test_things_take_the_colour_of_the_words():
    from app import world
    assert world.dyes("Lan có chiếc khăn lụa màu cam. Trưa mặc váy xanh, tối mặc áo dài đỏ.") == {"scarf": "orange", "dress": "blue", "ao_dai": "red"}
    assert world.dyes("She wore a red silk dress") == {"dress": "red"} and world.dyes("Lan mặc váy. Lá vàng rơi.") == {}


@pytest.mark.parametrize("name", ["scarf", "dress", "ao_dai", "handbag"])
def test_a_dyed_thing_shows_that_colour(name):
    from app.scenery import thing
    a, b = thing(name).astype(int), thing(name, "blue").astype(int)
    changed = np.abs(a - b).sum(-1) > 30
    assert (a[..., 3] == b[..., 3]).all() and changed.sum() > .3 * (a[..., 3] > 200).sum()
    r, _, blue, _ = b[changed].mean(0)
    assert blue > r + 40


def test_a_scarf_is_worn_when_the_words_say_so():
    from app import world
    assert all(map(world.scarf_worn, ["Lan quàng khăn cam đi dạo phố.", "Mặc áo dài đỏ, khăn cam vẫn ở cổ.", "She wears a red scarf."]))
    assert not any(map(world.scarf_worn, ["Lan nhận ra mình có chiếc khăn lụa màu cam.", "Lan vẫn vui. Khăn rất đẹp."]))


@pytest.mark.parametrize("look", list(LOOKS))
def test_a_scarf_goes_with_any_clothes(look):
    base = np.array([[590., 0, 540], [0, -590., 1500], [0, 0, 1]])
    def paint(scarf):
        f = np.full((1920, 1080, 3), 200, np.uint8)
        actors.Actor(look, "aodai", "blue").draw(f, base, "stand", "happy", 1.0, 1.0, scarf=scarf)
        return f.astype(int)
    changed = (np.abs(paint("orange") - paint("")).sum(-1) > 60).sum()
    assert changed == 0 if LOOKS[look].child else changed > 3000


def test_clothes_wait_for_the_words_and_are_not_hidden():
    act = lambda action, wears="": [Act(who="Lan", action=action, feeling="happy", wears=wears)]
    beat = lambda text, a: Beat(on_screen="x", voiceover=text, visual=Visual(actors=a))
    b = Brief(hook="x", caption="x", cta="x", cast=[Role(name="Lan", look="woman", outfit="coat", colour="grey")], beats=[
        beat("Lan mặc gì đây?", act("think")), beat("Buổi sáng Lan khoác áo khoác dài đi dạo.", act("walk")),
        beat("Buổi trưa Lan mặc váy xanh đi làm.", act("work", "dress")), beat("Lan làm việc chăm chỉ.", act("work", "dress"))])
    director.show_clothes(b)
    assert b.cast[0].outfit == "casual"
    assert [(q.visual.actors[0].wears, q.visual.actors[0].action) for q in b.beats] == [("", "think"), ("coat", "walk"), ("dress", "stand"), ("dress", "work")]


def test_the_music_can_stop_and_start_again(tmp_path):
    """While a character stops time there is no music, only the effects asked for."""
    import wave

    def level(silent):
        out = tmp_path / f"{len(silent)}.wav"
        sound.mix(np.zeros(24000 * 9, np.float32), 24000, [(5, "tick")], [(0, 1)], [], "fox", tmp_path, out, silent=silent)
        with wave.open(str(out)) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float).reshape(-1, w.getnchannels())[:, 0] / 32768
        part = lambda s, e: float(np.sqrt((a[int(s * sound.SR):int(e * sound.SR)] ** 2).mean()))  # noqa: E731
        return part(1, 3), part(3.5, 4.8), part(6.5, 8.5)
    before, during, after = level([(3, 6)])
    assert during < before / 100 and after > before / 4
    assert level([])[1] > before / 4


@pytest.mark.parametrize("kind", ["tick", "freeze", "go", "ring", "beep", "glitch", "purr", "pulse", "flat", "buzz", "lock", "boing", "squeak", "whine", "news", "chomp", "print", "creak", "beam", "knock"])
def test_the_clock_sounds_are_heard_and_not_too_loud(kind):
    a = sound.cue(kind)
    assert .05 < np.abs(a).max() <= 1.0 and np.abs(a[-200:]).max() < .05
