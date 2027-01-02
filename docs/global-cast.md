# Worldwide cast: Wub, Oz, Wink

The cast of WUBWINK, an English-first channel (the brand is in `brand.md`). Until January 2027 the three were called Pip, Otto, and Miso, and the code still uses those names. The Vietnamese cast in `character-bible.md` is unchanged.
Status: the suggested set (Wub A, Oz B, Wink C) exists as reusable 3D actors in `assets/actors/`, and story 1 is a finished sample (`model_lab/blender/story_boss.py`). The voices are made with VoxCPM2 from written descriptions: Wub a hopeful young man, Oz a dramatic British villain, Wink a dry British woman (chosen by the owner). Names are not checked for trademarks.

| Character | Role | Always true |
|---|---|---|
| **Wub**, penguin | Hopeful and a little greedy; falls for the trick | small yellow bag with Wub's money; never stupid, just in a hurry |
| **Oz**, octopus | The trickster, always pretending to be someone else | stays the same colour under every costume, so viewers can spot Oz |
| **Wink**, cat | Notices everything, stops time and shows how the trick worked | pocket watch on the collar; dry, never shouts, never mocks Wub |

Looks A, B, and C of each are rows in `LOOKS` in `model_lab/blender/trio.py`. Oz's costumes so far: boss, courier, banker, cat.

Suggested set: Wub A, Oz B (purple), Wink C (calico). Avoid Oz A and Wink A: a red, heavy-lidded octopus is close to Hank in *Finding Dory*,
and a grumpy Siamese-type cat is close to Grumpy Cat. This is a visual judgement, not a legal check.

## Rules for stories
- Tell a story. No character is an expert or gives money advice.
- Show the clue and how to stay safe, never enough detail to copy the trick.
- Change the ending: sometimes Wub wins, sometimes Oz is tricked.
- Almost no words inside the picture, so other languages only need a new voice and captions.
- For adults: not "made for kids".
- True stories about real companies need checked sources.

## The first longer story (about 80 seconds)
**"Wink is calling"** (`stories/voice.json`, `story_voice.py`). A crying Wink begs Wub for money on the phone, while the real Wink sits right behind Wub. Oz has copied Wink's voice.
Wub asks for the secret word, and Oz guesses "fish", "tuna", "two tunas". Then Oz's own phone rings: it is Oz's mother, or so it seems. Last twist: Wub says the secret word out loud while the call is still on.
Lesson: agree on a secret word with your family, which the [FBI also advises](https://www.ic3.gov/PSA/2024/PSA241203). The story never shows how a voice is copied.

Rules for longer videos: a surprise about every five seconds, no shot longer than about seven seconds, and the lesson only at the end.

## Three test stories (30 to 40 seconds)
1. **Scam, "Your boss is calling".** A message from "the boss": buy gift cards, now, tell nobody. Wub runs to the shop. Wink stops time: a tentacle holds the phone. Clue: hurry plus secret. Ending: Wub calls the real boss, who is standing behind them.
2. **Psychology, "2 a.m.".** Wub cannot sleep and sees a banana slicer, "only 1 left". Wink shows Oz resetting the counter to 1 every time. Ending: Wub closes the phone; Oz, alone, buys the slicer.
3. **Business, "The busiest fish shop".** The queue goes round the corner and the till is empty. Wink lays out one fish: it costs 5 and sells for 4, so every happy customer costs Wub 1. Ending: Wub raises the price, half the queue leaves, and Wub makes money for the first time.
