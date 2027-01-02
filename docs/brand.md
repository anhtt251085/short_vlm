# Brand: WUBWINK

Decided by the owner in January 2027. This is the final identity; everything a viewer sees or hears uses it.

**WUBWINK**
*Little characters. Endless stories.*

| Character | Line | Who | In the stories |
|---|---|---|---|
| **WUB** | The curious one | penguin with the small yellow bag | wants to know, hopes, sometimes trusts too fast, and makes the last decision |
| **OZ** | The unpredictable one | purple octopus in costumes | a new disguise and a new trick every time |
| **WINK** | The observant one | calico cat with a pocket watch | sees what everybody missed, stops time, says little |

## How to write it
- The channel is WUBWINK, one word, in capitals. In a handle: `wubwink`.
- The characters are Wub, Oz, and Wink in sentences and captions, and WUB, OZ, WINK in titles and pictures.
- "Wub" rhymes with "tub". The voices learn it in `NAMES` in `model_lab/blender/voices.py`.
- The tagline stays in English, with both full stops.

## The look
- **Colours:** sun yellow background with turning rays, navy edges `#16204A`, white WUB, pink WINK `#FF2460`, Oz's purple `#7A3FC4`.
- **Letters:** Titan One, a free font (SIL Open Font License, `assets/fonts/TitanOne-OFL.txt`). The U has two eyes, and one of them can wink.
- **Channel pictures** (`season1/brand/`, drawn by `model_lab/blender/brand_art.py`):
  - `wubwink-profile-800.png`: Wub winks, so the picture says "Wub-wink". One of Oz's arms is the round frame. It stays clear at 48 pixels.
  - `wubwink-banner-2560x1440.jpg`: a phone shows the name and three faces, a computer also shows what Oz's arms are up to, and a television shows the whole joke. The name and the tagline stay inside the 1235 x 338 area (at 2048 x 1152) that YouTube shows everywhere.
  - `wubwink-watermark-300.png`: the same face, round and transparent, for **YouTube Studio > Customization > Video watermark**. YouTube shows it only in landscape view, so not on Shorts.
  - `mark.png`: the whole name on a transparent background.

## Every video
`brand.py join` puts these around an episode:
1. **Opening, about a second and a half.** Wub flies into the glass in the first pictures, with a fat "wub" bass. He slides down, and behind him sits Wink, who winks with a clear "ting". The name is said, shown, and heard. Oz runs through the picture, and the story begins behind him.
2. **The story**, with the small name in the upper left corner.
3. **Ending, about five seconds.** Wub jumps on a giant SUBSCRIBE button: "Subscribe for more!" Oz: "It's free. No tricks!" Wink: "I checked." Then Wub jumps at the camera, which is where the opening begins, so a Short that plays again has no seam.

The opening costs attention if it is long, so it stays under two seconds. YouTube Studio shows for every Short how many people swiped away; compare a few videos with and without the opening before deciding for good. For TikTok and Instagram the button should say FOLLOW: change the word in `story_outro.py` and the line in `stories/outro.json`.

## Old names
Until this decision they were Pip (Wub), Otto (Oz), and Miso (Wink). The program keeps the old names inside: `pip`, `otto`, and `miso` in the story files, the actor files, and the directions. Nobody who watches sees them, and changing them would only risk the finished episodes. New spoken lines, captions, titles, and texts use the new names.

## Checked in January 2027
No YouTube page uses `@wubwink`, and a web search finds nothing called Wubwink. Not checked: trademarks, TikTok, and Instagram.
