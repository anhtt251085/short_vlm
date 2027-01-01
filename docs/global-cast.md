# Worldwide cast (draft 1): Pip, Otto, Miso

A second cast for an English-first channel. The Vietnamese cast in `character-bible.md` is unchanged.
Status: the suggested set (Pip A, Otto B, Miso C) exists as reusable 3D actors in `assets/actors/`, and story 1 is a finished sample (`model_lab/blender/story_boss.py`). The voices are made with VoxCPM2 from written descriptions: Pip a hopeful young man, Otto a dramatic British villain, Miso a dry British woman (chosen by the owner). Names are not checked for trademarks.

| Character | Role | Always true |
|---|---|---|
| **Pip**, penguin | Hopeful and a little greedy; falls for the trick | small yellow bag with Pip's money; never stupid, just in a hurry |
| **Otto**, octopus | The trickster, always pretending to be someone else | stays the same colour under every costume, so viewers can spot Otto |
| **Miso**, cat | Notices everything, stops time and shows how the trick worked | pocket watch on the collar; dry, never shouts, never mocks Pip |

Looks A, B, and C of each are rows in `LOOKS` in `model_lab/blender/trio.py`. Otto's costumes so far: boss, courier, banker, cat.

Suggested set: Pip A, Otto B (purple), Miso C (calico). Avoid Otto A and Miso A: a red, heavy-lidded octopus is close to Hank in *Finding Dory*,
and a grumpy Siamese-type cat is close to Grumpy Cat. This is a visual judgement, not a legal check.

## Rules for stories
- Tell a story. No character is an expert or gives money advice.
- Show the clue and how to stay safe, never enough detail to copy the trick.
- Change the ending: sometimes Pip wins, sometimes Otto is tricked.
- Almost no words inside the picture, so other languages only need a new voice and captions.
- For adults: not "made for kids".
- True stories about real companies need checked sources.

## The first longer story (about 80 seconds)
**"Miso is calling"** (`stories/voice.json`, `story_voice.py`). A crying Miso begs Pip for money on the phone, while the real Miso sits right behind Pip. Otto has copied Miso's voice.
Pip asks for the secret word, and Otto guesses "fish", "tuna", "two tunas". Then Otto's own phone rings: it is Otto's mother, or so it seems. Last twist: Pip says the secret word out loud while the call is still on.
Lesson: agree on a secret word with your family, which the [FBI also advises](https://www.ic3.gov/PSA/2024/PSA241203). The story never shows how a voice is copied.

Rules for longer videos: a surprise about every five seconds, no shot longer than about seven seconds, and the lesson only at the end.

## Three test stories (30 to 40 seconds)
1. **Scam, "Your boss is calling".** A message from "the boss": buy gift cards, now, tell nobody. Pip runs to the shop. Miso stops time: a tentacle holds the phone. Clue: hurry plus secret. Ending: Pip calls the real boss, who is standing behind them.
2. **Psychology, "2 a.m.".** Pip cannot sleep and sees a banana slicer, "only 1 left". Miso shows Otto resetting the counter to 1 every time. Ending: Pip closes the phone; Otto, alone, buys the slicer.
3. **Business, "The busiest fish shop".** The queue goes round the corner and the till is empty. Miso lays out one fish: it costs 5 and sells for 4, so every happy customer costs Pip 1. Ending: Pip raises the price, half the queue leaves, and Pip makes money for the first time.
