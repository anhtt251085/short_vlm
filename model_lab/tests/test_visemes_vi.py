import pytest

from modellab.visemes_vi import split_syllable, syllable, to_units


@pytest.mark.parametrize("word, parts", [
    ("nghiệp", ("ngh", "iê", "p")), ("gì", ("gi", "i", "")), ("giờ", ("gi", "ơ", "")), ("giết", ("gi", "iê", "t")),
    ("quyết", ("qu", "yê", "t")), ("khuyên", ("kh", "uyê", "n")), ("ông", ("", "ô", "ng")), ("người", ("ng", "ươi", "")),
    ("doanh", ("d", "oa", "nh")), ("thuế", ("th", "uê", "")), ("mua", ("m", "ua", "")), ("yêu", ("", "yêu", "")),
    ("quốc", ("qu", "ô", "c")), ("Đặng", ("đ", "ă", "ng")), ("xoáy", ("x", "oay", "")),
])
def test_split(word, parts):
    assert split_syllable(word) == parts


def test_not_vietnamese():
    assert split_syllable("marketing") is None and split_syllable("online") is None


@pytest.mark.parametrize("word, first, last", [
    ("bán", "MBP", "slight"), ("phim", "FV", "MBP"), ("vốn", "FV", "slight"), ("học", "O", "MBP"), ("sau", "slight", "U"), ("ai", "A", "E"),
])
def test_shapes(word, first, last):
    s = [x for x, _ in syllable(word).shapes]
    assert s[0] == first and s[-1] == last


def test_every_word_of_common_text_is_read():
    text = ("Chào các bạn, mình là Cáo. Hôm nay chúng ta học cách quản lý dòng tiền, tiết kiệm chi phí, và giữ chân khách hàng. "
            "Người mới khởi nghiệp thường quên ghi lại những khoản nhỏ. Hãy thử xoay vòng vốn nhanh hơn, nghe khách hàng nhiều hơn, "
            "rồi quyết định giá bán. Thuế, lương, quảng cáo đều cần kế hoạch rõ ràng. Chúc bạn luôn khuyến khích đội nhóm và yêu nghề!")
    for w in text.replace(",", " ").replace(".", " ").replace("!", " ").split():
        assert split_syllable(w), w


def test_numbers_pauses_and_foreign_words():
    u = to_units("Giảm 20% chi phí marketing. Bắt đầu nhé!")
    words = [x.text for x in u if x.text]
    assert words[:5] == ["Giảm", "hai", "mươi", "phần", "trăm"]
    assert "".join(words[7:10]) == "marketing"          # one unit per vowel group
    assert u[0].text == "" == u[-1].text
    assert all(bool(a.text) != bool(b.text) for a, b in zip(u, u[1:]))      # syllable, pause, syllable, ...
    assert [x.pause for x in u].count(1.0) == 3
