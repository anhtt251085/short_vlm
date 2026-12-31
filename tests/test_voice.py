import wave

import numpy as np

from app import voice


class Fake:
    def __init__(self, *seconds):
        self.seconds, self.used = list(seconds), []

    def infer(self, text, voice):
        self.used.append(voice)
        return 0.02 * np.sin(np.arange(int(self.seconds.pop(0) * voice_rate)) * 0.02)


voice_rate = voice.RATE
TEXT = "Hãy dành năm phút ghi lại thu chi."


def test_voice_is_the_chosen_one_and_loud_enough(tmp_path, monkeypatch):
    fake = Fake(2.0)
    monkeypatch.setattr(voice, "_model", lambda: fake)
    out = voice.make_voice(TEXT, "vi", tmp_path / "v.mp3")
    with wave.open(str(out)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    assert fake.used == [voice.VOICE]
    assert 0.09 < np.sqrt((a ** 2).mean()) < 0.13 and np.abs(a).max() <= 0.951


def test_cut_off_or_rambling_speech_is_made_again(tmp_path, monkeypatch):
    fake = Fake(0.2, 30.0, 2.0)
    monkeypatch.setattr(voice, "_model", lambda: fake)
    with wave.open(str(voice.make_voice(TEXT, "vi", tmp_path / "v.mp3"))) as w:
        assert abs(w.getnframes() / voice.RATE - 2.0) < 0.01


def test_no_other_speaker_when_the_voice_fails(tmp_path, monkeypatch):
    def broken():
        raise RuntimeError("no model")
    monkeypatch.setattr(voice, "_model", broken)
    assert voice.make_voice(TEXT, "vi", tmp_path / "v.mp3") is None


def test_models_come_from_this_computer_first():
    from huggingface_hub import constants
    from app.listen import from_disk
    seen = []
    assert from_disk(lambda: seen.append(constants.HF_HUB_OFFLINE) or "model") == "model" and seen == [True]

    def missing():
        seen.append(constants.HF_HUB_OFFLINE)
        if constants.HF_HUB_OFFLINE:
            raise OSError("not here yet")
        return "downloaded"
    assert from_disk(missing) == "downloaded" and seen == [True, True, False] and not constants.HF_HUB_OFFLINE
