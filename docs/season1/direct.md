# From lines to directions

How one episode gets its directions (`model_lab/blender/story_epNN.py`). The spoken lines already exist (`model_lab/blender/stories/epNN.json`). Afterwards [produce.md](produce.md) takes over: pictures, cut, opening, and ending.

The cast: **Wub** the penguin (honest, curious, quick), **Oz** the octopus (the trickster, grand and always found out), **Wink** the cat (dry, calm, sees everything). Inside the program they are still called `pip`, `otto`, and `miso`. Viewers never see or hear those names.

## Read first

All in `model_lab/blender` unless noted.

1. `story_ep16.py`, `story_ep06.py`, `story_ep12.py`: finished examples. Match their form, density, and quality. `story_ep01.py` shows stopped time and Oz as different people, `story_ep05.py` a costume made for one episode, `story_ep09.py` a place rebuilt for one episode.
2. `show.py`, the engine: its first docstring, `EMPTY`, `MOOD`, `TO`, `ARM` and `_wing` (names of poses), `START`, `_otto`, `_pip`, `_miso`.
3. `bits.py` (props and the helpers `on`, `put`, `away`, `Cable`, `Ribbon`, `table`, `laptop`), `locations.py` (places), `wardrobe.py` (costumes), `stage.py` (`home`, `den`, `phone`, `coin`, `piggy`, `machine`, `mic`, `pop`, `hold`), `kit.py` (box, cyl, plate, tube, lathe, text, gradient, materials), `brand.py` (`word`: fat letters that stay readable).
4. Your episode's section in [scripts.md](scripts.md) (the original idea), the table in [review.md](review.md) (what was changed and why), and its section below. Where they differ, the lines and the section below win.

## What to make

- `story_epNN.py` with `PAUSES`, `script(S, E)`, `things()`, `act(t, c, show)`, in the style of the examples: dense tables, short comments that say why, American spelling, a docstring that says how the trick comes out.
- Record the voices before you direct. Times hang on `S("line")` and `E("line")`, never on fixed seconds after the first line.
- 25 to 38 seconds, and a new view about every 2 to 4 seconds. Never the same framing twice in a row.
- **The first picture must already be funny or strange without sound.** The opening with Wub and Wink ends just before it, so the story begins at once: no greeting, no empty room.
- Every line gets a visible action, not only a talking head. At least one sight gag that the lines do not explain.
- Feelings flow: several small beats per line (look, tilt, nod, pose), and the listener reacts too. Nothing stands still and nothing jumps.
- At most two `tips` of 48 characters or fewer: the clue, and the safe step. Sound names must exist in `app/sound.py`. `silent` only where silence is the joke.
- The last joke stays visible for about 2 seconds after the last line. In the very last 0.3 seconds Oz runs across the picture (that is added later), so nothing important happens there.
- The upper left corner (x 40 to 190, y 150 to 195 of 1080 x 1920) carries the small channel name: no text there.

New places, props, and costumes go into your own file: props in `things()`, a place with `locations.SETS["name"] = (x, function)` at module level (x far from the others: home 0, den, door, and studio 90 are taken, so use 200 or more), a costume with `wardrobe.COSTUME["name"] = function`. Reuse the props in `bits.py` and in earlier episodes where they fit.

## Rules of the series

- Show the clue and the safe step, never enough detail to copy the trick. No real brands, banks, apps, or logos, no real names, numbers, or web addresses, no code that can be scanned.
- Nobody pretends to be a human expert who gives money advice. No accent jokes. Nobody is made fun of for being fooled. Nothing that looks like a well-known film character.
- Text in the picture: as little as possible, English, large, straight to the camera (do not rotate `text`, it turns into flat lettering).

## Faults that happened before

Faces cut off or hidden by a prop; heads not in the upper half of the picture; two characters overlapping; the top of Oz's head cut off; props floating, sunk into the floor, or passing through a body; a prop that stays after its moment; a prop too pale or too small to read on a phone; empty space where the joke should be; something important under the captions (around y 1510) or under a tip (y 270 to 390). Look at the start and the end of fast actions too, not only at the middle of the shots. Expect 4 to 8 rounds of small pictures.

Words that are only sounds ("Wee-oo") are written by the speech checker in many ways. Judge those takes by length and likeness, not by the word score.

## The last ten episodes

### 02 The Bank's Emergency Button
Oz is the whole emergency: banker costume, headset, a red desk lamp as the alarm, a giant red button. **The light and the siren are his own breath.** While he sings, the room flashes red and he swells; when he needs air, everything goes dark and he shrinks. That breath is the clue, so the silence before "The siren stopped." must be real silence. Wub looks at the phone, then at us. Wink listens with one ear. After Wub hangs up, Oz presses the button again and again: a bicycle bell falls off and goes "ting". Last picture: one small red blink, then dark.
Tips: "Clue: panic + move your money", "Hang up. Call the number on your card".

### 04 The Menu That Ate My Money
A café (new place; build it well, episode 17 uses it again: counter, two round tables, a board without readable prices, warm light, a window). The menu on the table is a creature: a folded card with a mouth, and it sniffs at Wub's phone in the first picture. Oz is a waiter with an apron and a tiny chef's hat. The phone shows only a mouth and a row of dots, and when Wub reads the address, the words OZ EATS MONEY large on the phone. No real-looking code: a pattern of eight big squares. Wub peels the sticker off the stand. Hungry, the menu turns to Oz and bites the tip of his arm. Last picture: the menu, round and full, burps a coin; Oz blows on his arm.
Tips: "Clue: a menu that wants your bank password", "Read the address before you pay".

### 07 World's Easiest Job
Oz stamps HIRED on everything in the first picture, also on Wub's forehead. The fine office is painted cardboard. **Wub slowly takes over the interview**: first on the small chair, then with a notepad, in the end on the big chair, while Oz sits on the small one. "The whole team! It's me.": Oz behind a desk with several name signs, turning them quickly. When he asks for the fee, the office wall falls forward with a slow creak, and behind it is a broom closet. Wink sits in there on a bucket, as if since the beginning. Last picture: Oz stamps HIRED on a broom with a tie; the broom slowly falls over. "It quit."
Tips: "Clue: you pay first", "A real job pays you".

### 08 The Apartment with One Tiny Problem
The best camera trick of the season. It starts as a luxury commercial: a slow glide through a beautiful living room, sea light, sofa, plant, balcony. Nothing may look like a toy yet. A purple "sofa" in the corner is the tip of Oz's arm, and it waves. Then a huge yellow eye looks in at the window. "Zoom out.": Wink, beside the camera, pulls it back in one single move, through the window, until the flat is a doll's house in Oz's hand. Use real small furniture in a shoebox-sized house and a low f-stop, so the change of size is felt. Last picture: Oz has his head stuck in the little house and wears it like a hat; the tiny light inside goes on.
Tips: "Clue: pay before you can visit", "See it first. Then pay".

### 11 Oops! That's My Money
A park bench (new place) with one pigeon that watches everything. Oz's "picture" of the payment is a child's drawing of a coin with a smile and an arrow. **Wub sends back a picture of the money**: he draws it himself, proudly, and for a second we believe that he has really paid: Wink's eye opens wide. Oz hugs his phone, looks closer, turns it around. Last picture: Oz shows his picture to the pigeon, which sells bread from a small stand; the pigeon hands him a picture of bread. Play the last joke slowly.
Tips: "Clue: a picture is not a payment", "Money by mistake? Let your bank reverse it".

### 13 The World's Saddest Umbrella
The first picture is the umbrella in close-up: big wobbly eyes, tears, a tiny squeak. It stands on a small stage with a donation box (new place: a street corner in soft evening light). Oz wears a raincoat and a big badge, and dabs his eyes. Wink stops time at "Stop.": drops hang in the air, the light turns blue, and she walks around the umbrella and shows a spray bottle in Oz's hidden arm. **Wub's kindness stays and is right.** He looks up a place on his phone (a heart and a house, no name) and gives his coins there: small hearts. Then the umbrella opens and empties all its water over Oz. Last picture: Wub holds the umbrella over wet Oz, kindly. Nobody laughs at Oz.
Tips: "Clue: many tears, no name", "Give, but to a place you looked up".

### 14 The Money Tree
A winter garden (new place, or the den full of plants). The tree is the star: a plastic trunk, paper leaves that look like play money (a smiling octopus, no real currency), tape everywhere. Oz wears a banker's jacket with a garden apron and a straw hat, and waters the tree like a stage magician. Leaves fall, and he sticks them back behind his back with three arms while the front of him smiles. "Then why are you selling it?": hold the silence for a full second and a half; one leaf falls, and we hear it land. Wub leaves with a small real plant that he loves, and a tiny leaf on it turns toward him. Last picture: every leaf falls at once, and one stays on Oz's forehead.
Tips: "Clue: big profit, zero risk", "Guaranteed profit? Walk away".

### 15 Love at First Invoice
The warm episode, and the only one that may be a little sad. Wub at the breakfast table at home, with a hopeful blush; hearts of paper float out of the phone. Oz on his own romantic stage: heart-shaped glasses, a rose, a curtain, a fan that blows petals. The invoice is a long pink paper with hearts on it. **No joke at Wub's cost**: after "So it wasn't real." the music stops and the picture gets quiet. Wink, who never comes close, walks over, sits down against his side, and looks the other way. They sit together by the window; the light is golden. Then back to Oz: the fan turns away from him too. Last picture: he leans over to stay in its wind.
Tips: "Clue: fast love, then a bill", "Never send money to someone you never met".

### 17 Free Wi-Fi, Free Trouble
A chase. In the café of episode 4 a big blue signal, three arcs with small arms and a grin, comes out of a toy router and runs after Wub, over the tables and around the counter, always wanting a hug. Oz wears a hat with an antenna that blinks. Wub asks for the name at the counter; Wink is behind it in an apron, polishing a cup. "We don't have Wi-Fi.": everything stops, and all three look at the signal, then slowly at Oz. "I am a lamp.": he stands stiff, and his antenna blinks. Keep the camera moving with the chase and let it rest for Wink. Last picture: the signal hugs Oz so hard that only his eyes look out; Wub eats cake.
Tips: "Clue: Wi-Fi that wants your email password", "Ask the staff for the network name".

### 19 The Subscription That Wouldn't Die
A maze of cardboard doors seen from above, built like a game show (new place). A glittering door says JOIN; Wub walks in, the door turns out to be painted on and is gone. Every other door says EXIT. Behind them: a wall, a smaller wall, Oz's picture on a loudspeaker. A row of days scratched on the wall behind "I live here now." Wink lies on top of the maze wall the whole time and is seen in the background before she speaks. Wub calls his bank, the big coin pipe that feeds the maze stops, and the walls fall like dominoes, away from him. They fall around Oz. Last picture: from above, Oz alone in a tiny square of four walls, and a door that says EXIT, painted on.
Tips: "Clue: easy to join, hard to leave", "Look for the exit before you join".
