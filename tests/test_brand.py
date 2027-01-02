"""The opening, the ending, and the small name in the corner must land on every video in the right place."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "model_lab/blender")]
import brand  # noqa: E402

Image = pytest.importorskip("PIL.Image")


def test_oz_comes_in_from_outside_and_leaves_again():
    at = [brand.way(i) for i in range(brand.SWEEP)]
    assert at == sorted(at, reverse=True) and abs(at[brand.COVER]) < 1e-9, "from right to left, in the middle when the scene changes"
    assert min(at[0], -at[-1]) > brand.VIEW / 2 + .31 * brand.BIG, "outside of the picture at both ends"


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_video_gets_an_opening_and_an_ending(tmp_path):
    def clip(name, colour, seconds):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={colour}:s=1080x1920:r=24:d={seconds}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(seconds),
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(tmp_path / name)], check=True)
    for name, colour, seconds in (("intro.mp4", "red", 1), ("story.mp4", "lime", 1.5), ("outro.mp4", "blue", 1)):
        clip(name, colour, seconds)
    (tmp_path / "sweep").mkdir()
    for i in range(brand.SWEEP):
        Image.new("RGBA", (72, 128)).save(tmp_path / f"sweep/{i:04d}.png")                                     # Oz is invisible here, so the scene change shows
    Image.new("RGBA", (300, 84), "white").save(tmp_path / "mark.png")
    brand.join(tmp_path / "story.mp4", tmp_path / "out.mp4", tmp_path)
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,nb_frames,duration", "-of", "json", str(tmp_path / "out.mp4")]))["streams"]
    assert int(next(s for s in info if s["codec_type"] == "video")["nb_frames"]) == 84
    assert abs(float(next(s for s in info if s["codec_type"] == "audio")["duration"]) - 3.5) < .06
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(tmp_path / "out.mp4"), "-vf", "scale=108:192:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    film = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108, 3).astype(int)
    seen = lambda n, x: "red lime blue".split()[int(film[n, 150, x].argmax())]  # noqa: E731
    assert [seen(n, 54) for n in (5, 40, 75)] == ["red", "lime", "blue"]
    assert (seen(22, 4), seen(26, 4), seen(26, 104)) == ("red", "red", "lime"), "the old scene is in front of him, the new one behind him"
    assert (seen(62, 104), seen(62, 4)) == ("lime", "blue"), "he comes back from the left"
    left, top, wide, _ = brand.MARK
    y, x = (top + 20) // 10, (left + wide // 2) // 10
    assert film[40, y, x].min() > 120 > film[75, y, x].min(), "the small name is on the story and not on the ending"
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(tmp_path / "out.mp4"), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"])
    loud = lambda a, b: np.abs(np.frombuffer(raw, "<i2")[int(a * 8000):int(b * 8000)].astype(float)).mean()  # noqa: E731
    assert min(loud(.9, 1.1), loud(2.4, 2.6)) > 50 * max(loud(.2, .5), loud(1.6, 2.0), 1), "he is heard when he runs past"
