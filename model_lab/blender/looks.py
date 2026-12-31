"""How each character of the cast looks. Skeleton, mouth, eyes, hands, and gestures are shared.

Colours are hex. `face` picks the fur pattern, `ears` and `tail` the shape, `extras` the accessories.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Look:
    fur: str
    pale: str                      # lower face, inner ears
    dark: str                      # ear tips, mask, stripes, rings
    face: str = "fox"              # fox, mask, tuxedo, plain, stripes, buffalo, clouded
    ears: str = "fox"              # fox, cat, round, tall_round, lop, buffalo
    tail: str = "bushy"            # bushy, ringed, slim, tuft, none
    cheeks: bool = True            # pointed fur tufts on the cheeks
    hair: str | None = None
    hair_style: str = "quiff"      # quiff, tuft, bob
    lid: float = 0.40              # how far the relaxed eyes are open
    tilt: float = 0.05             # how much the outer corners of the eyes rise
    brow: str = "#43241C"
    iris: str = "#7A3A12"
    nose: str = "#2C1512"
    nose_width: float = 1.0
    paw: str = "#5B3323"
    glasses: str | None = None     # square, round
    frame: str = "#2A201E"
    jacket: str = "#1C2045"
    knit: str = "#8F949F"
    trousers: str = "#23262F"
    shoes: str = "#D3D2CE"
    pin: str = "#FFB703"
    accent: str = "#FFB703"        # colour of hats, scarves, bows, and headphones
    extras: tuple = ()             # beanie, headphones, headband, flower, whiskers, hoops
    whiskers: str = "#F4F0F0"
    outfit: str = "blazer"         # see outfits.py
    # Makeup. None leaves the natural face.
    shadow: str | None = None      # eyeshadow
    liner: str | None = None       # eyeliner colour
    wing: float = 0.0              # length of the wing at the outer corner
    lashes: bool = False
    blush: str | None = None
    lipstick: str | None = None
    nails: str | None = None


LOOKS = {
    "fox": Look(fur="#F27A1A", pale="#F1D6BC", dark="#6A3420", hair="#7E4022", glasses="square"),
    # Xu, personal finance: raccoon in a quarter-zip knit and a beanie
    "raccoon": Look(fur="#8E9097", pale="#EFEAE2", dark="#2D2E36", face="mask", lid=0.42, ears="round", tail="ringed", brow="#23232A", iris="#8A5A1C",
                    paw="#2D2E36", jacket="#1D5A48", knit="#F0E9DC", trousers="#2B2A2C", accent="#F2A81D", outfit="quarterzip", extras=("beanie",)),
    # Mực, technology and AI: tuxedo cat in a colour-block hoodie, with headphones and neon graphic liner
    "cat": Look(fur="#2B2C38", pale="#F0ECE8", dark="#17171F", face="tuxedo", lid=0.44, tilt=0.11, ears="cat", tail="slim", brow="#565A74", iris="#12A5B8", nose="#D98A8C",
                paw="#F0ECE8", jacket="#5B45B8", knit="#20222D", trousers="#2A2C36", shoes="#EDEDEB", accent="#28D5E8", outfit="hoodie",
                extras=("headphones", "whiskers"), liner="#2BE0F2", wing=0.9, lashes=True, nails="#28D5E8"),
    # Bông, study skills: lop-eared rabbit in a cable cardigan, Peter Pan collar and bow, with a fresh pink flush
    "rabbit": Look(fur="#EBDCCB", pale="#FBF5EE", dark="#D9A79A", face="plain", lid=0.48, hair="#F4E6D6", hair_style="tuft", ears="lop", tail="none", cheeks=False, brow="#8A6552",
                   iris="#5B3A7A", nose="#D98582", nose_width=0.80, paw="#F3E8DB", glasses="round", frame="#C08A2C", jacket="#D9705F", knit="#FFF6E8", trousers="#4A5674",
                   accent="#2E4A7D", outfit="cardigan", extras=("flower", "whiskers"), whiskers="#C9B7A6", liner="#5A3A34", lashes=True, blush="#F08C84", lipstick="#E58A86"),
    # Nghé, Vietnamese history and culture: buffalo calf in an áo bà ba with the checked khăn rằn
    "buffalo": Look(fur="#6B5A55", pale="#CDB5A2", dark="#3B302E", face="buffalo", lid=0.47, hair="#2A1F1C", hair_style="tuft", ears="buffalo", tail="tuft", cheeks=False,
                    brow="#2A201E", iris="#6A3A18", nose="#3A2C2B", nose_width=1.75, paw="#3B302E", jacket="#2F5273", knit="#E9DDC4", trousers="#1D1C22", shoes="#8A5F3C",
                    pin="#C99A5B", accent="#C23A32", outfit="baba"),
    # Vằn, healthy habits: tiger coach in a retro track jacket with a whistle
    "tiger": Look(fur="#EBA437", pale="#FBF1E1", dark="#2C1D17", face="stripes", lid=0.46, ears="round", tail="slim", brow="#2C1D17", iris="#4F7A22", nose="#C7716A",
                  nose_width=1.15, paw="#EBA437", jacket="#12908F", knit="#F8F5EE", trousers="#11263A", accent="#F0502F", outfit="track", extras=("headband", "whiskers")),
    # Gấm, fashion and lifestyle: a clouded leopard ("báo gấm"; gấm is also the word for brocade)
    "leopard": Look(fur="#DDB47C", pale="#FCF4E8", dark="#3A2620", face="clouded", lid=0.45, tilt=0.12, hair="#2E1512", hair_style="bob", ears="tall_round", tail="ringed", cheeks=False,
                    brow="#2E1A14", iris="#5E8C4A", nose="#C9736E", nose_width=0.85, paw="#E3BE8B", jacket="#C39A68", knit="#17141A", trousers="#17141A", shoes="#1B1A1E",
                    accent="#C2255C", outfit="trench", extras=("hoops",), shadow="#8E4A5C", liner="#140C0E", wing=1.0, lashes=True, blush="#E07A6E", lipstick="#A81E45",
                    nails="#A81E45"),
}
# Second outfits. The head and face stay the same, so only the body needs new pictures.
LOOKS["leopard_aodai"] = replace(LOOKS["leopard"], outfit="aodai", jacket="#8E1230", trousers="#F6EBDD", shoes="#D9A441")
