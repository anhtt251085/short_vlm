"""The 3D stories: the written lines and the timetable must agree. Blender is not needed for this."""

import ast
import json
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "model_lab/blender"
STORIES = sorted(f for f in (FOLDER / "stories").glob("*.json") if (FOLDER / f"story_{f.stem}.py").exists())


def timetable(name):
    """LINES in story_<name>.py, read without running it."""
    for node in ast.parse((FOLDER / f"story_{name}.py").read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LINES":
            return ast.literal_eval(node.value)


@pytest.mark.parametrize("file", STORIES, ids=lambda f: f.stem)
def test_every_line_has_a_speaker_and_a_time(file):
    turns, plan = json.loads(file.read_text())["turns"], timetable(file.stem)
    lines = [l for t in turns for l in t["lines"]]
    assert [l[0] for l in lines] == list(plan), "same lines in the same order"
    ends = [0] + [a + n for a, n in plan.values()]
    assert all(start >= end for (start, _), end in zip(plan.values(), ends)), "no line starts before the last one ends"
    cast = json.loads((FOLDER / "stories/cast.json").read_text())
    assert all(t["who"] in cast and t["how"].strip() for t in turns)
    assert all(l[1].strip() and len(l[1]) <= 30 for l in lines), "short enough for one caption line"
