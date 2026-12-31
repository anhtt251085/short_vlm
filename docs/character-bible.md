# Character Bible (v0.5): the cast

Purpose: a fixed cast of presenters, each owning one field. Every picture, video, and script must follow this document.

Status: seven characters are modelled in 3D and talk in the app. This version replaces the earlier plan of five animals in the same suit. The Owl, Bear, and Otter from that plan are parked; their concept sheets stay in `assets/character/concepts/`.

| Where | What it holds |
|---|---|
| `app/cast.py` | name, field, way of speaking, voice, rules, hashtags |
| `model_lab/blender/looks.py` | colours, fur pattern, ears, eyes, makeup |
| `model_lab/blender/outfits.py` | clothes |
| `assets/character/<id>_sprites/` | the finished picture library |

---

## 1. The cast at a glance

| Character | Field | Personality | Clothes and signature details | Voice |
|---|---|---|---|---|
| **Cáo**, fox | Business, sales, startups | Calm, sharp, warm | navy blazer, grey turtleneck, square glasses, amber pin | Phạm Tuyên |
| **Xu**, raccoon | Personal finance | Thrifty, funny about their own mistakes | green quarter-zip, gold zip, old-coin pin, amber beanie | Minh Đức |
| **Mực**, tuxedo cat | Technology and AI | Quick, dry-humoured, tests before talking | violet and black hoodie, headphones, cyan graphic liner and nails | Trúc Ly |
| **Bông**, lop rabbit | Study skills, languages | Gentle, encouraging | coral cable cardigan, Peter Pan collar, navy bow, round gold glasses, soft blush | Đoan Trang |
| **Nghé**, buffalo calf | Vietnamese history and culture | Slow, deep, a storyteller from the delta | indigo áo bà ba, red checked khăn rằn | Đức Trí (southern) |
| **Vằn**, tiger | Healthy habits, exercise | Upbeat coach, celebrates small wins | teal retro track jacket, headband, whistle | Thanh Bình |
| **Gấm**, clouded leopard | Fashion, beauty, lifestyle | Stylish older sister, kindly honest | camel trench, silk scarf, gold hoops and bangles, winged liner, berry lips and nails; second outfit: crimson brocade áo dài | Ngọc Huyền |

Xu means coin. Mực is ink, and a common name for a black cat or dog. Bông is cotton. Nghé is a buffalo calf. Vằn is stripes. Gấm is brocade, and the clouded leopard is *báo gấm* in Vietnamese.

## 2. What everybody shares

- One skeleton, one set of mouth shapes, emotions, and gestures, so a new character needs a look and not a new system.
- **Eyes:** relaxed upper lids that rest on the iris, a flatter lid line, a smaller pupil, a slight almond shape, and a detailed iris with two small lights. Wide-open round eyes look naive; lids that are too low look sly or sleepy.
- Fine, visible fur and hair strands.
- Emotions flow: the face changes first, then the arms. Nothing jumps.
- The clothes tell the field before a word is spoken. No two characters share an outfit, a main colour, or an ear shape.

## 3. Characters

### 3.1 Cáo, the Fox: business, sales, startups

- **Look:** red fox, taller and slimmer (about 1 head to 3 body height); orange fur (about #EA7930) with cream muzzle, ear insides, and tail tip (about #EAD2CC); big bushy tail
- **Distinct details:** grey waistcoat (about #7C6660), red pocket square, dark brown rounded-rectangle glasses
- **Topics:** content marketing, selling online, pricing, building a brand, social media
- **References** (in `assets/character/concepts/`):
  - `fox.webp`: the six story poses
  - `fox_turnaround.webp`: front, three-quarter, side, and back views
  - `fox_mouths.webp`: eight mouth shapes for talking. Six are usable; the F/V and L/T frames came out as smiles
  - `fox_mouths_fix_a.webp`, `fox_mouths_fix_b.webp`: retries. The F/V shape (left frame, top teeth resting on the lower lip) is usable; use fix_a. The L shape did not work in either retry (the tongue stays low). L is an optional extended shape in common lip-sync tools, so we use the slightly-open shape for L, T, D, and N. Both retries have the eyes looking sideways, which reads as a side-eye; the 3D model's talking set must keep the eyes on the camera
  - `fox_expressions.webp`: calm smile, excited, surprised, thinking, concerned, proud
  - `fox_turnaround_final.webp` and `fox_talking_final.webp`: **the official references.** Turnaround with the rounder official face, and an 8-shape talking set with the eyes on the camera in every frame. These supersede the earlier turnaround and mouth sheets
- **3D model:** `model_lab/blender/` builds and renders the Fox in Blender with the six story poses. The current look is in `assets/character/fox_3d/`; the first version in a suit is kept in `fox_3d/v1_suit/`. Still missing: the full talking set and smooth blinks
- **Version 2 look (smart, not just cute), used by the 3D model and all videos.** Where it differs from the sheets, this wins:
  - relaxed upper eyelids that cover the top of the iris, focused gaze, slim brows; one brow lifts when making a point
  - slimmer face with a longer muzzle, visible neck, broader shoulders, slimmer glasses
  - tech founder outfit: open navy blazer, grey knit turtleneck, charcoal trousers, white sneakers, smartwatch on the left wrist, amber lapel pin (the brand mark). No tie, waistcoat, pocket square, or belt
  - dark brown paws, like a real fox, with separate fingers
  - visible fur and hair strands (the owner's choice), fine and well groomed; short velvet on the muzzle so the mouth moves cleanly
  - emotions flow: the face changes first, then the arms. Every change passes through a neutral face, and nothing jumps
  - calm closed smile; body language is steepled hands, raised index finger, open palm, thumbs-up
  - limit: brows and lids must never go low enough to look sly
- **Face to standardise:** the turnaround face is slightly narrower and older-looking than the rounder face in the mouth and expression sheets. Use the rounder face as the canonical one, and ask the 3D artist to match it
- **Rules:** foxes are often seen as sly, so this fox is always open and honest. No smirks or side-eyes, and never "trick the customer" stories. Keep it clearly different from well-known film foxes: no green shirts or loose ties

### 3.2 Xu, the raccoon: personal finance

- **Rules:** the face mask can suggest a bandit, so no jokes about stealing, hiding money, or free money. Never recommends a specific investment.

### 3.3 Mực, the cat: technology and AI

- **Rules:** tests before talking, explains without jargon, never shows how to get round security.

### 3.4 Bông, the rabbit: study skills and languages

- **Rules:** one idea per video, praises effort, never promises scores.

### 3.5 Nghé, the buffalo: Vietnamese history and culture

- **Rules:** needs a source for dates, names, and numbers. Says when something is a legend. The rural clothes are worn with pride and never played for laughs.

### 3.6 Vằn, the tiger: healthy habits

- **Rules:** beginner moves only. No diagnosis, medicine, supplements, weight-loss promises, or comments on bodies.

### 3.7 Gấm, the clouded leopard: fashion and lifestyle

- **Outfits:** the trench is the everyday look. The áo dài appears by itself when the story is about Tết, weddings, silk, brocade, or tradition.
- **Makeup:** plum shadow, a thin wing, berry lips and matching nails, warm blush. Polished, never heavy: the eyes must stay easy to read on a phone.
- **Rules:** never shames bodies, skin colour, or age. Says when something is sponsored.

### 3.8 Where the clothes and makeup come from

- Trench coats and silk scarves: [Who What Wear, spring/summer 2026](https://www.whowhatwear.com/fashion/spring/fashion-week-trends-spring-summer-2026), [W Magazine, fall 2026](https://wmagazine.com/fashion/fall-2026-fashion-trends)
- Brocade, the reworked áo dài, and the return of the áo bà ba: [Tiền Phong](https://tienphong.vn/ao-dai-kim-sa-ao-ba-ba-thang-the-trong-tu-do-my-nhan-viet-dip-tet-binh-ngo-post1821992.html), [Asia News Network](https://asianews.network/vietnamese-fashion-steps-into-the-global-spotlight/)
- Áo bà ba with khăn rằn: [VOH](https://voh.com.vn/dep/ao-ba-ba-thoi-trang-duyen-dang-cua-con-gai-mien-tay-song-nuoc-341407.html)
- Blush and coloured or graphic liner: [Marie Claire](https://www.marieclaire.com/beauty/makeup/best-makeup-trends-2026/), [Who What Wear](https://www.whowhatwear.com/beauty/makeup/makeup-trends-2026)
- The quarter-zip: [KUNC](https://www.kunc.org/2025-12-05/gen-z-turns-the-quarter-zip-into-tiktoks-coolest-menswear-staple). Streamer hoodies: [Geek Vibes Nation](https://geekvibesnation.com/what-streamers-are-wearing-comfort-style-for-long-gaming-sessions/). Peter Pan collar: [AOL](https://www.aol.com/articles/peter-pan-collar-blouses-poised-231557759.html)
- Clouded leopard: [Smithsonian National Zoo](https://nationalzoo.si.edu/animals/clouded-leopard)

The tiger's track jacket and the closure of the áo dài come from general knowledge, without a source.

## 4. Poses and expressions (same for every character)

Each pose needs at least 20 consistent images or clips per character for training.

| Pose | Used for | Key visual |
|---|---|---|
| idle | neutral explanation | standing, hands at sides, gentle smile |
| thinking | posing a question | one hand at the chin, looking up |
| pointing | introducing a point | one arm extended with open palm, open smile |
| happy | good result | both fists at chest height, eyes closed, big smile |
| worried | problem statement | both hands on cheeks, raised brows, open mouth |
| celebrate | call to action, ending | jumping, both fists raised, big open smile |

### Places and things

The set follows the words of the story: a café when the story is in a café, an old street in the evening when it says so. When the words name no place, the character is at home:

| Character | Home set |
|---|---|
| Cáo | office |
| Xu | home |
| Mực | studio |
| Bông | classroom |
| Nghé | village |
| Vằn | gym |
| Gấm | wardrobe |

- There are 21 places, each by day and by night, and 63 things. A thing appears when its word is spoken; the important ones fill the screen for a moment.
- The character stays the sharpest and brightest part of the picture. Sets are softer, and nothing important sits behind the head.
- Sets look Vietnamese where it matters: lanterns, market stalls, bamboo, a citadel gate, shop signs in Vietnamese.

### People in a story

- People in a story act it out. They are human, in the same soft toy style, so the seven animals stay the only presenters.
- The presenter tells the story from a small round window, and fills the picture for the lesson and the goodbye. The people never give the advice.
- Each person keeps one face through the whole video. Clothes change only when the story says so. Two people in a scene never share a look.
- Feelings show in the whole body: brows, eyes, mouth, shoulders, and hands. They change when the sentence changes.
- Everyday Vietnamese people: apron, office shirt, farmer's brown shirt and conical hat, doctor's coat, school uniform with a red scarf. Nobody is made fun of for age, body, or work.

## 5. Consistency checklist (per character)

A design passes only if all are true:

- [ ] Same glasses, hair, and outfit in all six poses
- [ ] Signature details present in every image (section 1)
- [ ] Recognisable at phone size (1080 x 1920, character about 40% of the frame height)
- [ ] Each pose understandable without text
- [ ] No expression that undermines trust (sly, smug, scary)
- [ ] Clearly distinct from existing well-known characters

## 6. Adding a character

1. Add a look in `looks.py`, and a garment in `outfits.py` if none fits.
2. Build it: `python render_fox.py build --character <id> --out <folder>`.
3. Render its library: `python sprites.py face ...` and `python sprites.py arms ...` (about 35 minutes together on 4 processor cores).
4. Add an entry in `app/cast.py` with its field, way of speaking, voice, and rules.

## 7. Open decisions

1. Test the cast with Vietnamese viewers before spending on advertising.
2. An IP check of the final designs, and OpenAI's terms for the early concept images. Those images stay research-only until then.
