"""The 3D stories: the written lines and the timetable must agree. Blender is not needed for this."""

import ast
import json
import re
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "model_lab/blender"
STORIES = sorted(f for f in (FOLDER / "stories").glob("*.json") if (FOLDER / f"story_{f.stem}.py").exists())


def timetable(name):
    """PAUSES (pause before each line) or LINES (start and length) in story_<name>.py, read without running it."""
    found = {getattr(n.targets[0], "id", ""): n.value for n in ast.parse((FOLDER / f"story_{name}.py").read_text()).body if isinstance(n, ast.Assign)}
    return {k: ast.literal_eval(found[k]) for k in ("PAUSES", "LINES") if k in found and isinstance(found[k], ast.Dict)}


@pytest.mark.parametrize("file", STORIES, ids=lambda f: f.stem)
def test_every_line_has_a_speaker_and_a_time(file):
    turns, plan = json.loads(file.read_text())["turns"], timetable(file.stem)
    lines = [l for t in turns for l in t["lines"]]
    if "PAUSES" in plan:                                                   # lines recorded together may be spread over a dialogue
        assert sorted(l[0] for l in lines) == sorted(plan["PAUSES"]), "every line has a place"
        assert all(.05 <= p <= 3 for p in plan["PAUSES"].values())
    else:
        assert [l[0] for l in lines] == list(plan["LINES"]), "same lines in the same order"
        ends = [0] + [a + n for a, n in plan["LINES"].values()]
        assert all(start >= end for (start, _), end in zip(plan["LINES"].values(), ends)), "no line starts before the last one ends"
    cast = json.loads((FOLDER / "stories/cast.json").read_text())
    assert all(t["who"] in ("pip", "otto", "miso") and t.get("voice", t["who"]) in cast and t["how"].strip() for t in turns)
    assert all((FOLDER.parents[1] / f"assets/actors/voices/{t.get('voice', t['who'])}.wav").exists() for t in turns)
    assert all(l[1].strip() and len(l[1]) <= 30 for l in lines), "short enough for one caption line"


@pytest.mark.parametrize("file", [f for f in STORIES if f.stem.startswith("ep") or f.stem in ("intro", "outro")], ids=lambda f: f.stem)
def test_an_episode_uses_only_sounds_and_lines_that_exist(file):
    """A wrong name would only show after hours of drawing."""
    source, sound = (FOLDER / f"story_{file.stem}.py").read_text(), (FOLDER.parents[1] / "app/sound.py").read_text()
    script = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "script")
    known = {c.value for n in ast.walk(ast.parse(sound)) if isinstance(n, ast.Compare) for c in ast.walk(n) if isinstance(c, ast.Constant)}
    cues = next(k.value for n in ast.walk(script) if isinstance(n, ast.Call) for k in n.keywords if k.arg == "cues")
    assert {c.elts[1].value for c in cues.elts} <= known
    lines = {l[0] for t in json.loads(file.read_text())["turns"] for l in t["lines"]}
    assert set(re.findall(r'\b[SE]\("(\w+)"', source)) <= lines
    tips = next(k.value for n in ast.walk(script) if isinstance(n, ast.Call) for k in n.keywords if k.arg == "tips")
    assert all(len(t.elts[2].value) <= 48 for t in tips.elts), "a tip fits on two lines"


@pytest.mark.parametrize("file", [f for f in STORIES if f.stem != "boss"], ids=lambda f: f.stem)          # "boss" is the first sample, made before the names
def test_viewers_only_meet_the_brand_names(file):
    """Pip, Otto, and Miso are names inside the program. What is said, shown, or written in a title says Wub, Oz, and Wink."""
    story, old = json.loads(file.read_text()), re.compile(r"\b(pip|otto|miso)\b", re.I)
    assert not [x for x in [story["title"], *[l[1] for t in story["turns"] for l in t["lines"]]] if old.search(x)]
    tips = next(n.value for n in ast.walk(ast.parse((FOLDER / f"story_{file.stem}.py").read_text()))
                if (isinstance(n, ast.keyword) and n.arg == "tips") or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TIPS"))
    assert not [c.value for c in ast.walk(tips) if isinstance(c, ast.Constant) and isinstance(c.value, str) and old.search(c.value) and " " in c.value]
