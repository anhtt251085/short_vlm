"""What every story with the worldwide cast shares: timing, English lip-sync, two sets, shots, and rendering.

Times are seconds. A "key list" is [(time, value), ...]; values may be numbers or tuples and are eased between keys.
Voices come as a folder with one WAV per line and `lines.json` (see README): who speaks, how long, and when each word starts.
"""

import json
import math
import time
import wave
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
from kit import ball, box, circle, cyl, gradient, lathe, light, lin, plate, tube

# ------------------------------------------------------------------ time


def key(keys, t):
    """Value of a key list at time t, easing in and out."""
    if t <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    for (a, v), (b, w) in zip(keys, keys[1:]):
        if t < b:
            k = (t - a) / (b - a)
            k = k * k * (3 - 2 * k)
            return np.asarray(v, float) * (1 - k) + np.asarray(w, float) * k
    return np.asarray(keys[-1][1], float)


def pop(t, at, length=.35):
    """0 before `at`, then a quick move to 1 that goes a little too far and settles."""
    k = np.clip((t - at) / length, 0, 1)
    return 0.0 if k <= 0 else float(1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2)


def blink(t, times):
    return max([0.0] + [1 - abs(t - b) / .11 for b in times if abs(t - b) < .11])


def planned(name, pauses, letters=None):
    """A timetable from a story's text: {line id: pause before it} -> {line id: (planned start, planned length)}.

    Everything in the story can then hang on the lines ("when b1 starts") and moves along when the text or a voice changes.
    `letters` keeps the length of a line whose words changed after the pictures were drawn.
    """
    story = json.loads((Path(__file__).resolve().parent / f"stories/{name}.json").read_text())
    text, t, out = {k: w for turn in story["turns"] for k, w in turn["lines"]}, 0.0, {}
    for k, pause in pauses.items():
        length = .30 + .058 * (letters or {}).get(k, len(text[k]))
        out[k] = (round(t + pause, 3), round(length, 3))
        t += pause + length
    return out


# ------------------------------------------------------------------ speech

# Mouth for each sound: open, round, wide. Small letters are IPA, capitals are the double vowels of the voice engine.
SOUND = {**{c: (1.0, 0, .15) for c in "ɑa"}, "æ": (.9, 0, .35), "ɐ": (.55, 0, .2), "ʌ": (.7, 0, .15), "ə": (.4, 0, .15), "ᵊ": (.3, 0, .1), "ɜ": (.45, .4, 0), "ɛ": (.65, 0, .45), "e": (.5, 0, .5),
         "i": (.28, 0, .9), "ɪ": (.38, 0, .5), "u": (.30, 1, 0), "ʊ": (.35, .8, 0), "ɔ": (.75, .55, 0), "ɒ": (.85, .35, 0), "o": (.5, .9, 0),
         "A": (.5, 0, .6), "I": (.85, 0, .4), "W": (.8, .4, 0), "O": (.6, .9, 0), "Q": (.6, .9, 0), "Y": (.6, .7, 0),
         **{c: (0, 0, 0) for c in "mbp"}, **{c: (.12, 0, .35) for c in "fv"}, "w": (.2, 1, 0), "ɹ": (.28, .45, 0), **{c: (.25, .6, 0) for c in "ʃʒʧʤ"}}


class Speech:
    """The spoken lines, and the clock of the story.

    A story is written for planned times. Real voices are never exactly that long, so the acting is stretched while a line is
    spoken and kept as planned in between. `real` and `plan` turn one time into the other.
    """

    def __init__(self, folder, plan):
        """plan: line id -> (planned start, planned length)."""
        self.lines, self.folder = json.loads((Path(folder) / "lines.json").read_text()), Path(folder)
        p, r, self.at = [0.0], [0.0], {}
        for k, (start, length) in plan.items():
            self.at[k] = r[-1] + start - p[-1]
            p += [start, start + length]; r += [self.at[k], self.at[k] + self.lines[k]["dur"]]
        self._p, self._r, at = np.array([*p, p[-1] + 600]), np.array([*r, r[-1] + 600]), self.at
        self.end = max(at[k] + self.lines[k]["dur"] for k in at)
        n = int((self.end + 2) * 100)
        self.track = {}
        for k, t0 in at.items():
            l = self.lines[k]
            m = self.track.setdefault(l["who"], np.zeros((n, 4)))
            for a, b, sounds, _ in l["words"] if not l.get("muffled") else ():
                s = [c for c in (sounds or "") if c.isalpha() or c == "ᵊ"]
                if not s:
                    continue
                b = min(b, l["dur"])
                w = np.array([2.0 if SOUND.get(c, (0,))[0] >= .28 and c != "ɹ" else 1.0 for c in s])
                e = t0 + a + (b - a) * np.r_[0, np.cumsum(w)] / w.sum()
                for c, x, y in zip(s, e, e[1:]):
                    m[int(x * 100):max(int(y * 100), int(x * 100) + 1), :3] = SOUND.get(c, (.22, 0, .3))
            a, rate = self.sound(k)
            hop = rate // 100
            e = np.sqrt((a[: len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1))
            i = int(t0 * 100)
            m[i:i + len(e), 3] = e / max(e.max(), 1e-6)
        g = np.exp(-np.linspace(-2.2, 2.2, 11) ** 2); g /= g.sum()
        for m in self.track.values():
            for c in range(4):
                m[:, c] = np.convolve(m[:, c], g, "same")

    def real(self, t):
        return float(np.interp(t, self._p, self._r))

    def plan(self, t):
        return float(np.interp(t, self._r, self._p))

    def sound(self, k):
        with wave.open(str(self.folder / f"{k}.wav")) as w:
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768, w.getframerate()

    def mouth(self, who, t):
        """open, round, wide, loudness at a planned time. The mouth leads the sound a little, as it does in life."""
        m, t = self.track[who], self.real(t)
        return m[min(max(int((t + .04) * 100), 0), len(m) - 1)]

    def voice(self, seconds=None):
        """All lines in one track, and its rate. Lines heard through a telephone lose their deep and bright parts."""
        rate = self.sound(next(iter(self.at)))[1]
        out = np.zeros(int((seconds or self.end + .5) * rate), np.float32)
        for k, t in self.at.items():
            a, _ = self.sound(k)
            if self.lines[k].get("phone"):
                f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / rate)
                f *= 1 / (1 + (380 / np.maximum(hz, 1)) ** 6) / (1 + (hz / 3300) ** 8)
                b = np.fft.irfft(f, len(a)); b *= np.abs(a).max() / max(np.abs(b).max(), 1e-6)
                a = np.tanh(1.8 * b).astype(np.float32) * .62
            if self.lines[k].get("muffled"):                              # a closed mouth: only the deep part gets out
                f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / rate)
                b = np.fft.irfft(f / (1 + (hz / 420) ** 5), len(a)); a = (b * np.abs(a).max() / max(np.abs(b).max(), 1e-6) * .8).astype(np.float32)
            i = int(t * rate)
            out[i:i + len(a)] += a[: len(out) - i]
        return out, rate


# ------------------------------------------------------------------ things and sets

def group(name, build):
    """Everything `build` makes goes into one collection that can be hidden as a whole."""
    sc = bpy.context.scene
    before = set(sc.collection.objects)
    out = build()
    col = bpy.data.collections.new(name)
    sc.collection.children.link(col)
    for o in set(sc.collection.objects) - before:
        sc.collection.objects.unlink(o); col.objects.link(o)
        if o.type == "LIGHT":
            o.visible_camera = False
    return col, out


def holder(name, parts):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in parts:
        o.parent = e
    return e


def phone(colour="#23252E", screen="#7FD4FF", size=1.25):
    """A phone standing up, screen towards -Y."""
    e = holder("phone", [box((0, 0, 0), (.088, .016, .172), colour, "shiny", r=.014), box((0, -.0085, 0), (.076, .002, .156), screen, "lit", r=.008),
                         cyl((0, -.010, .022), .020, .002, "#FFFFFF", "lit", rot=(90, 0, 0), bevel=0), box((0, -.010, -.035), (.050, .002, .010), "#FFFFFF", "lit", r=.003),
                         cyl((.022, .009, .062), .010, .006, "#0B0C10", "shiny", rot=(90, 0, 0), bevel=.002)])
    e.scale = (size,) * 3
    return e


def coin():
    return holder("coin", [cyl((0, 0, 0), .046, .013, "#FFB81C", "shiny", rot=(90, 0, 0), bevel=.004), cyl((0, 0, 0), .032, .017, "#FFDE6B", "shiny", rot=(90, 0, 0), bevel=.003)])


def piggy():
    """Pip's savings: a pink pig, standing at the origin, looking to -Y."""
    pink, dark = "#FF9DB5", "#F0708F"
    parts = [ball((0, 0, .115), (.105, .135, .098), pink, "shiny"), ball((0, -.115, .150), (.072, .066, .066), pink, "shiny"), cyl((0, -.178, .142), .032, .03, dark, "shiny", rot=(90, 0, 0), bevel=.008),
             box((0, .01, .212), (.060, .012, .006), "#7A2D43", "matt", r=.002), tube([(0, .13, .13), (.02, .155, .15), (-.01, .165, .165), (.01, .18, .185)], .008, dark, "shiny")]
    for s in (-1, 1):
        parts += [cyl((s * .012, -.195, .142), .006, .004, "#7A2D43", rot=(90, 0, 0), bevel=0), ball((s * .034, -.168, .182), .011, "#1B1B22", "shiny"), ball((s * .030, -.177, .187), .0035, "#FFFFFF", "glow"),
                  plate([(-.022, 0), (0, .050), (.022, 0)], .012, dark, "shiny", (s * .045, -.105, .200), (0, s * 22, 0)), *[cyl((s * .055, y, .022), .024, .05, dark, "shiny") for y in (-.07, .07)]]
    return holder("piggy", parts)


def machine():
    """Otto's voice copier, standing at the origin: a radio with a cat's face that lights up, and bars that move with the voice."""
    teal, cream = "#1E8E8A", "#F4E6C8"
    parts = [box((0, 0, .19), (.46, .24, .36), teal, "shiny", r=.045), box((0, -.118, .19), (.41, .02, .31), cream, "matt", r=.03), box((-.045, -.130, .255), (.27, .012, .135), "#12141F", "shiny", r=.014),
             cyl((.145, -.135, .265), .042, .03, "#F0752E", "shiny", rot=(90, 0, 0)), box((.145, -.153, .288), (.008, .006, .026), "#FFFFFF", r=.002), cyl((.145, -.132, .155), .018, .02, "#D9423A", "shiny", rot=(90, 0, 0)),
             tube([(-.20, .05, .36), (-.27, .08, .62)], .006, "#CFCFCF", "brass"), ball((-.27, .08, .625), .016, "#F0752E", "shiny"), tube([(-.09, 0, .365), (-.09, 0, .41), (.09, 0, .41), (.09, 0, .365)], .010, "#C99A3B", "brass")]
    parts += [cyl((-.16 + i * .035, -.131, .125), .010, .01, "#3A3550", rot=(90, 0, 0), bevel=0) for i in range(8)] + [cyl((-.16 + i * .035, -.131, .085), .010, .01, "#3A3550", rot=(90, 0, 0), bevel=0) for i in range(8)]
    bars = [box((-.155 + i * .0275, -.138, .255), (.016, .004, .10), c, "lit", r=.002) for i, c in enumerate(("#37E0C8", "#37E0C8", "#5BE87C", "#C6EA4B", "#FFC533", "#C6EA4B", "#5BE87C", "#37E0C8", "#37E0C8"))]
    face = []
    for lit, off, z in (("#FFC46B", 0, 0), ("#4A4660", .002, 0)):           # the cat's face on top: on, and off
        one = [cyl((0, -.01 + off, .50), .075, .022, lit, "glow" if not off else "matt", rot=(90, 0, 0)), *[plate([(-.035, 0), (s * .012, .065), (.035, 0)], .02, lit, "glow" if not off else "matt", (s * .046, -.01 + off, .553), (0, s * 14, 0)) for s in (-1, 1)]]
        face.append(one)
    parts += [q for s in (-1, 1) for q in (ball((s * .028, -.024, .510), (.008, .004, .014), "#1B1B22"),)] + [ball((0, -.024, .487), (.008, .004, .006), "#1B1B22")]
    e = holder("machine", parts + bars + face[0] + face[1])
    return e, bars, face


def mic():
    return holder("mic", [ball((0, 0, .03), .040, "#3A3F4C", "brass"), cyl((0, 0, .004), .034, .012, "#F0752E", "shiny"), lathe((0, 0, -.15), [(.014, 0), (.018, .06), (.026, .14), (.030, .155)], "#1F2230", "shiny")])


def home():
    """Pip's sitting room in the evening: teal wall, round window over the ice, warm lamp."""
    wall, trim, wood = "#3F8588", "#F3E7D3", "#9A6238"
    box((0, 1.66, 1.6), (6, .1, 3.4), wall, "plaster", r=0)
    box((0, 1.59, .36), (6, .05, .72), "#2F6B70", "plaster", r=.005); box((0, 1.57, .74), (6, .07, .05), trim, "matt", r=.012); box((0, 1.57, .05), (6, .07, .11), trim, "matt", r=.012)
    for i in range(14):
        box((-3 + i * .46, -.9, -.03), (.45, 5.4, .06), wood, "woody", r=.006)
    cyl((0, -.05, .008), 1.12, .016, "#E58A63", "fabric", bevel=.006); cyl((0, -.05, .012), .92, .016, "#F4D9B4", "fabric", bevel=.006); cyl((0, -.05, .016), .74, .016, "#E58A63", "fabric", bevel=.006)
    # window
    sky = cyl((-.78, 1.60, 1.62), .50, .02, "#FFFFFF", rot=(90, 0, 0), bevel=0); sky.data.materials[0] = gradient("#F7A888", "#35508C")
    plate([(-.42, -.24), (-.28, -.02), (-.16, -.16), (.06, .12), (.28, -.08), (.42, -.24), (.32, -.36), (0, -.48), (-.32, -.36)], .01, "#DCEBFA", "soft", (-.78, 1.585, 1.62))
    ball((-.56, 1.58, 1.84), (.06, .01, .06), "#FFF4D6", "glow")
    tube([(x, 1.57, z) for x, z in circle(.51, 64, -.78, 1.62)], .045, trim, closed=True)
    box((-.78, 1.57, 1.62), (1.0, .03, .03), trim, r=.008); box((-.78, 1.57, 1.62), (.03, .03, 1.0), trim, r=.008)
    # shelf with Pip's treasures
    box((.86, 1.46, 1.52), (1.10, .26, .045), wood, "woodx", r=.01)
    for x, h, w, c in ((.42, .27, .055, "#D9523F"), (.485, .31, .06, "#F1C24B"), (.55, .25, .05, "#F3E7D3"), (.605, .29, .05, "#2E4A7A"), (.66, .24, .045, "#E58A63")):
        box((x, 1.46, 1.545 + h / 2), (w, .18, h), c, "linen", r=.008)
    lathe((.90, 1.44, 1.545), [(.05, 0), (.075, .05), (.078, .11), (.06, .13)], "#F6F1E6", "shiny")
    for i in range(9):
        a = i * 2.4
        tube([(.90, 1.44, 1.66), (.90 + .07 * math.cos(a), 1.44 + .05 * math.sin(a), 1.80 + .02 * (i % 3)), (.90 + .16 * math.cos(a), 1.42 + .07 * math.sin(a), 1.82 - .03 * (i % 3))], .016, "#4FA56B", "leafy", taper=(.5, 1.2, .1))
    ball((1.20, 1.44, 1.63), .075, "#CFE6F5", "shiny"); cyl((1.20, 1.44, 1.56), .06, .03, wood)
    # a fish in a gold frame, the family portrait
    box((.86, 1.60, 2.20), (.62, .04, .44), "#C99A3B", "brass", r=.02); box((.86, 1.578, 2.20), (.52, .01, .34), "#F8EBD2", "linen", r=.004)
    plate([(.16 * math.cos(a) * (1 if math.cos(a) > -.9 else .9), .075 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .01, "#E4673F", "matt", (.83, 1.566, 2.20))
    plate([(-.10, 0), (-.20, .07), (-.18, 0), (-.20, -.07)], .01, "#E4673F", "matt", (.83, 1.564, 2.20)); ball((.93, 1.558, 2.215), (.012, .005, .012), "#1B1B20")
    # lamp
    cyl((-1.42, 1.15, .03), .16, .05, "#2B2F3A"); cyl((-1.42, 1.15, .80), .018, 1.55, "#C99A3B", "brass")
    lathe((-1.42, 1.15, 1.45), [(.24, 0), (.15, .30)], "#FFD9A0", "lamp")
    light((-1.42, 1.0, 1.50), 9, "#FFC27E", .12)
    # Miso's seat
    lathe((.72, .42, 0), [(.25, 0), (.31, .05), (.33, .15), (.30, .25), (.22, .285), (.02, .29)], "#E9B23E", "velvet")
    tube([(.72 + .325 * math.cos(a), .42 + .325 * math.sin(a), .15) for a in np.linspace(0, 6.283, 50, endpoint=False)], .010, "#B9832A", closed=True)
    return {"normal": [light((-1.9, -2.5, 2.5), 92, "#FFE6C8", 1.2, aim=(0, 0, .8)), light((2.3, -2.3, 1.5), 24, "#BFD8FF", 1.6, aim=(0, 0, .8)),
                       light((1.5, 1.1, 2.6), 62, "#FFC27E", .6, aim=(0, 0, .8)), light((-1.5, 1.2, 2.2), 40, "#9DB8FF", .6, aim=(0, 0, .9))],
            "spot": light((1.15, -1.6, 2.7), 0, "#FFE2B8", .35, aim=(.72, .42, .8))}


DEN = 30.0                                                                 # the second set stands this far to the side


def den():
    """Otto's hideout. Close up it looks like an office; that is a painted board held up with tape."""
    X = DEN
    box((X, 2.1, 1.6), (7, .1, 3.6), "#2A2740", "plaster", r=0)
    r = np.random.default_rng(2)
    for _ in range(46):                                                    # a few bare bricks
        i, j = int(r.integers(-9, 9)), int(r.integers(0, 17))
        box((X + i * .36 + (j % 2) * .18, 2.05, .1 + j * .18), (.34, .05, .16), ["#5A3B4E", "#4A3348", "#6B4250"][int(r.integers(3))], "stone", r=.012)
    box((X, 0, -.03), (7, 5, .06), "#3A3550", "concrete", r=0)
    # the painted office
    y = .80
    box((X - .13, y, 1.20), (1.98, .03, 2.36), "#EAD9BB", "matt", r=.004); box((X - .13, y - .018, .22), (1.98, .01, .40), "#A8713F", "matt", r=.002)
    box((X - .10, -.05, .006), (1.9, 1.66, .012), "#C98F63", "fabric", r=.004)            # a cut piece of carpet
    box((X + .36, y - .018, 1.50), (.66, .01, .92), "#FFFFFF", r=.004); s = box((X + .36, y - .024, 1.50), (.58, .01, .84), "#FFFFFF", r=0); s.data.materials[0] = gradient("#CFEBFF", "#4AA3E8")
    for x, h, w in ((.14, .34, .12), (.27, .52, .13), (.41, .40, .13), (.56, .60, .12)):
        box((X + x, y - .030, 1.085 + h / 2), (w, .004, h), "#5C7FA8" if h < .5 else "#48678F", r=0)
    box((X - .46, y - .018, 1.72), (.50, .01, .36), "#7A4B2A", r=.004); box((X - .46, y - .024, 1.72), (.42, .01, .28), "#FFF9EA", r=.002)
    for k in range(4):
        box((X - .46, y - .030, 1.80 - k * .05), (.30 - .05 * (k % 2), .003, .012), "#9C8F7A", r=0)
    cyl((X - .34, y - .030, 1.63), .030, .004, "#D9523F", rot=(90, 0, 0), bevel=0)
    for sx, sz, a in ((-1.12, 2.36, 40), (.86, 2.36, -42), (.86, .9, 20), (-1.12, 1.0, -25)):
        box((X + sx, y - .022, sz), (.24, .006, .07), "#D8D2C0", "matt", r=0, rot=(0, a, 0))
    for s in (-1, 1):
        box((X + s * .72, y + .34, .95), (.05, .05, 2.1), "#8A5A2B", "wood", r=.005, rot=(18, 0, 0))
    # the costume rack
    for s in (0, .86):
        cyl((X + 1.02 + s, 1.25, .85), .018, 1.7, "#C99A3B", "brass")
    cyl((X + 1.45, 1.25, 1.68), .016, .95, "#C99A3B", "brass", rot=(0, 90, 0))
    for i, c in enumerate(("#8A5A2B", "#F4F4F4", "#2E7D5B", "#C2413A")):
        x = X + 1.14 + i * .20
        tube([(x, 1.25, 1.66), (x, 1.25, 1.60)], .006, "#CFCFCF"); lathe((x, 1.25, .95), [(.11, 0), (.10, .30), (.07, .58), (.02, .64)], c, "fabric")
    for x, z, c in ((1.10, .10, "#8A5A2B"), (1.46, .10, "#3C4A6B")):
        box((X + x, 1.0, z + .10), (.34, .34, .38), c, "matt", r=.012)
    lathe((X + 1.10, .98, .39), [(.17, 0), (.17, .015), (.10, .02), (.095, .13), (.02, .14)], "#1F2230", "fabric"); lathe((X + 1.46, .98, .39), [(.11, 0), (.12, .08), (.08, .15), (.02, .17)], "#F1C65B", "shiny")
    # bulbs on a wire
    p = [(X - 1.9 + i * .42, 1.5 - .1 * math.sin(i), 2.62 - .16 * math.sin(math.pi * ((i * .42) % 1.26) / 1.26)) for i in range(10)]
    tube(p, .008, "#15151C")
    for q in p[1:-1]:
        ball((q[0], q[1], q[2] - .06), .042, "#FFC46B", "glow")
    for x in (-1.25, 1.25):
        light((X + x, 1.2, 2.3), 10, "#FFB45E", .2)
    # a stack of phones, all ringing
    box((X - 1.25, .9, .28), (.62, .46, .56), "#5B4636", "wood", r=.01)
    for i in range(5):
        k = phone(["#D9523F", "#F1C24B", "#2E7D5B", "#E58A63", "#3C6FD9"][i], "#B9F0FF", 1.1)
        k.location, k.rotation_euler = (X - 1.44 + i * .095, .84 + .03 * (i % 2), .665), (math.radians(-14), 0, math.radians(-12 + 7 * i))
    light((X - 1.5, -2.5, 2.3), 74, "#FFE2C4", 1.1, aim=(X, 0, .8)); light((X + 2.2, -2.2, 1.3), 22, "#9FC6FF", 1.5, aim=(X, 0, .8))
    light((X + 1.4, .55, 2.5), 52, "#7FE0E8", .5, aim=(X, 0, .9)); light((X - 1.4, .5, 2.4), 46, "#FF9E6B", .5, aim=(X, 0, .9))
    return {}


# ------------------------------------------------------------------ filming

def camera(size, samples, threads=0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_fit, cam.data.sensor_height, cam.data.clip_start, cam.data.dof.use_dof = "VERTICAL", 36, .05, True
    r, c = sc.render, sc.cycles
    r.engine, r.use_persistent_data = "CYCLES", True
    c.device, c.samples, c.use_denoising, c.max_bounces, c.sample_clamp_indirect = "CPU", samples, True, 2, 3
    c.use_adaptive_sampling, c.adaptive_threshold = True, .08
    c.denoising_quality, c.denoising_prefilter = "BALANCED", "FAST"
    c.seed = 1
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Punchy", .65
    r.resolution_x, r.resolution_y = size
    if threads:
        r.threads_mode, r.threads = "FIXED", threads
    r.image_settings.file_format = "PNG"
    return cam


def sky(colour, power):
    b = bpy.context.scene.world.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*lin(colour), 1), power


def film(cam, shots, t, end):
    """shots: start, set, camera from, to, look at from, to, lens, f-stop. Returns the set."""
    i = max(j for j, s in enumerate(shots) if s[0] <= t + 1e-6)
    return aim(cam, shots[i][1:], (t - shots[i][0]) / ((shots[i + 1][0] if i + 1 < len(shots) else end) - shots[i][0]))


def aim(cam, shot, k, side=None):
    """Put the camera where it is after part k (0 to 1) of a shot: set, camera from, to, look at from, to, lens, f-stop. `side` is where the set stands."""
    place, p, q, a, b, lens, stop = shot
    k = min(1.0, k); k = k * .5 + .5 * (k * k * (3 - 2 * k))
    off = Vector((DEN * (place == "den") if side is None else side, 0, 0))
    at, look = Vector(p).lerp(Vector(q), k) + off, Vector(a).lerp(Vector(b), k) + off
    cam.location, cam.rotation_euler = at, (look - at).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = lens, stop, (look - at).length
    return place


def shoot(at, jobs, size):
    """at(t) gives one camera move, or two or three for a split screen (from the top). jobs: [(time, file)]; finished files are kept."""
    from PIL import Image
    r = bpy.context.scene.render
    for t, f in jobs:
        if f.exists():
            continue
        t0, views = time.time(), at(t)
        part = []
        for i, aim in enumerate(views):
            aim()
            r.resolution_x, r.resolution_y = size[0], size[1] // len(views)
            g = f.with_name(f"{f.stem}.part{i}.png")
            r.filepath = str(g.resolve())
            bpy.ops.render.render(write_still=True)
            part.append(g)
        if len(part) > 1:
            im = Image.new("RGB", tuple(size), "white")
            gap, n = max(2, size[1] // 320), len(part)                      # white lines between the views
            for i, g in enumerate(part):
                p = Image.open(g).convert("RGB")
                top, low = gap * (i > 0), gap * (i < n - 1)
                im.paste(p.crop((0, top, size[0], p.height - low)), (0, (0 if i == 0 else round(i * size[1] / n)) + top))
            im.save(part[0])
        part[0].replace(f)
        for g in part[1:]:
            g.unlink()
        print(f"frame {f.stem} in {time.time() - t0:.1f} s", flush=True)


def hold(thing, actor, at, rot=(0, 0, 0)):
    """Put a thing at a point in the actor's own space, turned by degrees, moving with the actor as a whole."""
    thing.rotation_mode = "QUATERNION"
    m = actor.arm.matrix_basis @ Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[0]), 4, "X") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
    thing.location, thing.rotation_quaternion = m.to_translation(), m.to_quaternion()


_ = kit
