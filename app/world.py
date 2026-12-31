"""Where a scene happens and which things appear in it, read from the words being spoken.

Pictures come from model_lab/blender: sets.py draws the places, props.py and objects.py the things.
To add one: build it there, render it, and add a line here.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PLACE_FILES, OBJECT_FILES = ASSETS / "places", ASSETS / "character" / "props"

# id: (name for the dashboard, Vietnamese and English words that call for it)
PLACES = {
    "cafe": ("Café", "quán cà phê, cà phê, quán, quán nước, trà sữa, pha chế, coffee, cafe"),
    "shop": ("Shop", "cửa hàng, tiệm, shop, bán hàng, quầy, thu ngân, store"),
    "office": ("Office", "văn phòng, đi làm, công ty, họp, cuộc họp, sếp, đồng nghiệp, công sở, office, meeting, company, coworker"),
    "home": ("Living room", "ở nhà, về nhà, phòng khách, gia đình, nhà cửa, căn hộ, at home, living room, family"),
    "bedroom": ("Bedroom", "phòng ngủ, giường, đi ngủ, ngủ, giấc ngủ, mất ngủ, thức khuya, thức dậy, ngủ dậy, bedroom, bed, sleep"),
    "wardrobe": ("Dressing room", "tủ đồ, tủ quần áo, quần áo, phối đồ, áo khoác, váy, thử đồ, mặc, áo dài, thời trang, wardrobe, clothes, outfit, wear"),
    "kitchen": ("Kitchen", "bếp, nhà bếp, nấu, nấu ăn, bữa sáng, bữa cơm, ăn sáng, món ăn, tủ lạnh, kitchen, cook, breakfast"),
    "classroom": ("Classroom", "lớp học, lớp, trường học, cô giáo, thầy giáo, học sinh, bài giảng, bài kiểm tra, từ vựng, tiếng anh, classroom, teacher, school"),
    "library": ("Library", "thư viện, đọc sách, cuốn sách, sách, ôn thi, ôn bài, ghi chú, library, reading"),
    "studio": ("Tech desk", "máy tính, phần mềm, lập trình, trí tuệ nhân tạo, ai, chatbot, livestream, tài khoản, mật khẩu, hacker, computer, software, password"),
    "bank": ("Bank", "ngân hàng, gửi tiết kiệm, vay, lãi suất, khoản vay, trả nợ, bank, loan, interest"),
    "market": ("Market", "chợ, đi chợ, phiên chợ, hàng rong, tiểu thương, rau, market"),
    "street": ("Old street", "phố, phố cổ, đường phố, dạo phố, đi chơi, vỉa hè, hội an, hà nội, đám cưới, tiệc cưới, xe máy, street, town"),
    "village": ("Village and rice fields", "làng, quê, về quê, ruộng, lúa, cánh đồng, đồng lúa, nông dân, miền tây, ông bà, thời xưa, village, farm, rice field"),
    "citadel": ("Old citadel", "kinh thành, huế, thành cổ, di tích, cổng thành, hoàng thành, thăng long, citadel"),
    "palace": ("Royal hall of the past", "vua, nhà vua, triều đình, triều, cung đình, hoàng cung, cung điện, hoàng đế, hoàng hậu, ngai vàng, dâng vua, king, queen, emperor, palace, throne"),
    "museum": ("Museum", "bảo tàng, hiện vật, cổ vật, trưng bày, triển lãm, khảo cổ, museum, exhibition, artefact, artifact"),
    "gym": ("Gym", "tập, phòng gym, phòng tập, tập thể dục, thể dục, tạ, squat, giãn cơ, vận động, gym, workout, exercise, stretch"),
    "park": ("Park", "công viên, đi bộ, chạy bộ, bờ hồ, đi dạo, cây xanh, ngoài trời, park, walk, running"),
    "beach": ("Beach", "biển, bãi biển, du lịch, kỳ nghỉ, nghỉ mát, beach, holiday, travel"),
    "warehouse": ("Order warehouse", "đơn hàng, nhà kho, kho hàng, đóng gói, giao hàng, bán online, sàn thương mại, orders, warehouse, delivery"),
}
NIGHT = "buổi tối, tối, tối đó, tối qua, đêm, ban đêm, nửa đêm, khuya, thức khuya, đi ngủ, night, evening, midnight"
DAY = "sáng, buổi sáng, trưa, chiều, buổi chiều, bữa sáng, ban ngày, thức dậy, hôm sau, morning, noon, afternoon, breakfast"

# id: (name for the dashboard, how much it shows by itself: 2 a thing, 1 an idea, words)
OBJECTS = {
    "coffee": ("Coffee", 2, "cà phê, trà, trà sữa, đồ uống, coffee, tea"),
    "noodles": ("Bowl of phở", 2, "phở, bún, mì, hủ tiếu, noodles"),
    "bread": ("Bánh mì", 2, "bánh mì, sandwich"),
    "rice": ("Bowl of rice", 2, "cơm, bữa cơm, gạo, hạt gạo, rice"),
    "vegetables": ("Vegetables", 2, "rau, rau củ, củ quả, rau xanh, vegetables"),
    "apple": ("Apple", 2, "trái cây, hoa quả, quả táo, fruit, apple"),
    "water": ("Glass of water", 2, "nước, uống nước, ly nước, cốc nước, water"),
    "scarf": ("Silk scarf", 2, "khăn, khăn lụa, lụa, khăn choàng, scarf, silk"),
    "earrings": ("Earrings", 2, "hoa tai, bông tai, khuyên tai, trang sức, earrings, jewellery"),
    "handbag": ("Handbag", 2, "túi xách, chiếc túi, giỏ xách, handbag"),
    "dress": ("Dress", 2, "váy, đầm, quần áo, bộ đồ, dress, clothes"),
    "ao_dai": ("Áo dài", 2, "áo dài"),
    "shoes": ("High heels", 2, "giày cao gót, đôi giày, giày, guốc, heels, shoes"),
    "sneaker": ("Running shoe", 2, "giày thể thao, giày chạy, đi bộ, chạy bộ, sneakers, running, walk"),
    "lipstick": ("Lipstick", 2, "son, tô son, thỏi son, son môi, trang điểm, lipstick, makeup"),
    "mirror": ("Mirror", 2, "gương, soi gương, mirror"),
    "laptop": ("Laptop", 2, "máy tính, laptop, phần mềm, trang web, website, computer, software"),
    "robot": ("Robot", 2, "robot, ai, trí tuệ nhân tạo, chatbot"),
    "phone": ("Phone", 2, "điện thoại, ứng dụng, app, phone, livestream"),
    "lock": ("Lock", 2, "mật khẩu, ổ khóa, password, lock"),
    "shield": ("Shield", 2, "bảo mật, xác thực, hai lớp, xác thực hai lớp, an toàn, bảo vệ, security, safe, protect"),
    "camera": ("Camera", 2, "chụp ảnh, máy ảnh, tấm ảnh, quay video, camera, photo"),
    "warning": ("Warning sign", 1, "cẩn thận, lừa đảo, cảnh báo, nguy hiểm, sai lầm, giật mình, warning, scam, mistake, danger"),
    "book": ("Book", 2, "sách, cuốn sách, đọc sách, quyển vở, cuốn sổ, book"),
    "pencil": ("Pencil", 2, "viết, ghi chú, ghi lại, cây bút, ghi, write, notes"),
    "graduation": ("Graduation cap", 2, "tốt nghiệp, đại học, bằng cấp, kỳ thi, thi, sinh viên, graduate, university, exam"),
    "calendar": ("Calendar", 1, "tuần, tháng, mỗi ngày, hằng ngày, ba ngày, bảy ngày, lịch, week, month, every day"),
    "clock": ("Clock", 1, "phút, giờ, thời gian, lâu, quá lâu, chờ, chờ nước, chờ món, chờ đợi, muộn, minute, hour, time, wait"),
    "magnifier": ("Magnifying glass", 1, "tìm, tìm hiểu, kiểm tra, nghiên cứu, tìm kiếm, search, check, find"),
    "speech": ("Speech bubble", 1, "hỏi, câu hỏi, trò chuyện, nói chuyện, tin nhắn, nhắn tin, trả lời, phản hồi, ask, answer, message, talk"),
    "question": ("Question mark", 1, "vì sao, tại sao, thắc mắc, why"),
    "lightbulb": ("Light bulb", 1, "ý tưởng, mẹo, bí quyết, cách mới, cách làm, idea, tip, trick"),
    "checklist": ("Checklist", 1, "danh sách, kế hoạch, thói quen, việc cần làm, đầu tiên, list, plan, habit"),
    "dumbbell": ("Dumbbell", 2, "tạ, tập, tập tạ, thể dục, vận động, workout, exercise, gym"),
    "heart": ("Heart", 2, "tim, nhịp tim, trái tim, sức khỏe, khỏe mạnh, heart, health"),
    "moon": ("Moon", 2, "ngủ, giấc ngủ, đi ngủ, mất ngủ, thức khuya, nửa đêm, sleep"),
    "lotus": ("Lotus", 2, "sen, hoa sen, thiền, hít thở, thư giãn, lotus, relax, breathe"),
    "wallet": ("Wallet", 2, "ví tiền, chiếc ví, cái ví, chi tiêu, ngân sách, wallet, budget, spending"),
    "piggy": ("Piggy bank", 2, "tiết kiệm, ống heo, heo đất, để dành, quỹ dự phòng, savings, save"),
    "card": ("Bank card", 2, "thẻ, thẻ tín dụng, ngân hàng, tài khoản, credit card, bank, account"),
    "banknotes": ("Banknotes", 2, "tiền, lương, triệu, nghìn, ngàn, tiền lương, trả nợ, nợ, money, salary, debt"),
    "coins": ("Coins", 1, "đồng, giá, tiền lẻ, chi phí, price, cost, coin"),
    "chart_up": ("Rising chart", 1, "tăng, doanh thu, lãi, lợi nhuận, tiến bộ, grow, revenue, profit, progress"),
    "house": ("House", 2, "tiền nhà, thuê nhà, căn nhà, ngôi nhà, mua nhà, house, rent"),
    "parcel": ("Parcel", 2, "đơn hàng, đóng gói, gói hàng, giao hàng, kiện hàng, parcel, order, delivery"),
    "gift": ("Gift", 2, "quà, món quà, tặng, sinh nhật, ngày sinh, khuyến mãi, gift, birthday"),
    "cart": ("Shopping cart", 1, "mua, bán, mua sắm, đi chợ, buy, sell, shopping"),
    "customer": ("People", 1, "khách, khách hàng, khách cũ, mọi người, bạn bè, gia đình, customer, customers, people, friends, family"),
    "target": ("Target", 2, "mục tiêu, goal, target"),
    "trophy": ("Trophy", 1, "thắng, thành công, chiến thắng, win, success"),
    "rocket": ("Rocket", 2, "khởi nghiệp, khai trương, ra mắt, startup, launch"),
    "megaphone": ("Megaphone", 2, "quảng cáo, marketing, giảm giá, thông báo, advertising, discount"),
    "scales": ("Scales", 1, "so sánh, cân bằng, cân nhắc, công bằng, compare, balance"),
    "sprout": ("Young plant", 1, "trồng, cái cây, lớn lên, phát triển, nảy mầm, plant"),
    "conical_hat": ("Nón lá", 2, "nón lá, chiếc nón, nông dân, farmer"),
    "lantern": ("Lantern", 2, "đèn lồng, lồng đèn, trung thu, lễ hội, hội an, lantern, festival"),
    "drum": ("Bronze drum", 2, "trống đồng, đông sơn, bronze drum"),
    "boat": ("Old boat", 2, "thuyền, đoàn thuyền, thuyền rồng, con thuyền, chiến thuyền, boat, boats, ship, fleet"),
    "dragon": ("Golden dragon", 2, "rồng, rồng vàng, con rồng, dragon"),
    "peach_blossom": ("Peach blossom", 2, "hoa đào, tết, mùa xuân, blossom, new year"),
    "scooter": ("Scooter", 2, "xe máy, xe, chạy xe, motorbike, scooter"),
    "suitcase": ("Suitcase", 2, "du lịch, vali, chuyến đi, travel, trip"),
    "globe": ("Globe", 2, "thế giới, tiếng anh, ngoại ngữ, quốc tế, world, english, language"),
    "sun": ("Sun", 1, "nắng, buổi sáng, mỗi sáng, sáng sớm, mùa hè, sunny, summer, morning"),
    "umbrella": ("Umbrella", 2, "mưa, trời mưa, rain, umbrella"),
}
# Phrases that contain one of the words above but mean something else
IGNORE = """ví dụ, đất nước, nước mình, nước ta, nhà nước, nước ngoài, cả nước, hợp đồng, hội đồng, đồng ý, đồng nghiệp, cộng đồng, đồng hành, hoạt động, đồng thời, giá trị, đánh giá,
quan điểm, bây giờ, bao giờ, giờ đây, ảnh hưởng, sáng tạo, sáng suốt, yêu cầu, khóa học, chính sách, tập trung, tập quán, học tập, bài tập, mặc dù, mặc cả, mặc kệ, tối đa, tối thiểu, tối ưu,
tối giản, thi thoảng, bao lâu nay, lâu đời, tìm thấy nhau, cảm giác, tăng cường, gia tăng, lịch sử, tháng ngày, tim đen, thẻ bài, nhà hàng, đồng phục, đồng hồ, giá như, giá mà, vay mượn ý, in time, at a time"""
HOME_OF = {"fox": "office", "raccoon": "home", "cat": "studio", "rabbit": "classroom", "buffalo": "village", "tiger": "gym", "leopard": "wardrobe"}


def token(word: str) -> str:
    if re.sub(r"\W", "", word) in ("ai", "Ai"):
        return "ai?"                     # Vietnamese "who", not AI
    return "".join(re.findall(r"\w+", unicodedata.normalize("NFC", word).lower()))


def _phrases(text):
    return [tuple(token(w) if w != "ai" else "ai" for w in p.split()) for p in text.replace("\n", " ").split(",") if p.strip()]


# Things that take the colour the words give them: "khăn lụa màu cam", "a red dress"
DYED = {"scarf": "khăn|scarf", "dress": "váy|đầm|dress", "ao_dai": "áo dài", "handbag": "túi xách|túi|handbag|bag"}
SHADES = {"green": "xanh lá|xanh lục|xanh rêu|green", "navy": "xanh đen|xanh than|xanh navy|navy", "teal": "xanh ngọc|teal", "blue": "xanh dương|xanh lam|xanh biển|xanh|blue", "red": "đỏ|red",
          "orange": "cam|orange", "yellow": "vàng|yellow", "purple": "tím|purple", "pink": "hồng|pink", "grey": "xám|ghi|grey|gray", "white": "trắng|white"}


def scarf_worn(text: str) -> bool:
    """Do the words put a scarf round somebody's neck, or only name it?"""
    return bool(re.search(r"\b(?:quàng|choàng|đeo|vẫn)\b[^.!?]*\bkhăn\b|\bkhăn\b[^.!?]*(?:\bcổ\b|\bvẫn\b)|\b(?:wears?|wearing|wore)\b[^.!?]*\bscarf\b", unicodedata.normalize("NFC", text).lower()))


def dyes(text: str) -> dict[str, str]:
    """The colour that the words give to each thing."""
    text, out = unicodedata.normalize("NFC", text).lower(), {}
    shade = "|".join(w for v in SHADES.values() for w in v.split("|"))
    named = {w: k for k, v in SHADES.items() for w in v.split("|")}
    for name, nouns in DYED.items():
        after = re.search(rf"\b(?:{nouns})\b(?: (?!và\b|với\b|cùng\b|có\b)\w+){{0,2}}? (?P<c>{shade})\b", text)
        before = re.search(rf"\b(?P<c>red|orange|yellow|green|teal|blue|navy|purple|pink|gr[ae]y|white)(?: \w+)? (?:{nouns})\b", text)
        if m := after or before:
            out[name] = named[m["c"]]
    return out


@lru_cache(maxsize=None)
def _table(kind):
    rows = {"place": [(k, v[1]) for k, v in PLACES.items()], "object": [(k, v[2]) for k, v in OBJECTS.items()], "time": [("night", NIGHT), ("day", DAY)]}[kind]
    out: dict[tuple, str | None] = {}
    for name, text in rows:
        for p in _phrases(text):
            out.setdefault(p, name)
    out.update({p: None for p in _phrases(IGNORE)})
    return out


def scan(words: list[str], kind: str) -> list[tuple[int, int, str]]:
    """[(first word, number of words, id)]. At each point the longest known phrase wins."""
    t, table = [token(w) for w in words], _table(kind)
    out, i = [], 0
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


def find_place(words: list[str], now: str = "") -> str:
    """The place these words call for, or nothing. Longer phrases count more; the present place wins a tie."""
    score: dict[str, float] = {}
    for _, n, name in scan(words, "place"):
        score[name] = score.get(name, 0) + n
    if now in score:
        score[now] += 0.5
    return max(score, key=score.get) if score else ""


def turning_point(words: list[str], least: int = 3) -> int | None:
    """The word where a sentence turns ("..., but", "..., then"): after the comma nearest to its middle."""
    cuts = [i + 1 for i, w in enumerate(words[:-1]) if w[-1:] in ",;:.!?…–" and i + 1 >= least and len(words) - i - 1 >= least]
    return min(cuts, key=lambda i: abs(i - len(words) / 2)) if cuts else None


def find_time(words: list[str]) -> str:
    found = scan(words, "time")
    return found[-1][2] if found else ""


@dataclass
class Shot:
    start: float
    place: str
    night: bool


def shots(scenes: list[dict], character: str, shortest: float = 1.8) -> list[Shot]:
    """The places of the whole video. A scene without a chosen place follows its sentences, and stays where it was when they name none.

    Each scene: start, end, words [(word, start, end)], place ("" for automatic), time ("" for automatic).
    """
    everything = [find_place([w[0] for w in s["words"]]) for s in scenes[:-1] or scenes]
    place = next((p for p in everything if p), HOME_OF.get(character, "office"))
    night, out = False, []
    for k, s in enumerate(scenes):
        parts, now = [], []
        for w in s["words"]:
            now.append(w)
            if w[0].rstrip("\"'”’)")[-1:] in ".!?…":
                parts.append(now); now = []
        parts += [now] if now else []
        last = k == len(scenes) - 1 and k > 0             # the closing line invites people to follow; it is not a place
        for i, part in enumerate(parts or [[]]):
            said = [w[0] for w in part]
            if s["place"]:
                place = s["place"]
            elif not last:
                place = find_place(said, place) or place
            if s["time"]:
                night = s["time"] == "night"
            elif not last:
                night = {"night": True, "day": False}.get(find_time(said), night)
            start = s["start"] if i == 0 or not part else part[0][1] - 0.12
            if out and i and (start - out[-1].start < shortest or s["end"] - start < shortest / 2):
                continue                                  # too short to look at
            out.append(Shot(start, place, night))
    return out


@dataclass
class Moment:
    start: float
    end: float
    name: str
    label: str
    strong: bool               # a real thing, good enough to fill the screen


def moments(words: list[tuple], end: float, prop: str, start: float = 0.0, apart: float = 1.6, longest: float = 3.4,
            seen: frozenset = frozenset()) -> list[Moment]:
    """When things appear in one scene: at the word that names them. Things already seen in the video give way to new ones."""
    found = [(i, n, o) for i, n, o in scan([w[0] for w in words], "object")]
    label = lambda i, n: re.sub(r"^\W+|\W+$", "", " ".join(w[0] for w in words[i:i + n]))
    if prop == "none":
        return []
    if prop != "auto":
        hit = next(((i, n) for i, n, o in found if o == prop), None)
        at = words[hit[0]][1] - 0.1 if hit else start + 0.18
        return [Moment(at, end, prop, label(*hit) if hit else "", OBJECTS[prop][1] == 2)]
    picked = []
    for i, n, o in sorted(found, key=lambda q: (q[2] in seen, -OBJECTS[q[2]][1], -q[1], q[0])):
        at = max(min(words[i][1] - 0.1, end - 1.8), start + 0.2)     # named at the very end: a little early, so there is time to look
        if end - at > 0.9 and all(abs(at - p.start) >= apart and o != p.name for p in picked):
            picked.append(Moment(at, end, o, label(i, n), OBJECTS[o][1] == 2))
    picked.sort(key=lambda m: m.start)
    for a, b in zip(picked, picked[1:] + [None]):
        a.end = min(a.start + longest, b.start if b else end)
        if b and b.start - a.end < 1.0 or not b and end - a.end < 1.0:
            a.end = b.start if b else end                 # no short gaps
    return picked


def place_file(name: str, night: bool = False) -> Path | None:
    for f in ([PLACE_FILES / f"{name}_night.webp"] if night else []) + [PLACE_FILES / f"{name}.webp"]:
        if f.exists():
            return f
    return None


def object_file(name: str) -> Path:
    return OBJECT_FILES / f"prop_{name}.webp"
