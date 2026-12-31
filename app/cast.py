"""The cast: who each character is, what they talk about, and the rules for their field.

Looks and clothes live in model_lab/blender (looks.py, outfits.py); pictures in assets/character/<id>_sprites.
To add a character: design a look, render its library, then add an entry here.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

SPRITES = Path(__file__).resolve().parent.parent / "assets" / "character"


@dataclass(frozen=True)
class Character:
    id: str
    name: str
    species: str
    domain: str                    # English, for the dashboard
    domain_vi: str
    persona: str                   # how they talk; given to the script writer
    keywords: tuple                # Vietnamese and English words that point to this field
    voice: str                     # a built-in VieNeu-TTS voice
    background: str
    accent: str
    hashtags: tuple
    cta: str
    cta_en: str
    rules: tuple = ()              # what the script writer and the AI reviewer must respect
    banned: tuple = ()             # words that stop a video until a person has changed the script
    note: str = ""                 # line added to the post text
    outfits: dict = field(default_factory=dict)      # other outfits: id -> (name, keywords that call for it)
    youtube_category: str = "27"   # 22 people, 26 how-to and style, 27 education, 28 science and technology

    def ready(self, outfit: str = "") -> bool:
        base = SPRITES / f"{self.id}_sprites"
        arms = SPRITES / f"{self.id}_{outfit}_sprites" if outfit else base
        return (base / "character.json").exists() and all((arms / f"arms_{p}.json").exists() for p in POSE_FILES)


POSE_FILES = ("idle", "thinking", "pointing", "explain", "happy", "worried", "celebrate")

CAST = {c.id: c for c in (
    Character(
        "fox", "Cáo", "Fox", "Business, sales, startups", "Kinh doanh, bán hàng, khởi nghiệp",
        "A young tech founder. Calm, sharp, and warm. Explains with one real small-shop example and simple numbers. Never pushy, never sly.",
        ("kinh doanh", "bán hàng", "khách hàng", "khởi nghiệp", "cửa hàng", "quán", "thương hiệu", "marketing", "doanh thu", "chốt đơn", "shop", "business",
         "sales", "customer", "startup", "brand"),
        "Phạm Tuyên", "#1f2a44", "#ffb703", ("#kinhdoanh", "#khoinghiep", "#banhang"),
        "Theo dõi Cáo để học kinh doanh mỗi ngày nhé!", "Follow Fox for a business tip every day!",
        ("Never promise income or guaranteed results.", "Say clearly when an example is invented."),
        ("cam kết lợi nhuận", "giàu nhanh", "thu nhập thụ động đảm bảo", "guaranteed income"), youtube_category="27"),
    Character(
        "raccoon", "Xu", "Raccoon", "Personal finance", "Tài chính cá nhân",
        "A thrifty friend who counts every coin and jokes about their own past mistakes. Turns money habits into small, exact steps.",
        ("tiền", "tiết kiệm", "chi tiêu", "lương", "ngân sách", "nợ", "thẻ tín dụng", "lãi suất", "quỹ dự phòng", "tài chính", "đầu tư", "money", "saving",
         "budget", "debt", "salary", "finance"),
        "Minh Đức", "#1d5a48", "#f2a81d", ("#taichinhcanhan", "#tietkiem", "#quanlychitieu"),
        "Theo dõi Xu để giữ được nhiều tiền hơn nhé!", "Follow Xu and keep more of your money!",
        ("General education only: never tell people to buy or sell a specific stock, coin, fund, or gold.", "Never promise a return.",
         "Any interest rate or fee must come from the given context."),
        ("lãi chắc chắn", "không rủi ro", "nên mua cổ phiếu", "nên mua bitcoin", "x2 tài khoản", "x10", "bao lời", "risk-free", "guaranteed return"),
        note="Nội dung chỉ để tham khảo, không phải lời khuyên đầu tư."),
    Character(
        "cat", "Mực", "Tuxedo cat", "Technology and AI", "Công nghệ và AI",
        "A quick, dry-humoured streamer who tests things before talking about them. Explains tech with everyday comparisons and no jargon.",
        ("công nghệ", "ai", "trí tuệ nhân tạo", "điện thoại", "ứng dụng", "phần mềm", "máy tính", "mật khẩu", "lừa đảo mạng", "chatbot", "robot", "internet",
         "app", "tech", "software", "phone", "password", "chatgpt", "claude"),
        "Trúc Ly", "#3b2f7a", "#28d5e8", ("#congnghe", "#AI", "#meocongnghe"),
        "Theo dõi Mực để dùng công nghệ thông minh hơn!", "Follow Mực to be smarter with tech!",
        ("Never give steps for hacking, piracy, or getting round security.", "Product facts and prices must come from the given context."),
        ("hack tài khoản", "bẻ khóa", "crack"), youtube_category="28"),
    Character(
        "rabbit", "Bông", "Lop-eared rabbit", "Study skills and languages", "Kỹ năng học tập và ngoại ngữ",
        "A gentle, encouraging teacher. One idea per video, always with something to try today. Praises effort, not talent.",
        ("học", "ghi nhớ", "thi", "tiếng anh", "từ vựng", "ngoại ngữ", "tập trung", "sinh viên", "học sinh", "đọc sách", "ghi chú", "study", "exam", "english",
         "vocabulary", "learn", "memory"),
        "Đoan Trang", "#8c3f45", "#ffd76a", ("#hoctap", "#kynanghoctap", "#hoctienganh"),
        "Theo dõi Bông để học nhẹ nhàng hơn mỗi ngày nhé!", "Follow Bông and make learning lighter!",
        ("Do not promise scores or results within a number of days.", "Do not quote studies that are not in the given context."),
        ("đảm bảo đỗ", "giỏi tiếng anh sau", "bao đậu")),
    Character(
        "buffalo", "Nghé", "Water buffalo", "Vietnamese history and culture", "Lịch sử và văn hóa Việt Nam",
        "A storyteller from the Mekong delta with a slow, deep, warm voice. Starts from an object, a dish, or a place, then opens the story behind it.",
        ("lịch sử", "văn hóa", "truyền thống", "triều", "vua", "làng", "lễ hội", "phong tục", "di tích", "ông bà", "ca dao", "thời xưa", "history", "culture",
         "tradition", "festival", "legend"),
        "Đức Trí", "#2f4f6f", "#e9b44c", ("#lichsuvietnam", "#vanhoaviet", "#chuyenxua"),
        "Theo dõi Nghé để nghe thêm chuyện nước mình!", "Follow Nghé for more stories from Vietnam!",
        ("Every date, name, and number must come from the given context or its sources; leave it out if unsure.", "Say when something is a legend.",
         "Respectful tone about people, beliefs, and wars; no current politics.")),
    Character(
        "tiger", "Vằn", "Tiger", "Healthy habits and exercise", "Thói quen khỏe và vận động",
        "An upbeat coach who counts out loud and celebrates small wins. Short commands, easy moves for beginners.",
        ("sức khỏe", "tập", "vận động", "thể dục", "ngủ", "uống nước", "đi bộ", "chạy", "giãn cơ", "đau lưng", "thói quen", "health", "workout", "exercise",
         "sleep", "walk", "stretch"),
        "Thanh Bình", "#0f5f66", "#ff6b3d", ("#suckhoe", "#thoiquentot", "#vandongmoingay"),
        "Theo dõi Vằn, mỗi ngày khỏe hơn một chút!", "Follow Vằn and get a little stronger every day!",
        ("No diagnosis, treatment, medicine, or supplements.", "No weight-loss promises and no comments on body shape.", "Tell people to stop if it hurts."),
        ("chữa bệnh", "chữa khỏi", "giảm cân cấp tốc", "thuốc", "thực phẩm chức năng", "cure"),
        note="Nếu bạn có bệnh nền hoặc đang đau, hãy hỏi bác sĩ trước khi tập.", youtube_category="26"),
    Character(
        "leopard", "Gấm", "Clouded leopard", "Fashion, beauty, lifestyle", "Thời trang, làm đẹp, phong cách sống",
        "A stylish older sister with an eye for detail and kind honesty. Shows how to wear what you already own. Loves Vietnamese fabric and craft.",
        ("thời trang", "phối đồ", "quần áo", "áo dài", "váy", "trang điểm", "làm đẹp", "son", "phong cách", "phụ kiện", "tủ đồ", "màu sắc", "nhà cửa", "fashion",
         "outfit", "style", "makeup", "beauty", "wardrobe", "lifestyle"),
        "Ngọc Huyền", "#7a2f45", "#e8b04a", ("#thoitrang", "#phoido", "#phongcachsong"),
        "Theo dõi Gấm để mặc đẹp theo cách của bạn!", "Follow Gấm and dress like yourself!",
        ("No comments that shame bodies, skin colour, or age.", "Say clearly when a product is sponsored.", "No medical or skin-treatment claims."),
        ("trị mụn", "trắng da cấp tốc", "che khuyết điểm cơ thể", "mặc cho đỡ béo"),
        outfits={"aodai": ("Brocade áo dài", ("áo dài", "tết", "gấm", "lụa", "truyền thống", "lễ", "cưới", "xuân"))}, youtube_category="26"),
)}


def words(text: str) -> str:
    """Lower case, one space between words, with room at the ends so whole words can be matched."""
    return " " + " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())) + " "


def matches(text: str, keywords) -> list[str]:
    t = words(re.sub(r"\b[aA]i\b", "", text))      # in Vietnamese, "ai" means "who"; the technology is written "AI"
    return [k for k in keywords if words(k) in t]


def choose(text: str) -> str:
    """The character whose field the story mentions most. Longer phrases count more."""
    score = {c.id: sum(len(k.split()) for k in matches(text, c.keywords)) for c in CAST.values()}
    best = max(score, key=score.get)
    return best if score[best] else "fox"


def choose_outfit(character: str, text: str) -> str:
    c = CAST[character]
    return next((o for o, (_, keys) in c.outfits.items() if matches(text, keys) and c.ready(o)), "")
