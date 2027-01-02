"""Act a story's lines with VoxCPM2 (Apache-2.0), and note when every word and sound starts.

  python voices.py audition --out out/audition                       # several voices per character, to choose from
  python voices.py story stories/boss.json --out out/boss/voices

Needs its own Python 3.12: `pip install torch==2.7.1 torchaudio==2.7.1 voxcpm "misaki[en]" faster-whisper speechbrain`. Runs without a graphics
card (about 6 seconds of work per second of speech on 4 cores). No real person's voice is copied: every voice is designed
from the words in `stories/cast.json`, and the chosen audition is kept in `assets/actors/voices/` so the character always sounds the same.

A turn is spoken as one performance, because very short texts come out badly, then cut into lines. Each turn is tried
several times; the best take has every word right, sounds most like the character, and keeps the character's pace.
`before` is text that is spoken for a run-up and then cut away. `who` moves the mouth; `voice` is given when somebody
borrows another voice; `phone` marks lines that are heard through a telephone, `muffled` lines behind a closed beak (`show` is their caption). Writes one WAV per line and `lines.json` for `stage.Speech`.
"""

import argparse
import difflib
import json
import os
import re
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torchaudio

ROOT = Path(__file__).resolve().parents[2]
CAST = json.loads((Path(__file__).resolve().parent / "stories/cast.json").read_text())
VOICES = ROOT / "assets/actors/voices"
letters = lambda s: re.sub(r"[^a-z']", "", s.lower().replace("’", "'"))  # noqa: E731
NAMES = {"wub": "wˈʌb"}                                                    # made-up names, which no dictionary knows


@lru_cache(1)
def engine():
    from voxcpm import VoxCPM
    return VoxCPM.from_pretrained(os.environ.get("VOXCPM", "openbmb/VoxCPM2"), load_denoiser=False, optimize=False)


def speak(text, how, seed, ref=None):
    torch.manual_seed(seed)
    a = engine().generate(text=f"({how}){text}", reference_wav_path=str(ref) if ref else None, cfg_value=2.0, inference_timesteps=10,
                          retry_badcase_ratio_threshold=2.0, retry_badcase_max_times=1)                # a voice that sobs on without end is cut short; the next take is better
    return np.asarray(a, np.float32), engine().tts_model.sample_rate


@lru_cache(1)
def _aligner():
    b = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
    return b.get_model().eval(), {c: i for i, c in enumerate(b.get_labels())}, b.sample_rate


def align(a, rate, words):
    """Start and end, in seconds, of each written word."""
    net, label, r16 = _aligner()
    x = torchaudio.functional.resample(torch.tensor(a)[None], rate, r16)
    with torch.inference_mode():
        p = torch.log_softmax(net(x)[0], -1)
    marks, owner = [], []
    for i, w in enumerate(words):
        for c in letters(w).upper():
            marks.append(label[c]); owner.append(i)
        marks.append(label["|"]); owner.append(-1)
    path, score = torchaudio.functional.forced_align(p, torch.tensor([marks[:-1]]), blank=0)
    spans, step = torchaudio.functional.merge_tokens(path[0], score[0]), x.shape[1] / p.shape[1] / r16
    out = [[1e9, 0.0] for _ in words]
    for s, i in zip(spans, owner):
        if i >= 0:
            out[i] = [min(out[i][0], s.start * step), max(out[i][1], s.end * step)]
    return out


@lru_cache(1)
def _sounds():
    from misaki import en
    said = {v: en.G2P(trf=False, british=v, fallback=None) for v in (False, True)}
    return {v: lambda w, g=g: NAMES.get(letters(w).removesuffix("'s")) or g(w)[0] for v, g in said.items()}


def heard(a, rate):
    from faster_whisper import WhisperModel
    heard.net = getattr(heard, "net", None) or WhisperModel("small", compute_type="int8")
    x = torchaudio.functional.resample(torch.tensor(a), rate, 16000).numpy()
    return " ".join(s.text for s in heard.net.transcribe(np.pad(x, (4000, 8000)), language="en")[0]).strip()


def same_words(a, b):
    def norm(s):
        s = " ".join(letters(w) for w in s.replace("10", "ten").replace("-", " ").split() if letters(w))
        for heard_as, meant in (("moustache", "mustache"), ("mommy", "mummy"), ("me so", "miso"), ("meso", "miso")):       # the same sounds
            s = s.replace(heard_as, meant)
        return s.split()
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


@lru_cache(1)
def _ear():
    from speechbrain.inference.speaker import EncoderClassifier
    return EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=str(Path.home() / ".cache/ecapa"))


def likeness(a, b, rate):
    """How much two recordings sound like the same speaker: about .5 to .9 for the same character here, under .35 for two different ones."""
    x, y = [torch.nn.functional.normalize(_ear().encode_batch(torchaudio.functional.resample(torch.tensor(q)[None], rate, 16000))[0, 0], dim=0) for q in (a, b)]
    return float(x @ y)


def even(a, rate):
    """Every turn at the same loudness, with the highest peaks rounded off."""
    h = rate // 50
    level = np.sqrt((a[: len(a) // h * h].reshape(-1, h) ** 2).mean(1))
    a = a * .13 / np.sqrt((level[level > level.max() * .15] ** 2).mean())
    return np.where(np.abs(a) > .6, np.sign(a) * (.6 + .3 * np.tanh((np.abs(a) - .6) / .3)), a).astype(np.float32)


def quiet_edges(a, rate, s, e, before, after, stop=False):
    """Widen [s, e] to where the sound really starts and stops, without going into the neighbours.

    `stop`: the last word ends with a closed mouth ("wink", "cat", "up"), so its last sound comes after a moment of silence."""
    h = rate // 100
    level = np.array([np.sqrt((a[i * h:(i + 1) * h] ** 2).mean()) for i in range(len(a) // h)])
    floor = max(level.max() * .02, 1e-4)
    i, j = int(s * 100), min(int(e * 100), len(level) - 1)
    while i > int(before * 100) and level[i - 1] > floor:
        i -= 1
    while j < min(int(after * 100), len(level)) - 1 and level[j + 1] > floor:
        j += 1
    last = min(int(after * 100), len(level)) - 1
    if stop:
        late = [q for q in range(j + 2, min(j + 19, last)) if level[q] > floor]
        if late:
            j = late[0]
            while j < last and level[j + 1] > floor:
                j += 1
    return max(before, i / 100 - .02), min(after, j / 100 + .05)


def cut(a, rate, turn, tone):
    """One performance -> its lines: (id, text, sound, [[start, end, sounds, word], ...])."""
    lead = turn.get("before", "").split()
    words = lead + [w for _, t in turn["lines"] for w in t.split()]
    times, n = align(a, rate, words), len(lead)
    british, total = CAST[tone].get("british", False), len(a) / rate
    for key, text in turn["lines"]:
        w = text.split(); k = times[n:n + len(w)]
        before = (times[n - 1][1] + k[0][0]) / 2 if n else 0.0
        after = (k[-1][1] + times[n + len(w)][0]) / 2 if n + len(w) < len(times) else total
        s, e = quiet_edges(a, rate, k[0][0], k[-1][1], before, after, letters(w[-1]).endswith(("k", "ck", "ke", "t", "te", "p", "pe", "ch")))
        x = a[int(s * rate):int(e * rate)].copy()
        m = int(.012 * rate)
        x[:m] *= np.linspace(0, 1, m); x[-2 * m:] *= np.linspace(1, 0, 2 * m)
        yield key, text, x, [[round(p - s, 3), round(q - s, 3), _sounds()[british](t), t] for (p, q), t in zip(k, w)]
        n += len(w)


def story(file, out, takes):
    out.mkdir(parents=True, exist_ok=True)
    (out / "takes").mkdir(exist_ok=True)
    lines = {}
    for n, turn in enumerate(json.loads(file.read_text())["turns"]):
        who = turn["who"]; tone = turn.get("voice", who); ref = VOICES / f"{tone}.wav"                     # whose mouth, and whose voice
        text = " ".join([turn.get("before", ""), *[t for _, t in turn["lines"]]]).strip()
        (voice, _), best = sf.read(ref, dtype="float32"), None
        name = f"{n:02d}_{who}_{zlib.crc32((tone + CAST[tone]['chosen'] + turn['how'] + text).encode()):08x}"      # a new voice or direction means new takes
        for seed in range(1, takes + 1):
            f = out / "takes" / f"{name}_{seed}.wav"
            if not f.exists():
                a, rate = speak(text, turn["how"], seed, ref)
                sf.write(f, a, rate, subtype="PCM_16")
            a, rate = sf.read(f, dtype="float32")
            right, like, pace = same_words(text, heard(a, rate)), likeness(a, voice, rate), len(text.split()) / (len(a) / rate)
            score = 10 * right + 6 * like - 3 * abs(np.log2(pace / turn.get("pace", CAST[tone]["pace"])))
            print(f"{n:02d} {who} take {seed}: words {right:.2f}, same voice {like:.2f}, {pace:.1f} words a second, score {score:.1f}", flush=True)
            if best is None or score > best[0]:
                best = score, seed, a, rate
        _, seed, a, rate = best
        a = even(a, rate)
        print(f"   -> take {seed}")
        for key, text, x, words in cut(a, rate, turn, tone):
            sf.write(out / f"{key}.wav", x, rate, subtype="PCM_16")
            if key in turn.get("show", {}):                                # captions that differ from what was said, as for a closed beak
                w = turn["show"][key].split(); n = len(x) / rate / len(w)
                words = [[round(i * n, 3), round((i + .9) * n, 3), "", q] for i, q in enumerate(w)]
            lines[key] = dict(who=who, text=text, dur=round(len(x) / rate, 3), words=words, phone=turn.get("phone") is True or key in (turn.get("phone") or []), muffled=key in turn.get("muffled", []))
    (out / "lines.json").write_text(json.dumps(lines, indent=1, ensure_ascii=False))


def audition(out, only):
    out.mkdir(parents=True, exist_ok=True)
    for who, c in CAST.items():
        for k, how in c["voices"].items():
            if not only or f"{who}_{k}" in only:
                a, rate = speak(c["audition"], how, 1)
                sf.write(out / f"{who}_{k}.wav", a, rate, subtype="PCM_16")
                print(who, k, f"{len(a) / rate:.1f} s", heard(a, rate), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["audition", "story"])
    p.add_argument("file", type=Path, nargs="?")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--takes", type=int, default=3)
    p.add_argument("--only", nargs="*", default=[], help="audition: for example otto_A miso_C")
    a = p.parse_args()
    audition(a.out, a.only) if a.what == "audition" else story(a.file, a.out, a.takes)


if __name__ == "__main__":
    main()
