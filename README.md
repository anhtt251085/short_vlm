# Short Video Studio

A small web app that turns a topic or product into a 9:16 story video. The Fox, a 3D cartoon presenter, speaks the script with matching lips, poses, and props, with Vietnamese or English voiceover and word-by-word captions. The app also writes caption text to post yourself.

## What it does

1. **Topic:** enter a name, description, language, tone, and optional product photo.
2. **Story brief:** the Brief Agent writes a story with five scenes: problem, idea, action, result, and call to action. Each scene has a presenter pose and a prop. It uses an LLM if `ANTHROPIC_API_KEY` is set, otherwise a rule-based template. Everything can be edited.
3. **Render:** the Fox speaks each scene, assembled from a ready-made picture library (`assets/character/fox_sprites`), so it needs no GPU and no Blender. A 20-second video takes well under a minute. Output is a 1080×1920 MP4. Choosing "Simple drawn character" uses the older flat style.
4. **Check:** technical QA (aspect ratio, duration, audio track, file size).
5. **Post text:** caption and hashtags to paste into TikTok, YouTube Shorts, or Reels. The app does not post for you.

Risky advertising words ("best", "guaranteed", "cures", and Vietnamese equivalents) are flagged for review.

**Not yet built:** generated (text-to-video) clips and a VLM check of clips against the narration. Full 3D clips of the Fox are made separately with `model_lab/blender/`. See `docs/product-feasibility-plan.md`.

## Run locally

Requirements: Python 3.10+, ffmpeg (with ffprobe) on PATH, internet access on first use to download the voice model.

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

Optional environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | Enables the LLM brief | unset (template brief) |
| `BRIEF_MODEL` | Model for the brief | `claude-haiku-5-5` |
| `ANTHROPIC_BASE_URL` | API base URL | `https://api.anthropic.com` |
| `DATA_DIR` | Where projects and videos are stored | `./data` |

## Presenter poses and props

- **Poses:** idle, thinking, pointing, happy, worried, celebrate
- **Props:** none, lightbulb, chart_up, checklist, coins, phone, question, cart, clock, customer, trophy

Add a prop by writing a function in `app/illustrate.py` and registering it in `PROP_FUNCS`.

To draw a fresh presenter image, run:

```bash
python scripts/make_character.py character.png
```

## Tests

```bash
python -m pytest -q tests
```

## Layout

```
app/
  main.py        FastAPI routes
  brief.py       Brief Agent (story template, LLM with fallback, claims check)
  illustrate.py  Presenter poses and props (Pillow)
  fox.py         The Fox video: voice timing, lip-sync, poses, props, captions
  render.py      The simple drawn style (ffmpeg)
  voice.py       The Fox's male voice (VieNeu-TTS, runs on the CPU)
  qa.py          Technical checks via ffprobe
  schemas.py     Pydantic models
static/index.html    Single-page UI
scripts/make_character.py   Draws the default presenter as a PNG
tests/                API and render tests
docs/product-feasibility-plan.md   Feasibility, business plan, architecture, implementation plan (rev. 2)
model_lab/          Separate project: fine-tuning our own video, speech, and voice models
```

## Known limits

- The Fox holds still poses; only the mouth, eyes, props, and captions move, plus a gentle bob. Smooth full-body movement needs the Blender version.
- Lip-sync is built for Vietnamese. English gets approximate mouth shapes.
- The voice is "Phạm Tuyên" from VieNeu-TTS v3 Turbo (Apache-2.0; its author allows commercial use and states that the speakers consented). Set `FOX_VOICE` to use another built-in voice. If the voice fails, the video has captions only.
- With voiceover, the video length follows the narration, so it can be shorter than the target length.
- No generated video clips yet. A text-to-video adapter is planned.
- No frame-level AI check yet; QA is technical only.
- Single user, no login, local file storage.
- Posting is manual. Automatic posting needs platform API approval first.
