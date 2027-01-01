"""The 3D stories: the written lines and the timetable must agree. Blender is not needed for this."""

import ast
import json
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
