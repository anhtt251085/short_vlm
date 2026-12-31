# Short Video Factory

Hand in a story and its context. One of seven 3D cartoon characters tells it in a 9:16 video with matching lips, gestures, outfit, and voice. The video is checked, you approve it, and it goes to YouTube or TikTok.

## How it works

```
story + context  ->  script  ->  video  ->  checks  ->  approval  ->  YouTube / TikTok
(person or AI)      (AI or     (this      (technical,  (you, or AI   (now or at a
                    as written) computer)  rules, AI)   if allowed)   set time)
```

1. **Story:** type the story and its context in the dashboard and press **Make the video**, or send them through the API. Nothing else is needed. The story chooses its character, unless you do (under **More choices**).
2. **Script:** with an AI key, Claude is writer and director: it writes the scenes in the character's own way of speaking, casts the people, and says what each one does and feels. Without a key, your story is spoken word for word, and simple rules choose people and actions from the words. You can stop here to read and edit.
3. **Video:** made on this computer from ready-made pictures. No GPU and no Blender needed.
4. **Checks:** size, length, and sound; the field's rules (for example, no investment tips from the finance raccoon); strong claims; numbers that are not in your story; whether the voice says every word (optional); and an AI look at the frames (with a key).
   If the AI reviewer finds something a new script can solve, the script is rewritten and filmed again, at most twice, before anyone sees it. A script that a person has edited is never rewritten this way.
5. **Approval:** a person decides. Changing the script cancels an earlier approval. With an AI key, rejecting with a note ("make the ending happier") makes a new video from your note.
6. **Posting:** at once or scheduled. A post with an unclear result is never sent again on its own.

## The cast

| Character | Field |
|---|---|
| Cáo, fox | business, sales, startups |
| Xu, raccoon | personal finance |
| Mực, tuxedo cat | technology and AI |
| Bông, rabbit | study skills, languages |
| Nghé, buffalo | Vietnamese history and culture |
| Vằn, tiger | healthy habits, exercise |
| Gấm, clouded leopard | fashion, beauty, lifestyle (trench coat, or áo dài when the story calls for it) |

Looks, outfits, voices, and rules are described in `docs/character-bible.md`.

## People in the story

Minh, his customers, a teacher, grandparents: people in the story act it out, while the character tells it from a small round window. The character fills the picture again for the lesson and the goodbye.

- 8 people: man, woman, uncle, aunt, grandfather, grandmother, boy, girl. 13 outfits (everyday, apron, office, áo bà ba, doctor, school, áo dài, dress, coat and scarf, sports, king, court official, clothes of the past) and 11 colours. Each person keeps the same face through the whole video and can change clothes when the story does.
- 24 actions, with squat, stretch, jog, plank, jumping jacks, and slow breathing shown as themselves (walking in, talking, working at a counter, writing, sleeping, ...) and 8 feelings. Up to three people in a scene.
- When a sentence turns ("busy on the first day, then empty"), the people change with it.

In the script editor you can change who is seen, what they do, and how they feel. Through the API: `brief.cast`, `visual.actors`, and `visual.then` (after the turn).

## Places and things

Each sentence decides what the viewer sees:

- **Opening.** The first line fills the screen word by word while the camera pulls back. The AI writer has to start in the most surprising moment of the story and hold the answer back until after the middle.
- **Sound.** Each character has music of their own, written note by note in `app/sound.py`, so nobody else holds rights in it. It is quiet and minor while there is trouble and brighter when things turn out well, and it steps back under the voice. Cuts, things, and feelings have small sounds; the beach has waves and the park has birds. Loudness is about -14 LUFS, which is what phones expect.
- **Place.** 21 sets, by day and in the evening: café, shop, office, living room, bedroom, dressing room, kitchen, classroom, library, tech desk, bank, market, old street, village, citadel, royal hall, museum, gym, park, beach, and order warehouse. "Đi làm" moves to the office, "đi chơi" to the old street, and "buổi tối" turns the lights on. If a sentence names no place, the video stays where it was.
- **Things.** 63 objects, from a bowl of phở to a bronze drum. Each one appears as its word is spoken, with its name under it. Now and then one fills the whole picture.
- **Camera.** It moves slowly, comes closer, and looks at another part of the place from shot to shot. The place moves less than the character, which gives depth.

In the script editor every scene has **Place**, **Time of day**, and **Object**. Leave them on "Follows the words" and "As it is mentioned", or choose. Through the API these are `visual.place`, `visual.time`, and `visual.prop`; `GET /api/world` lists the choices.

Stories that name real places and things look best: "Tú mở ví tiền ở quán cà phê" gives the picture much more than "Tú suy nghĩ về tài chính".

To add a place or a thing, build it in `model_lab/blender/sets.py` or `objects.py`, render it, and add its words to `app/world.py`.

## Run it

You need Python 3.10+ and ffmpeg (with ffprobe). The first video downloads the voice model.

```bash
pip install -r requirements.txt
```

```bash
uvicorn app.main:app
```

Open http://localhost:8000. The older one-off studio for product videos is at `/studio`.

For the AI writer and reviewer:

```bash
export ANTHROPIC_API_KEY=...
```

For the check that listens to the voice and names words it did not recognise (downloads a speech model once):

```bash
pip install faster-whisper
```

## Settings

| Variable | Purpose | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | turns on the AI writer, director, and reviewer. `TLA_LLM_API_KEY` is used when this one is not set | off |
| `BRIEF_MODEL`, `REVIEW_MODEL` | Claude models for writing and reviewing | `claude-haiku-5-5` |
| `OWNER_PIN` | asked for when approving, posting, deleting, and connecting accounts. **Set it when AI agents or other people can reach the app** (letters and digits) | off |
| `ALLOW_AI_APPROVAL` | `1` lets the AI reviewer approve episodes sent with `"reviewer": "ai"`. Sponsored videos always need a person | off |
| `PUBLIC_URL` | the address the platforms send you back to after signing in | `http://localhost:8000` |
| `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` | your Google app | off |
| `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET` | your TikTok app | off |
| `TIKTOK_MODE` | `inbox`: the video lands in your TikTok app and you finish it there. `direct`: posted at once | `inbox` |
| `FOX_VOICE` | another built-in voice for the Fox | Phạm Tuyên |
| `DATA_DIR` | where episodes, videos, and account tokens are kept | `./data` |

The app has no user accounts. Keep it on your own computer or behind a login.

## Connect YouTube

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project and enable **YouTube Data API v3**.
2. Set up the OAuth consent screen. While its status is "Testing", Google ends the sign-in [after 7 days](https://developers.google.com/identity/protocols/oauth2); publish it to avoid signing in every week.
3. Create an OAuth client of type "Web application" with the redirect address `http://localhost:8000/api/connect/youtube/callback`.
4. Set the two `YOUTUBE_` variables, restart, and press **Connect YouTube**.

Google allows [100 uploads a day](https://developers.google.com/youtube/v3/docs/videos/insert) per project, and since November 2026 uploads from unverified projects are [no longer locked to private](https://developers.google.com/youtube/v3/revision_history). Videos are declared "not made for kids", because the talks are for adults; YouTube may judge cartoon animals differently.

## Connect TikTok

1. At [TikTok for Developers](https://developers.tiktok.com/), create an app, choose the Desktop platform, and add Login Kit and the Content Posting API.
2. Register the redirect address `http://localhost:8000/api/connect/tiktok/callback` and ask for the scopes `user.info.basic` and `video.upload` (`video.publish` for direct mode).
3. Set the two `TIKTOK_` variables, restart, and press **Connect TikTok**.

**Inbox mode is the practical one for your own channel.** The video arrives in your TikTok app, where you paste the caption and post. At most [5 unfinished videos in 24 hours](https://developers.tiktok.com/doc/content-posting-api-reference-upload-video). Direct mode posts [only privately until TikTok has audited the app](https://developers.tiktok.com/doc/content-sharing-guidelines), and TikTok does not accept tools that only serve your own accounts.

An account can belong to one character or to all of them, so each character can have its own channel.

## For AI agents

Interactive documentation is at `/docs`. The main calls:

```bash
curl -X POST localhost:8000/api/episodes -H 'Content-Type: application/json' -d '{"story": "...", "context": "...", "sources": ["..."], "character": "auto", "created_by": "my-agent"}'
```

| Call | Does |
|---|---|
| `GET /api/characters` | who there is, with their fields and rules |
| `POST /api/episodes`, `POST /api/episodes/batch` | hand in one story, or up to 50 |
| `GET /api/episodes/{id}` | state, script, checks, post text |
| `PUT /api/episodes/{id}/script`, `POST .../rewrite` | change the script |
| `POST /api/episodes/{id}/film` | film it (again) |
| `POST /api/episodes/{id}/approve`, `.../reject`, `.../post` | decide and post (approve and post need the PIN, if set) |
| `POST /api/ideas` | new story ideas for a character (AI key needed) |

## Tests

```bash
python -m pytest -q tests
```

The 3D model has its own tests in `model_lab/tests`.

## Layout

```
app/
  cast.py          who the characters are: field, voice, way of speaking, rules
  writer.py        story -> script (Claude, or word for word)
  factory.py       the production line and the posting clock
  director.py      who is in the story, and what they do in each scene
  actors.py        draws the people and moves them
  presenter.py     the video: lip-sync, gestures, captions
  hook.py          the first seconds, the progress line, and which sound belongs to which moment
  sound.py         music and effects, composed in code, mixed under the voice
  world.py         places and things, and the words that call for them
  scenery.py       draws the places, the moving camera, evening light, and close-ups
  review.py        all checks, and the text under the video
  publish.py       YouTube and TikTok
  factory_api.py   web API            store.py   episodes on disk
  llm.py           calls to Claude    voice.py   speech, on this computer
  main.py, brief.py, render.py, illustrate.py, qa.py   the older studio and shared parts
static/index.html  the dashboard      static/studio.html   the older studio
assets/character/  picture libraries, one folder per character
assets/places/     the sets, day and evening
assets/people/     heads, faces, clothes, hands, and furniture of the people in the stories
model_lab/         3D models (Blender) and model training, a separate project
```

## Known limits

- Posting has been tested only against stand-ins for YouTube and TikTok, not with real accounts.
- The AI can still add small details of its own. Each AI script is compared with your story before filming and rewritten at most twice; what is left is shown under **Nothing invented**. Read that line before you approve.
- Lip-sync is built for Vietnamese. English gets approximate mouth shapes and voices.
- Without an AI key, people, actions, places, things, and gestures are picked from the words alone, so look them over. A thing that is not in the library is not shown.
- People can do the 24 actions and nothing else: no cooking step by step, no dancing, no hugging. Things in their hands come from the same library of 63.
- With a voice, the length follows the text, not the requested number of seconds.
- The voices come from VieNeu-TTS v3 Turbo (Apache-2.0). Its author allows commercial use and states that the speakers agreed.
- One computer makes one video at a time.
