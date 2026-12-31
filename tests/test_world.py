import numpy as np
import pytest

from app import presenter, world
from app.schemas import Beat, Brief, Visual
from app.world import HOME_OF, OBJECTS, PLACES, find_place, find_time, moments, scan, shots


def said(text, start=0.0, each=0.3):
    return [(w, start + i * each, start + i * each + 0.28) for i, w in enumerate(text.split())]


def scene(text, start=0.0, place="", time=""):
    words = said(text, start)
    return dict(start=start, end=words[-1][2] + 0.2, words=words, place=place, time=time)


def test_every_place_and_thing_has_its_picture():
    assert [p for p in PLACES for night in (False, True) if not (world.PLACE_FILES / f"{p}{'_night' if night else ''}.webp").exists()] == []
    assert [o for o in OBJECTS if not world.object_file(o).exists()] == []
    assert set(HOME_OF.values()) <= set(PLACES)


@pytest.mark.parametrize("text, place", [
    ("Quán cà phê của Minh rất đông", "cafe"), ("Sáng nào mẹ cũng đi chợ mua rau", "market"), ("Vua cho xây kinh thành ở Huế", "citadel"),
    ("Hà đứng trước tủ quần áo", "wardrobe"), ("Ông bà kể chuyện làng xưa", "village"), ("Đóng gói đơn hàng", "warehouse"), ("Every morning I walk in the park", "park"),
    ("Mặc dù vậy, ai cũng tập trung", ""), ("Đây là một ví dụ", "")])
def test_places_follow_the_words(text, place):
    assert find_place(text.split()) == place


@pytest.mark.parametrize("text, things", [
    ("Đi làm thì thêm khăn lụa, đi chơi thì đeo hoa tai", ["scarf", "earrings"]), ("Ví dụ, đất nước mình có hợp đồng", []), ("Ai cũng khen", []), ("AI trả lời", ["robot", "speech"]),
    ("Buổi tối tô son", ["lipstick"]), ("Nhà hàng tối giản", []), ("Lịch sử trống đồng", ["drum"])])
def test_things_are_recognised_as_whole_phrases(text, things):
    assert [o for _, _, o in scan(text.split(), "object")] == things


def test_evening_and_morning():
    assert find_time("Tối đó Nam đổi mật khẩu".split()) == "night"
    assert find_time("Sáng hôm sau".split()) == "day"
    assert find_time("Tối đa ba món".split()) == ""


def test_the_camera_moves_with_the_story_and_stays_when_nothing_changes():
    text = "Đi làm thì thêm khăn lụa cho sang. Đi chơi phố thì đeo hoa tai to. Buổi tối thì tô son đậm hơn. Ai cũng khen đẹp lắm luôn."
    s = [scene(text), scene("Theo dõi để học kinh doanh ở cửa hàng nhé!", 12)]
    got = [(q.place, q.night) for q in shots(s, "leopard")]
    assert got == [("office", False), ("street", False), ("street", True), ("street", True), ("street", True)]       # the closing line changes nothing
    assert [q.place for q in shots([scene("Không có gì cả.")], "tiger")] == ["gym"]
    chosen = shots([scene("Đi chợ mua rau. Rồi về nhà nấu cơm.", place="beach", time="night")], "fox")
    assert {(q.place, q.night) for q in chosen} == {("beach", True)}


def test_things_appear_when_they_are_named():
    words = said("Hôm nay Hà chọn khăn lụa đỏ rồi mới lấy túi xách")
    m = moments(words, 5.0, "auto")
    assert [x.name for x in m] == ["scarf", "handbag"] and [x.label for x in m] == ["khăn lụa", "túi xách"]
    assert abs(m[0].start - (words[4][1] - 0.1)) < 1e-6 and m[0].end <= m[1].start and m[-1].end == 5.0
    assert moments(words, 5.0, "none") == []
    one = moments(words, 5.0, "handbag")
    assert [x.name for x in one] == ["handbag"] and one[0].start > 2
    assert moments(words, 5.0, "piggy", 1.0)[0].start == pytest.approx(1.18)                # not named: shown from the start


def test_a_thing_named_last_still_gets_time():
    m = moments(said("Đi làm thì Hà quàng thêm một chiếc khăn lụa"), 3.2, "auto")
    assert [x.name for x in m] == ["scarf"] and m[0].end - m[0].start == pytest.approx(1.8)


def test_new_things_come_before_repeated_ones():
    words = said("Trước khi giảm giá hãy hỏi khách một câu")
    assert moments(words, 3.0, "auto")[0].name == "megaphone"
    assert "speech" in [m.name for m in moments(words, 3.0, "auto", seen=frozenset({"megaphone", "customer"}))]
    m = [world.Moment(t, t + 3, "scarf", "khăn", True) for t in (3, 15)]
    assert len(presenter.close_ups([[m[0]], [m[1]]], [False, False])) == (1 if presenter.thing("scarf") is not None else 0)


def test_crowded_sentences_do_not_flicker():
    m = moments(said("Phở bún cơm rau nước cà phê bánh mì trà sữa váy giày gương sách"), 6.0, "auto")
    assert all(b.start - a.start >= 1.6 for a, b in zip(m, m[1:]))


def test_unknown_choices_fall_back():
    v = Visual(pose="x", prop="x", place="moonbase").sanitized()
    assert (v.pose, v.prop, v.place) == ("idle", "none", "")


@pytest.mark.skipif(not presenter.available(), reason="Fox picture library not present")
def test_the_picture_shows_the_place_the_thing_and_the_close_up(tmp_path):
    talk = "Minh mở quán cà phê nhỏ ở góc phố và rất đông khách. Sau đó Minh mua một chiếc xe máy để đi giao hàng cho khách mỗi ngày."
    beats = [Beat(on_screen="Quán của Minh", voiceover=talk, visual=Visual(prop="auto")), Beat(on_screen="Hết", voiceover="Hẹn gặp lại nhé!", visual=Visual())]
    br = Brief(hook="h", cta="c", beats=beats)
    p = presenter.plan(br, "vi", tmp_path, 16, False, None)
    draw, times = presenter.film(br, *p), p[1]
    first = moments(p[0][0]["words"], p[0][0]["end"], "auto")
    closer = presenter.close_ups([first, []], [False, False])
    assert closer and all(c[0] >= 2.4 for c in closer)
    at = lambda t: np.asarray(draw(int(np.argmin(abs(times - t)))), float)
    normal, big = at(closer[0][0] - 0.3), at(closer[0][0] + 0.8)
    assert np.abs(normal - big)[500:1300].mean() > 20
    # Following frames never jump unless the picture cuts to a close-up
    a, b = at(1.0), at(1.0 + 1 / 30)
    assert np.abs(a - b).mean() < 4
    # Without a place picture there is still a background
    assert at(0.5).shape == (1920, 1080, 3) and at(0.5)[600:900, :60].std() > 1
