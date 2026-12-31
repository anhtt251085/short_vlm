"""Turns a story into scenes that people act out: who is in it, what they look like, and what they do in each scene.

With an AI key, Claude directs (see writer.py). This file does the same job from the words alone, so the factory
works without a key, and it repairs whatever the AI hands in so that every scene can be filmed.
"""

from __future__ import annotations

import re
import unicodedata

from .actors import ACTIONS, COLOURS, FEELINGS, LOOKS, NEEDS_THING, OUTFITS
from .schemas import Act, Brief, Role
from .world import OBJECTS, find_place, scan, token, turning_point

MOST = 3                                        # people in one scene

# Words for people: words -> (look, outfit; empty: chosen from the story)
PEOPLE = {
    ("ông", "ông nội", "ông ngoại", "cụ ông", "grandfather", "grandpa", "old man"): ("grandpa", ""), ("bà", "bà nội", "bà ngoại", "cụ bà", "bà cụ", "grandmother", "grandma", "old woman"): ("grandma", ""),
    ("bố", "cha", "người bố", "người cha", "chú", "bác", "father", "dad", "uncle"): ("uncle", ""), ("mẹ", "người mẹ", "dì", "hàng xóm", "mother", "mom", "aunt", "neighbour", "neighbor"): ("aunt", ""),
    ("cô giáo", "giáo viên", "teacher"): ("aunt", "office"), ("thầy", "thầy giáo", "sếp", "giám đốc", "quản lý", "boss", "manager"): ("uncle", "office"),
    ("vua", "nhà vua", "hoàng đế", "đức vua", "king", "emperor"): ("uncle", "king"), ("hoàng hậu", "công chúa", "hoàng thái hậu", "queen", "princess"): ("woman", "aodai"),
    ("quan lại", "vị quan", "ông quan", "các quan", "triều thần", "sứ giả", "trạng nguyên", "official", "officials", "envoy"): ("grandpa", "mandarin"), ("dân làng", "người xưa", "người dân", "thần dân", "thợ thủ công", "nghệ nhân", "villagers", "craftsman"): ("man", "ancient"),
    ("bác sĩ", "doctor"): ("uncle", "doctor"), ("y tá", "nurse"): ("woman", "doctor"), ("nông dân", "bác nông dân", "farmer"): ("uncle", "farmer"),
    ("chị", "cô gái", "người vợ", "vợ", "cô ấy", "chị ấy", "woman", "wife", "girlfriend"): ("woman", ""), ("anh", "chàng trai", "người chồng", "chồng", "sinh viên", "anh ấy", "shipper", "man", "husband", "student"): ("man", ""),
    ("nhân viên", "đồng nghiệp", "employee", "colleague"): ("woman", "office"), ("bà chủ", "chủ quán", "chủ shop", "người bán", "người bán hàng", "seller"): ("aunt", "apron"), ("ông chủ", "owner"): ("uncle", "apron"),
    ("cậu bé", "bé trai", "con trai", "em trai", "đứa trẻ", "trẻ con", "em bé", "boy", "child", "kid"): ("boy", ""), ("cô bé", "bé gái", "con gái", "em gái", "bé", "girl", "daughter"): ("girl", ""),
    ("học sinh", "pupil"): ("boy", "school"),
    ("khách", "khách hàng", "khách cũ", "người khách", "khách quen", "customer", "customers", "guest"): ("aunt", ""), ("bạn bè", "người bạn", "bạn thân", "friend", "friends"): ("woman", ""),
}
NOT_PEOPLE = """áo bà ba, bà con, ông trời, cô đơn, cô đọng, chú ý, chú trọng, bác bỏ, anh hùng, nước anh, tiếng anh, bé nhỏ, bé xíu, chị em, đông khách, vắng khách, hết khách, thu hút khách, hút khách, khách sạn, hành khách,
du khách, chính thầy, khách quan, chú thích, mẹ thiên nhiên, bà mẹ, con người, man hinh"""
TITLES = {"ông": "grandpa", "bà": "grandma", "chú": "uncle", "bác": "uncle", "cô": "aunt", "dì": "aunt", "thầy": "uncle", "vua": "uncle", "anh": "man", "chị": "woman", "bé": "", "em": "", "cậu": "man", "bạn": ""}
SHE = set("hà lan mai hoa linh trang hương thảo ngọc vy my nga thu hằng yến nhi huyền phương thủy thuỷ dung loan oanh quyên hạnh hiền vân trinh tuyết diệp ngân châu trâm thư quỳnh đào sen lý nhung liên tâm my mary anna lisa sarah emma".split())
HE = set("minh nam hùng tuấn dũng long khoa huy đức sơn quân phong hải bình tùng cường việt trung kiên bảo khang thành tú tiến hưng quang vinh lâm phúc thắng hoàng duy đạt an toàn tín john david tom peter jack ben".split())
PLACE_AFTER = set("nội an sơn phòng nẵng giang gòn long nam bắc trung đông tây hồng cổ".split())       # Hà Nội, Hội An, Đông Sơn, ...

# What the words show: (action, feeling): words
DOING = [
    ("greet", "joy", "chào, vẫy tay, mời khách, đón khách, wave, welcome, hello"),
    ("talk", "neutral", "hỏi, nói, kể, trả lời, trò chuyện, nói chuyện, bảo, giải thích, khuyên, gọi, bàn, dặn, dạy, hướng dẫn, ask, asked, say, said, tell, told, talk, explain"),
    ("cheer", "joy", "khen, được khen, còn tiền, đẹp lên, khỏe hơn, khỏe hẳn, nhớ thật, praise"), ("greet", "joy", "cảm ơn, thank"), ("talk", "sad", "than, than thở, phàn nàn, chê, complain"),
    ("think", "neutral", "nghĩ, suy nghĩ, băn khoăn, thắc mắc, định, quyết định, tính, tự hỏi, nhận ra, nhớ ra, phát hiện, hiểu ra, think, thought, decide, decided, realise, realize"),
    ("worry", "worried", "lo, lo lắng, sợ, hoảng, nợ, mất, thất bại, thua lỗ, lỗ, hết tiền, cháy túi, bối rối, xẹp lép, hết sạch, trống rỗng, hoang mang, căng thẳng, giật mình, quên, bị lừa, worry, worried, lost, debt, panic, fail, failed"),
    ("cheer", "joy", "vui, mừng, thành công, thắng, hạnh phúc, đông khách, đông khách trở lại, tăng gấp đôi, đỗ, trúng, success, happy, won, win"),
    ("phone", "neutral", "điện thoại, nhắn tin, lướt, bấm, chụp ảnh, đặt hàng, livestream, gọi điện, tin nhắn, phone, scroll, message, texted"),
    ("type", "neutral", "máy tính, laptop, gõ, làm việc, email, website, báo cáo, lập trình, phần mềm, computer, worked, coding"),
    ("sit", "happy", "ngồi, uống, ăn, ăn sáng, uống cà phê, sit, drink, eat"),
    ("tired", "sad", "buồn, vắng, vắng khách, vắng dần, ế, chán, thở dài, nản, thất vọng, sad, empty, disappointed"), ("tired", "tired", "mệt, kiệt sức, uể oải, đuối, buồn ngủ, chờ, chờ đợi, đợi, quá lâu, tired, exhausted, wait, waited"),
    ("give", "happy", "đưa, tặng, trao, tặng quà, phục vụ, biếu, give, gave, serve, offer"),
    ("carry", "happy", "tiết kiệm, ống heo, để dành, bỏ ống, mang, bê, ôm, xách, mua, giao hàng, chuyển, vác, bring, carry, bought, buy"),
    ("point", "surprised", "chỉ lên, chỉ vào, chỉ tay, chỉ cho, nhìn thấy, trông thấy, point, pointed"),
    ("write", "neutral", "viết, ghi, ghi lại, ghi chép, học bài, đọc sách, học, tính toán, lên danh sách, ghi sổ, write, wrote, study, read"),
    ("work", "happy", "pha, nấu, nấu ăn, rửa, đóng gói, cắt, nướng, làm bánh, dọn, pha chế, may, sửa, bán hàng, làm nhanh hơn, cook, bake, pack, brew"),
    ("exercise", "happy", "tập, tập thể dục, tập tạ, nâng tạ, exercise, workout"), ("squat", "happy", "squat, gập gối, đứng lên ngồi xuống, ngồi xổm, squats"),
    ("stretch", "happy", "giãn cơ, kéo giãn, vươn vai, vươn người, duỗi, duỗi người, nghiêng người, stretch, stretched, stretching"), ("jog", "happy", "chạy bộ, chạy, chạy nhanh, run, running, jog, jogging, ran"),
    ("plank", "neutral", "plank, chống đẩy, hít đất, gập bụng, push-up"), ("jump", "joy", "bật nhảy, nhảy dây, nhảy tại chỗ, jumping"), ("breathe", "happy", "hít thở, hít sâu, thở sâu, thở đều, thiền, yoga, breathe, breathing, meditate"),
    ("sleep", "tired", "ngủ, đi ngủ, ngủ quên, ngủ thiếp, nằm, sleep, slept"), ("sleep", "worried", "mất ngủ, trằn trọc"),
    ("walk", "neutral", "đi, bước vào, đến quán, đi đến, đến nơi, về nhà, đi bộ, ghé, đi chơi, đi làm, trở về, quay lại, ra ruộng, ra đồng, ra chợ, ra công viên, walk, went, came, arrive, visit"),
    ("stand", "happy", "thử, mặc, quàng, đeo, tô son, chọn, khoác, wear, try, choose, chose"),
]
NOT_DOING = """chạy xe, chạy quảng cáo, bán chạy, quảng cáo chạy, chạy đơn, thở dài ngao ngán, nằm trong, nằm ở, không quay lại, cũng nói, đi đầu, chỉ đổi, học phí, ra sao, ra đời, hóa ra, thật ra, tìm ra, nói chung, ăn mặc, tính năng, tính cách, nhất định, cố định, ổn định, bàn chân, đi kèm, vui lòng, lo liệu, đồ ăn, món ăn, thức ăn, nước uống, quán ăn, cửa hàng,
không vui, tuy nhiên, mất phí, tính toán lại, mặc dù, học sinh, sinh viên, đại học, trường học, bài học, máy tính tiền, gọi là, có nghĩa, bán hàng rong, mặc cả, trở lại đây"""
BAD = "không, chưa, chẳng, vắng, lo, buồn, mệt, sai, nợ, lỗ, đau, ế, thất bại, quá lâu, than, not, never, no, bad, sad, hard".split(", ")
VIEWER = "bạn, hãy, đừng, nhé, chúng ta, mọi người, you, your, let's".split(", ")
ALONE = {"sleep", "type", "write"}                    # these need the room to themselves
HELD = {"give", "carry", "sit", "work", "write", "stand", "walk"}
TOO_BIG = {"boat", "dragon", "house", "scooter", "customer", "sun", "moon", "speech", "question", "chart_up", "robot", "globe", "rocket", "calendar", "cart", "warning", "shield", "scales", "megaphone", "clock", "target", "trophy", "sprout", "card", "lightbulb", "checklist", "heart", "coins"}
AT_PLACE = {"cafe": "coffee", "kitchen": "vegetables", "warehouse": "parcel", "market": "vegetables", "shop": "gift", "classroom": "book", "library": "book", "office": "laptop"}


ACTIVE = {"exercise", "squat", "stretch", "jog", "plank", "jump", "breathe"}
WEARS = {("áo dài", "ao dai"): "aodai", ("váy", "đầm", "chiếc váy", "dress"): "dress", ("áo khoác", "măng tô", "khăn choàng", "khăn len", "coat"): "coat", ("đồ thể thao", "sportswear"): "sport", ("áo vest", "áo blazer", "blazer", "vest"): "office"}
PAST = " thời xưa | ngày xưa | thuở xưa | thế kỷ | triều | nhà vua | vua | kinh đô | long ago | century | dynasty ".split("|")


ROOM = {"sleep": "bedroom", "sit": "home", "write": "home", "type": "office", "work": "kitchen", "exercise": "gym", "squat": "home", "plank": "home", "jump": "park", "jog": "park"}    # where an action belongs when the scene is somewhere odd
ODD = {"sleep": None, "sit": {"bedroom", "wardrobe", "studio", "gym", "warehouse", "bank", "street", "citadel"}, "write": {"bedroom", "wardrobe", "kitchen", "gym", "street", "bank", "citadel"},
       "type": {"bedroom", "wardrobe", "kitchen", "gym", "street", "park", "beach", "village", "citadel"}, "work": {"bedroom", "wardrobe", "gym", "bank", "citadel", "street", "park", "beach"}, "exercise": {"cafe", "shop", "bank", "kitchen", "wardrobe", "classroom", "library"},
       "squat": {"cafe", "shop", "bank", "kitchen", "library"}, "plank": {"cafe", "shop", "bank", "kitchen", "library", "street", "market"}, "jump": {"cafe", "shop", "bank", "kitchen", "library", "office"},
       "jog": {"cafe", "shop", "bank", "kitchen", "library", "classroom", "office", "home", "bedroom", "wardrobe", "studio", "museum"}}


def _norm(p):
    return tuple(token(w) for w in unicodedata.normalize("NFC", p).split())


def _split(text):
    return [_norm(p) for p in text.replace("\n", " ").split(",") if p.strip()]


_PEOPLE = {**{_norm(w): v for ws, v in PEOPLE.items() for w in ws}, **{p: None for p in _split(NOT_PEOPLE)}}
_DOING = {}
for _a, _f, _words in DOING:
    for _p in _split(_words):
        _DOING.setdefault(_p, (_a, _f))
_DOING.update({p: None for p in _split(NOT_DOING)})


def _find(words, table):
    t, out, i = [token(w) for w in words], [], 0
    while i < len(t):
        for n in range(4, 0, -1):
            p = tuple(t[i:i + n])
            if len(p) == n and p in table:
                if table[p]:
                    out.append((i, n, table[p]))
                i += n
                break
        else:
            i += 1
    return out


def _is_name(words, i):
    """A given name: a known one, written with a capital, and not part of a place name."""
    raw = re.sub(r"\W", "", words[i])
    low = raw.lower()
    if not raw[:1].isupper() or low not in SHE | HE:
        return False
    before = re.sub(r"\W", "", words[i - 1]) if i and words[i - 1][-1:].isalnum() else ""
    if before[:1].isupper() and before.lower() not in TITLES and low in PLACE_AFTER:                # Đông Sơn, Sài Gòn
        return False
    after = re.sub(r"\W", "", words[i + 1]) if i + 1 < len(words) and words[i][-1:].isalnum() else ""
    return not (after[:1].isupper() and after.lower() in PLACE_AFTER)


def mentions(words, skip=()):
    """People named in these words, in order: [(name as the story says it, look, outfit)]."""
    found, taken = [], set()
    for i, w in enumerate(words):
        if not _is_name(words, i) or token(w) in skip:
            continue
        name, before = re.sub(r"\W", "", w), token(words[i - 1]) if i else ""
        look = TITLES.get(before) or ("woman" if name.lower() in SHE else "man")
        if before in ("bé",) or (before == "em" and i > 1 and token(words[i - 2]) == "bé"):
            look = "girl" if name.lower() in SHE else "boy"
        found.append((i, name, look, "king" if before == "vua" else "")); taken |= {i, i - 1} if before in TITLES else {i}
    for i, n, (look, outfit) in _find(words, _PEOPLE):
        if taken & set(range(i, i + n)) or token(words[i]) in skip:
            continue
        found.append((i, " ".join(token(w) for w in words[i:i + n]), look, outfit))
    seen, out = set(), []
    for _, name, look, outfit in sorted(found):
        if name.lower() not in seen:
            seen.add(name.lower()); out.append((name, look, outfit))
    return out


def clothes(look, story, first):
    """Everyday clothes, unless the story says otherwise."""
    words = story.split()
    places = {p for _, _, p in scan(words, "place")}
    low = f" {story.lower()} "
    past = any(f" {p.strip()} " in low for p in PAST) and not re.search(r"hôm nay|bảo tàng|du khách|today|museum", low)
    if LOOKS[look].child:
        if past:
            return "aodai"
        if places & {"gym"}:
            return "sport"
        return "school" if places & {"classroom", "library"} or " trường" in low else "casual"
    if "village" in places and look in ("grandpa", "grandma", "uncle", "aunt"):
        return "farmer"
    if first and places & {"cafe", "shop", "kitchen", "market"} and re.search(r"(quán|cửa hàng|tiệm|sạp|shop)[^.!?]{0,20} của |mở (một |cái )?(quán|cửa hàng|tiệm|shop)| chủ | bán (hàng|bánh|cà phê|phở|rau|đồ)|(her|his) (café|cafe|shop)| owns ", low):
        return "apron"
    if past:
        return "ancient"
    if first and any(q[2][0] in ACTIVE for q in _find(words, _DOING)):
        return "sport"
    if first and places & {"office", "bank"}:
        return "office"
    return "casual"


def cast_story(text, skip=()) -> list[Role]:
    """Everyone in the story who can be shown. The same words always give the same people."""
    roles, looks, meant, colours = [], [], set(), list(COLOURS)[:9]
    order = [5, 0, 4, 7, 1, 3, 8, 2, 6]
    for name, look, outfit in mentions(text.split(), skip)[:8]:
        if look in meant and not name[:1].isupper() or len(roles) == 6:                  # "anh" after "anh Hùng" is the same person
            continue
        meant.add(look)
        if look in looks:                                   # two people should not look the same
            look = {"man": "uncle", "uncle": "man", "woman": "aunt", "aunt": "woman"}.get(look, look)
        looks.append(look)
        roles.append(Role(name=name, look=look, outfit=outfit or clothes(look, text, not roles), colour=colours[order[len(roles) % 9]]))
    return roles


def _doing(words):
    found = _find(words, _DOING)
    low = {token(w) for w in words}
    if not found:
        return None
    rank = {"walk": 0, "stand": 1, "think": 2, "sit": 2, "talk": 3, "carry": 3}
    i, n, (action, feeling) = max(found, key=lambda q: (rank.get(q[2][0], 4), q[1], -q[0]))
    if feeling in ("happy", "joy", "neutral") and low & set(BAD):
        feeling = "worried" if action in ("think", "talk", "write", "type", "phone") else "sad"
        action = "tired" if action == "cheer" else action
    return action, feeling


def stage(brief: Brief, story: str, skip=()) -> None:
    """Puts people into every scene that tells the story. The lesson and the goodbye stay with the presenter."""
    brief.cast = cast_story(story, skip)
    by_name = {r.name.lower(): r for r in brief.cast}
    looks = {}
    for name, look, _ in mentions(story.split(), skip):
        if name.lower() in by_name:
            looks.setdefault(look, by_name[name.lower()])
    who = lambda name, look: by_name.get(name.lower()) or looks.get(look)
    place_now, lead, dressed = "", None, {}
    for k, beat in enumerate(brief.beats):
        words = beat.voiceover.split()
        place_now = beat.visual.place or find_place(words, place_now) or place_now
        beat.visual.actors, beat.visual.then = [], []
        if k == len(brief.beats) - 1 and k:
            continue
        here = []
        for name, look, _ in mentions(words, skip):
            if (r := who(name, look)) and r not in here:
                here.append(r)
        if not here and {token(w) for w in words} & set(skip):               # the presenter's own part of the story
            lead = None
        to_viewer = any(v in f" {beat.voiceover.lower()} " for v in (f" {v}" + e for v in VIEWER for e in (" ", ",", ".", "!")))
        named = [r for r in here if r.name[:1].isupper()]
        if (to_viewer and not named) or not (here or lead):
            continue
        lead = named[0] if named else lead or here[0]
        people = here + ([lead] if lead not in here and len(here) < 2 else [])
        people = people[:MOST]
        turn = turning_point(words)
        before, after = (_doing(words[:turn]), _doing(words[turn:])) if turn else (None, None)
        if not (before and after and before != after):
            before, after = _doing(words), None
        action, feeling = before or (("think", "stand")[k % 2], "neutral")
        things = [o for _, _, o in scan(words, "object") if o not in TOO_BIG]
        acts = [Act(who=people[0].name, action=action, feeling=feeling)]
        for q, r in enumerate(people[1:]):
            other = {"talk": ("talk" if q == 0 and feeling in ("sad", "worried") else "stand", "neutral"), "give": ("cheer", "joy"), "cheer": ("cheer", "joy"), "work": ("stand", "happy"), "worry": ("stand", "worried"), "tired": ("stand", "sad")}.get(action, ("stand", "neutral"))
            acts.append(Act(who=r.name, action=other[0], feeling=other[1]))
        if things and acts[0].action in HELD:
            acts[0].holds = things[0]
        for r in people[:1]:                                # new clothes stay on until the next change
            new = next((o for keys, o in WEARS.items() if any(f" {q} " in f" {' '.join(token(w) for w in words)} " for q in keys)), "")
            if new and any(q[2][0] in ("stand", "greet", "cheer") for q in _find(words, _DOING)) and not {"không", "chưa", "cất"} & {token(w) for w in words} and not (new == "dress" and not LOOKS[r.look].female):
                dressed[r.name] = new
        for a in acts:
            a.wears = dressed.get(a.who, "")
        beat.visual.actors = acts
        if after:                                           # the sentence turns: so do the people
            beat.visual.then = [Act(who=acts[0].who, action=after[0], feeling=after[1], holds=next((o for _, _, o in scan(words[turn:], "object") if o not in TOO_BIG and after[0] in HELD), ""))] + [
                Act(who=a.who, action=a.action, feeling=after[1] if a.action == "stand" else a.feeling) for a in acts[1:]]
            for a in beat.visual.then:
                a.wears = dressed.get(a.who, "")
    repair(brief)


def show_clothes(brief: Brief) -> None:
    """For a story about clothes: nobody wears them before the words bring them, and no desk or blanket hides them."""
    named = [{o for keys, o in WEARS.items() if any(f" {q} " in f" {' '.join(token(w) for w in b.voiceover.split())} " for q in keys)} for b in brief.beats]
    for r in brief.cast:
        mine = [(k, a) for k, b in enumerate(brief.beats) for a in b.visual.actors + b.visual.then if a.who.lower() == r.name.lower()]
        since = next((k for k, o in enumerate(named) if r.outfit in o), None)
        if r.outfit in ("coat", "aodai", "dress") and since is not None and mine and mine[0][0] < since:
            for k, a in mine:
                a.wears = a.wears or (r.outfit if k >= since else "")
            r.outfit = "casual"
        for k, a in mine:
            if (a.wears or r.outfit) in named[k] and a.action in ("work", "type", "sit", "write", "sleep"):
                a.action = "stand"


def repair(brief: Brief) -> None:
    """Whatever wrote the scenes, make sure each one can be filmed."""
    roles = {r.name.lower(): r for r in brief.cast}
    place, last = "", None
    for k, beat in enumerate(brief.beats):
        place = beat.visual.place or find_place(beat.voiceover.split(), place) or place
        first = beat.visual.actors[0].action if beat.visual.actors else ""
        if first in ODD and place and not beat.visual.place and (place != "bedroom" if first == "sleep" else place in ODD[first]):
            place = beat.visual.place = ROOM[first]
        beat.visual.actors = _fit(beat.visual.actors, roles, place, last)
        last = [(a.who, a.action) for a in beat.visual.actors] or last
        if beat.visual.then:
            beat.visual.then = _fit(beat.visual.then if beat.visual.actors else [], roles, place, last)
            last = [(a.who, a.action) for a in beat.visual.then] or last


def _fit(wanted, roles, place, last):
    """The people of one shot, so that the picture works."""
    acts, seen = [], set()
    for a in wanted:
        if a.who.lower() in roles and a.who.lower() not in seen:
            seen.add(a.who.lower()); acts.append(a)
    if any(a.action in ALONE for a in acts) and len(acts) > 1 and acts[0].action not in ALONE:
        for a in acts:
            a.action = "stand" if a.action in ALONE else a.action
    if acts and acts[0].action == "walk":                              # they go together
        for a in acts[1:]:
            a.action = "walk" if a.action == "stand" else a.action
    if acts and acts[0].action == "sleep":
        acts = acts[:1]
    for i, a in enumerate(acts[:MOST]):
        if a.action in ACTIVE - {"exercise"}:                          # free hands
            a.holds = ""
        if a.holds == "scarf" and (a.wears or roles[a.who.lower()].outfit) == "coat":       # already round the neck
            a.holds = ""
        if a.wears == "dress" and not LOOKS[roles[a.who.lower()].look].female:
            a.wears = ""
        if i and a.action in ALONE | {"work", "sit"}:                  # one piece of furniture is enough
            a.action = "stand"
        if a.holds not in OBJECTS or a.holds in TOO_BIG or (a.holds == "conical_hat" and roles[a.who.lower()].outfit == "farmer"):     # not for hands, or already on the head
            a.holds = ""
        if not a.holds:
            a.holds = AT_PLACE.get(place, {"sit": "coffee", "write": "book"}.get(a.action, "gift")) if a.action in ("sit", "work", "write") else NEEDS_THING.get(a.action, "")
            if a.holds == "laptop":
                a.holds = "book"
    # The same person doing the same thing twice in a row looks stuck
    key = [(a.who, a.action) for a in acts]
    if key and key == last:
        swap = {"talk": "point", "stand": "talk", "think": "write", "worry": "tired", "tired": "worry", "cheer": "greet", "squat": "stretch", "stretch": "breathe", "jog": "stretch", "plank": "breathe", "jump": "stretch", "breathe": "stretch", "exercise": "stretch", "walk": "stand", "work": "stand", "phone": "think", "type": "think", "sit": "think", "write": "think"}
        acts[0].action = "carry" if acts[0].holds and acts[0].action == "stand" else swap.get(acts[0].action, "stand")
    return acts[:MOST]
