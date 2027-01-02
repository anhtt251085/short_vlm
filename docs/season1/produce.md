# From directions to a finished video

How one machine makes one episode, start to end. The lines (`stories/epNN.json`) and the directions (`story_epNN.py`) already exist; [direct.md](direct.md) says how directions are made. Times are for 4 processor cores without a graphics card.

Everything below runs in `model_lab/blender`. `W` is a work folder outside the repository, for example `~/work`. `draw` and `speak` are the two Pythons that the setup makes.

| Step | Command | Time |
|---|---|---|
| 1. Set up | `bash setup.sh ~/episodes`, then `draw=~/episodes/draw/bin/python`, `speak=~/episodes/speak/bin/python` | a few minutes |
| 2. Record the voices | `$speak voices.py story stories/epNN.json --out $W/voices` | 1 minute per line |
| 3. One picture per shot | `$draw show.py epNN still --voices $W/voices --out $W/still --size 288 512 --samples 6`, then `$draw check.py sheet $W/still $W/still.png --cols 5 --width 288` | 1 minute |
| 4. A rough film | `$draw show.py epNN clip --voices $W/voices --out $W/rough --fps 12 --size 216 384 --samples 3`, then `check.py sheet` and `check.py jumps`. Cut it once (step 6) and run `check.py sound`: a word lost under a sound effect is cheap to find here | 10 minutes |
| 5. The real pictures | `$draw show.py epNN clip --voices $W/voices --out $W/full --fps 12 --size 720 1280 --samples 8` | 1.5 to 2 hours |
| 6. Cut | `$draw cut.py story_epNN --voices $W/voices --frames $W/full/frames --fps 12 --out $W/epNN.mp4` | 2 minutes |
| 7. Check the video | `$speak check.py sound $W/epNN.mp4`, `$draw check.py jumps`, `$draw check.py sheet`, and single frames of the video | 2 minutes |
| 8. Opening and ending | `$draw brand.py join $W/epNN.mp4 $W/epNN-final.mp4` adds the opening, the small name in the corner, and "Subscribe for more!" from `season1/brand/`. This is the file to post; save it as `season1/epNN/epNN.mp4` | 1 minute |

Step 5 can be stopped and started again; finished pictures are kept. So delete the pictures of a shot after changing that shot, and never mix pictures from before and after a change. Do nothing else that needs the processor while it runs, and do not start step 2 and step 5 together.

## What to look at

**Voices (after step 2).** The output shows for each take how many words are right. Every chosen take must have all words right and fit the character. If not, run again with `--takes 6`; finished takes are kept. `lines.json` holds the length of each line: a line far longer than its neighbors usually has a strange pause in it.

**Pictures with the real timing (steps 3 and 4).** The real voices have other lengths than the placeholders, so look again:
- faces cut off, hidden by a prop, or behind another character; the top of Oz's head cut off
- a prop that floats, sinks into the floor, goes through a body, or stays after its moment
- something that jumps from one picture to the next (`check.py jumps`), and something that stands still
- the mouth moves while the character speaks, and only then
- the same framing twice in a row; empty space where the joke should be
- the captions stand around y 1510 of 1920 and the tips at about y 270 to 390: a speaking mouth stays above y 1440 (three quarters of the height), and no face or important thing under a tip

Look at fast actions picture by picture, not only on the sheet. Repair in `story_epNN.py`, then look again.

**The video (step 7).** Loudness about -14 LUFS with the peak under -0.5 dB, every line heard as written (if one is not, compare with the plain voice file: a sound effect may cover a word; a third value in a cue makes it quieter), captions and tips readable, the ending held for about 2 seconds with its joke still visible.

## Rules

- Show the clue and the safe step, never enough to copy the trick. No real brands, names, or numbers.
- No accent jokes, and nobody is made fun of for being fooled.
- The voices are made with AI, and the platform must be told so when the video is posted. Nothing is posted without the owner's yes.

## What to keep

`season1/epNN/` in the repository: `epNN.mp4` (the file to post, with opening and ending), `pictures.mp4` (the drawn pictures without sound and captions, so that sound, captions, opening, and ending can change without drawing again: unpack it with `ffmpeg -i pictures.mp4 -start_number 0 frames/%04d.png`, then steps 6 to 8), and `voices/` (the chosen lines and `lines.json`, without `takes/`).

```bash
ffmpeg -v error -framerate 12 -i $W/full/frames/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p pictures.mp4
```

Make these copies in the work folder, play them to the end, and only then put them in the repository. A file that is moved while it is still being written has no ending and does not open, and nothing says so until somebody tries.

```bash
for f in *.mp4; do ffmpeg -v error -i $f -f null - && echo "$f plays to the end"; done
```
