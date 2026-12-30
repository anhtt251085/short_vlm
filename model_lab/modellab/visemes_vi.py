"""Vietnamese text to mouth shapes.

Vietnamese spelling follows pronunciation closely, so each written syllable can be read as
first sound + vowel + ending, and each part mapped to one of the mouth shapes that
blender/talk.py knows: MBP, FV, slight, A, mid, O, U, E, and rest.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .textnorm_vi import normalize

TONES = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}
ONSETS = ("ngh", "ng", "nh", "ch", "th", "tr", "ph", "kh", "gh", "gi", "qu",
          "b", "c", "d", "đ", "g", "h", "k", "l", "m", "n", "p", "r", "s", "t", "v", "x")
CODAS = ("ng", "nh", "ch", "c", "m", "n", "p", "t")
# Sounds that begin with a brief silence, which helps to find them in the audio
HISS = {"s", "x", "ch", "tr"}
STOPS = {"b", "c", "ch", "đ", "k", "p", "qu", "t", "th", "tr"}

# Vowel spelling (tone removed) -> mouth shapes with relative lengths
VOWELS = {
    "a": "A 2.8", "ă": "A 2.2", "â": "mid 2.2", "ơ": "mid 2.8", "e": "E 1.2 A 1.4", "ê": "E 2.8", "i": "E 2.6", "y": "E 2.6",
    "o": "O 2.8", "ô": "O 2.8", "u": "U 2.6", "ư": "E 2.4", "oo": "O 3", "ôô": "O 3",
    "ia": "E 1.8 mid 1.4", "ya": "E 1.8 mid 1.4", "iê": "E 1.8 mid 1.4", "yê": "E 1.8 mid 1.4",
    "ua": "U 1.8 mid 1.4", "uô": "U 1.6 O 1.6", "ưa": "E 1.8 mid 1.4", "ươ": "E 1.4 mid 1.8",
    # a rounded glide, then the main vowel
    "oa": "O 1.1 A 2.2", "oă": "O 1.1 A 1.8", "oe": "O 1.1 E 2", "uê": "U 1.1 E 2.2", "uy": "U 1.1 E 2.2", "uâ": "U 1.1 mid 2",
    "uơ": "U 1.1 mid 2.2", "uya": "U 1 E 1.4 mid 1.2", "uyê": "U 1 E 1.6 mid 1.2",
    # vowels that glide to an ending
    "ai": "A 2.2 E 1.4", "ay": "A 1.7 E 1.8", "ây": "mid 1.6 E 1.8", "ao": "A 2.1 O 1.5", "au": "A 1.6 U 1.8", "âu": "mid 1.6 U 1.8",
    "eo": "E 1.8 O 1.5", "êu": "E 1.8 U 1.5", "iu": "E 1.8 U 1.5", "oi": "O 2 E 1.4", "ôi": "O 2 E 1.4", "ơi": "mid 2 E 1.4",
    "ui": "U 1.9 E 1.4", "ưi": "E 3", "ưu": "E 1.7 U 1.6", "iêu": "E 1.4 mid 1 U 1.4", "yêu": "E 1.4 mid 1 U 1.4",
    "oai": "O 1 A 1.8 E 1.2", "oay": "O 1 A 1.5 E 1.4", "oao": "O 1 A 1.6 O 1.2", "oeo": "O 1 E 1.5 O 1.2", "uôi": "U 1.3 O 1.3 E 1.2",
    "ươi": "E 1.2 mid 1.4 E 1.2", "ươu": "E 1.2 mid 1.4 U 1.2", "uây": "U 1 mid 1.3 E 1.4", "uyu": "U 1 E 1.4 U 1.3",
}


@dataclass
class Unit:
    """One spoken syllable, or a possible pause (text == '')."""
    text: str
    shapes: list[tuple[str, float]] = field(default_factory=list)
    stop: bool = False       # begins with a brief silence
    hiss: bool = False       # begins with a hissing sound (s, x, ch, tr)
    pause: float = 0.0       # for pauses: how strongly the punctuation suggests one (0..1)

    @property
    def size(self) -> float:
        return sum(w for _, w in self.shapes)


def _pairs(s: str) -> list[tuple[str, float]]:
    p = s.split()
    return [(a, float(b)) for a, b in zip(p[::2], p[1::2])]


def plain(word: str) -> str:
    """Lower case with tone marks removed; vowel marks (â ă ê ô ơ ư) stay."""
    d = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if c not in TONES)
    return unicodedata.normalize("NFC", d)


def split_syllable(word: str) -> tuple[str, str, str] | None:
    """(first sound, vowel, ending), or None if this is not a Vietnamese syllable."""
    s = plain(word)
    onset = next((o for o in ONSETS if s.startswith(o)), "")
    rest = s[len(onset):]
    if onset == "gi" and (not rest or rest in CODAS):       # gì, gìn: the i is the vowel
        onset, rest = "gi", "i" + rest
    elif onset == "gi" and rest.startswith("ê"):            # giêng, giết
        rest = "i" + rest
    coda = next((c for c in CODAS if rest.endswith(c)), "")
    vowel = rest[: len(rest) - len(coda)]
    return (onset, vowel, coda) if vowel in VOWELS else None


def syllable(word: str) -> Unit | None:
    parts = split_syllable(word)
    if parts is None:
        return None
    onset, vowel, coda = parts
    out = []
    if onset in ("b", "m", "p"):
        out.append(("MBP", 1.0))
    elif onset in ("ph", "v"):
        out.append(("FV", 1.2))
    elif onset == "qu":
        out += [("slight", 0.6), ("U", 0.9)]
    elif onset and onset != "h":
        out.append(("slight", 0.9))
    out += _pairs(VOWELS[vowel])
    if coda in ("m", "p"):
        out.append(("MBP", 1.2))
    elif coda in ("ng", "c") and vowel in ("o", "ô", "u"):
        out.append(("MBP", 0.9))                            # ông, học, cũng end with the lips together
    elif coda:
        out.append(("slight", 1.1))
    return Unit(word, out, stop=onset in STOPS, hiss=onset in HISS)


def foreign(word: str) -> list[Unit]:
    """Rough shapes for words that are not Vietnamese (marketing, online): one unit per vowel group."""
    s = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if c.isalpha() and c.isascii())
    s = re.sub(r"(?<=[^aeiouy])e$", "", s) or s
    units = []
    for m in re.finditer(r"([^aeiouy]*)([aeiouy]+)([^aeiouy]*$)?", s):
        a, v, b = m.group(1), m.group(2), m.group(3) or ""
        lips = lambda c: "MBP" if re.search(r"[mbp]", c) else "FV" if re.search(r"[fvw]", c) else "slight"
        out = [(lips(a[-1:]), 0.9)] if a else []
        out += [({"a": "A", "e": "E", "i": "E", "y": "E", "o": "O", "u": "U"}[c], 2.4 / len(v[:2])) for c in v[:2]]
        if b:
            out.append((lips(b), 1.0))
        units.append(Unit(m.group(0), out, stop=a[-1:] in tuple("bdgkpqtc")))
    if not units and s:                                     # no vowel: an abbreviation, one letter at a time
        units = [Unit(c, [("slight", 1.0), ("E", 2.0)]) for c in s]
    return units


EN_DIGITS = dict(zip("0123456789", "zero one two three four five six seven eight nine".split()))


def to_units(text: str, dialect: str = "north", language: str = "vi") -> list[Unit]:
    """Syllables of the spoken text, with a possible pause before, between, and after them.

    English gets the rough shapes of `foreign`, which is enough for a cartoon mouth.
    """
    if language == "vi":
        spoken = normalize(text, dialect)
    else:
        spoken = re.sub(r"\d", lambda m: f" {EN_DIGITS[m.group()]} ", text).replace("%", " percent ").replace("'", "")
    units = [Unit("", pause=1.0)]
    for token in re.findall(r"[^\W\d_]+|[.!?…]+|[,;:–—\n]|-(?=\s)", spoken):
        if token[0].isalpha():
            one = syllable(token) if language == "vi" else None
            for u in [one] if one else foreign(token):
                if units[-1].text:
                    units.append(Unit("", pause=0.0))
                units.append(u)
        else:
            strength = 1.0 if token[0] in ".!?…" else 0.6
            if units[-1].text:
                units.append(Unit("", pause=strength))
            else:
                units[-1].pause = max(units[-1].pause, strength)
    if units[-1].text:
        units.append(Unit("", pause=1.0))
    units[-1].pause = 1.0
    return units
