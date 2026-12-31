"""People who act out the story: who they are, what they do, and how they are drawn."""

import itertools

import numpy as np
import pytest

from app import actors, director
from app.schemas import Act, Beat, Brief, Role, Visual


def staged(story, skip=()):
    from app.writer import sentences
    b = Brief(hook="x", cta="Hết", beats=[Beat(on_screen="x", voiceover=s) for s in sentences(story)] + [Beat(on_screen="Hết", voiceover="Theo dõi nhé!")])
    director.stage(b, story, set(skip))
    return b


# ------------------------------------------------------------------ reading the story

@pytest.mark.parametrize("words, people", [
    ("Quán cà phê của Minh rất đông", [("Minh", "man")]), ("Chị Lan gặp bé Nam", [("Lan", "woman"), ("Nam", "boy")]), ("Hồi nhỏ, theo ông bà ra ruộng", [("ông", "grandpa"), ("bà", "grandma")]),
    ("Trống đồng Đông Sơn ở Hà Nội và Hội An", []), ("Buổi tối tô son và học tiếng Anh", []), ("Cô giáo hỏi học sinh", [("cô giáo", "aunt"), ("học sinh", "boy")]), ("Bác sĩ khuyên bà cụ", [("bác sĩ", "uncle"), ("bà cụ", "grandma")])])
def test_people_are_found(words, people):
    assert [(n, k) for n, k, _ in director.mentions(words.split())] == people


def test_the_same_person_keeps_one_look():
    b = staged("Anh Hùng mua giày. Mỗi sáng anh đi bộ. Anh tập tạ.")
    assert [r.name for r in b.cast] == ["Hùng"] and all(x.visual.actors[0].who == "Hùng" for x in b.beats[:-1])
    assert [x.visual.actors[0].action for x in b.beats[:-1]] == ["carry", "walk", "exercise"]


def test_people_change_when_the_sentence_turns():
    v = staged("Quán của Minh đông khách ngày đầu, rồi vắng dần.").beats[0].visual
    assert (v.actors[0].action, v.actors[0].feeling) == ("cheer", "joy") and (v.then[0].action, v.then[0].feeling) == ("tired", "sad")


def test_people_walk_together_the_same_way():
    from app.presenter import marks
    v = staged("Hồi nhỏ, tôi theo ông bà ra ruộng lúa.").beats[0].visual
    assert [a.action for a in v.actors] == ["walk", "walk"] and [way for _, way in marks(v.actors)[2]] == [1, 1]


def test_the_presenter_keeps_the_lesson_and_the_goodbye():
    b = staged("Minh hỏi khách hàng. Trước khi giảm giá, bạn hãy hỏi khách.")
    assert len(b.beats[0].visual.actors) == 2 and not b.beats[1].visual.actors and not b.beats[2].visual.actors


def test_a_story_without_people_has_no_actors():
    b = staged("Mật khẩu ngắn rất dễ đoán. Mật khẩu dài an toàn hơn.")
    assert not b.cast and not any(x.visual.actors for x in b.beats)


def test_repair_makes_any_scene_possible():
    b = Brief(hook="x", cta="x", cast=[Role(name="A", look="dragon"), Role(name="B")], beats=[
        Beat(on_screen="x", voiceover="x", visual=Visual(place="bedroom", actors=[Act(who="A", action="sleep"), Act(who="B", action="talk")])),
        Beat(on_screen="x", voiceover="x", visual=Visual(actors=[Act(who="Nobody"), Act(who="b", action="fly", holds="spaceship")]))])
    director.repair(b)
    assert b.cast[0].look == "man" and [a.who for a in b.beats[0].visual.actors] == ["A"]
    assert [(a.who, a.action, a.holds) for a in b.beats[1].visual.actors] == [("b", "stand", "")]


def test_nobody_holds_the_sun():
    b = Brief(hook="x", cta="x", cast=[Role(name="ông", look="grandpa", outfit="farmer")], beats=[Beat(on_screen="x", voiceover="x", visual=Visual(actors=[Act(who="ông", action="point", holds=h)])) for h in ("sun", "conical_hat", "umbrella")])
    director.repair(b)
    assert [x.visual.actors[0].holds for x in b.beats] == ["", "", "umbrella"]


# ------------------------------------------------------------------ drawing

def test_all_pictures_are_there():
    assert actors.ready()
    for k, look in actors.LOOKS.items():
        names = {f"eyes_{f[0]}" for f in actors.FEELINGS.values()} | {f"mouth_{m}" for f in actors.FEELINGS.values() for m in (f[1], *f[2])} | {f"torso_{o}" for o in (("casual", "school") if look.child else ("casual", "apron", "office", "farmer", "doctor"))}
        assert not [n for n in names if not (actors.FILES / k / f"{n}.webp").exists()]


@pytest.mark.parametrize("action", actors.ACTIONS)
def test_every_action_is_drawn_and_moves_smoothly(action):
    from app.scenery import thing
    who, frames = actors.Actor("woman", "casual", "red"), []
    base = np.array([[200, 0, 230], [0, -200, 440], [0, 0, 1.0]])
    held = thing(actors.NEEDS_THING.get(action, "coffee"))
    for t in (3.0, 3.0 + 1 / 30):
        f = np.full((480, 460, 3), 210, np.uint8)
        who.draw(f, base, action, "neutral", t, t, thing=held)
        frames.append(f.astype(int))
    assert (frames[0] != 210).any(-1).mean() > 0.05
    steps = [actors.pose(action, 2 + k / 30, 2 + k / 30) for k in range(150)]
    for a, b in itertools.pairwise(steps):                                                      # no hand, hip, or foot ever jumps
        assert max(abs(np.subtract(p, q)).max() for p, q in ((a.near, b.near), (a.far, b.far), (a.near_foot[:2], b.near_foot[:2]), ((a.hip, a.x, a.y), (b.hip, b.x, b.y)))) < (0.09 if action in ("jog", "jump") else 0.06)


def test_people_can_leave_the_picture():
    f = np.zeros((100, 100, 3), np.uint8)
    actors.Actor("boy", "school").draw(f, np.array([[200, 0, 2000], [0, -200, 90], [0, 0, 1.0]]), "walk", "joy", 1, 1)
    assert not f.any()


def test_clothes_take_the_colour_of_the_role():
    red, blue = (actors.part("man", "torso_casual", actors.COLOURS[c]).a.reshape(-1, 4) for c in ("red", "blue"))
    r, b = red[red[:, 3] == 255].mean(0), blue[blue[:, 3] == 255].mean(0)
    assert r[0] > r[2] + 40 and b[2] > b[0] + 40
