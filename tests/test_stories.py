"""The 3D stories: the written lines and the timetable must agree. Blender is not needed for this."""

import ast
import json
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "model_lab/blender"
STORIES = sorted((FOLDER / "stories").glob("*.json"))


def timetable(name):
    """LINES in story_<name>.py, read without running it."""
    for node in ast.parse((FOLDER / f"story_{name}.py").read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LINES":
            return ast.literal_eval(node.value)


@pytest.mark.parametrize("file", STORIES, ids=lambda f: f.stem)
def test_every_line_has_a_speaker_and_a_time(file):
    lines, at = json.loads(file.read_text())["lines"], timetable(file.stem)
    assert [l[0] for l in lines] == list(at), "same lines in the same order"
    assert list(at.values()) == sorted(at.values())
    assert {l[1] for l in lines} <= {"pip", "otto", "miso"}
    assert all(l[2].strip() and len(l[2]) <= 30 for l in lines), "short enough for one caption line"
