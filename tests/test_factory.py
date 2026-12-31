"""The production line from story to post. The platforms and the AI are stand-ins; nothing leaves this computer."""

import json
import os
import subprocess
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATA_DIR", str(Path(__file__).resolve().parent.parent / "data-test"))
for k in ("ANTHROPIC_API_KEY", "TLA_LLM_API_KEY"):              # tests never call the real AI
    os.environ.pop(k, None)

from app import factory, listen, llm, publish, review, store, writer  # noqa: E402
from app.cast import CAST, choose, choose_outfit, matches  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas import Brief, Check, Episode, EpisodeIn, Post  # noqa: E402

client = TestClient(app)
STORY = "Chị Lan mở quán cà phê nhỏ. Tháng đầu chị lo vì ít khách. Chị ghi lại món nào bán chạy mỗi ngày. Sau đó quán đông hơn và chị rất vui."


@pytest.fixture(autouse=True)
def clean(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "EPISODES", tmp_path)
    monkeypatch.setattr(publish, "FILE", tmp_path / "accounts" / "a.json")
    (tmp_path / "accounts").mkdir()
    for k in ("OWNER_PIN", "ALLOW_AI_APPROVAL", "TIKTOK_MODE", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY", "TLA_LLM_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(type(CAST["fox"]), "ready", lambda self, outfit="": True)
    monkeypatch.setattr(review, "check_voice", lambda ep, video: None)


@pytest.fixture
def quick(monkeypatch):
    """Film a plain test picture instead of a character."""
    def film(brief, title, lang, work, out, seconds, image, voice):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=navy:s=1080x1920:r=5:d=6", "-f", "lavfi", "-i", "anullsrc", "-shortest", "-preset", "ultrafast", str(out)],
                       check=True, stdin=subprocess.DEVNULL)
        return out, True
    monkeypatch.setattr(factory, "render_video", film)


def finished(**more) -> str:
    """An episode that has been filmed and checked."""
    eid = client.post("/api/episodes", json={"story": STORY, **more}).json()["id"]
    while factory.work_once():
        pass
    return eid


def connect(platform="youtube", character="", name="Kênh thử"):
    items = publish._read() + [dict(id=f"{platform}-1-{character or 'all'}", platform=platform, name=name, character=character, access="A", refresh="R", until=9e12)]
    publish._write(items)


# ------------------------------------------------------------------ the cast

@pytest.mark.parametrize("story, who", [
    ("Làm sao để khách hàng quay lại cửa hàng?", "fox"), ("Lương mười triệu mà tháng nào cũng hết, em lập ngân sách chi tiêu", "raccoon"),
    ("Đặt mật khẩu mạnh cho điện thoại và ứng dụng", "cat"), ("Cách ghi nhớ từ vựng tiếng Anh trước kỳ thi", "rabbit"),
    ("Truyền thống gói bánh chưng của làng và lịch sử thời xưa", "buffalo"), ("Đi bộ mười phút và giãn cơ cho đỡ đau lưng", "tiger"),
    ("Phối đồ đi làm với một chiếc áo dài và chút son", "leopard"), ("Xin chào mọi người", "fox")])
def test_the_story_finds_its_character(story, who):
    assert choose(story) == who


def test_words_are_matched_whole_and_outfit_follows_the_story():
    assert not matches("hai bài toán", ("ai", "bà"))
    assert not matches("Ai cũng khen, ai cũng thích", ("ai",)) and matches("Hỏi AI một câu", ("ai",))
    assert choose_outfit("leopard", "Mặc gì ngày Tết") == "aodai" and choose_outfit("leopard", "Phối đồ mùa đông") == ""


def test_every_character_is_complete():
    assert len({c.voice for c in CAST.values()}) == len(CAST) == 7
    for c in CAST.values():
        assert c.rules and c.keywords and len(c.hashtags) >= 3 and len(c.cta) <= 120
        Brief(hook="a", beats=[{"on_screen": "a"}], cta=c.cta, presenter=c.id, background=c.background, accent=c.accent)


# ------------------------------------------------------------------ writing

def test_without_ai_the_story_is_spoken_word_for_word():
    ep = Episode(id="0" * 12, story=STORY, character="fox", outfit="")
    writer.write(ep)
    assert " ".join(b.voiceover for b in ep.brief.beats[:-1]) == STORY
    assert ep.brief.beats[1].visual.pose == "worried" and ep.brief.beats[-1].voiceover == CAST["fox"].cta
    assert ep.brief_source == "template"


@pytest.mark.parametrize("story", ["Một câu rất dài " * 120, "Câu ngắn. " * 60, "Không có dấu chấm nào ở đây cả"])
def test_any_story_shape_fits_the_scenes(story):
    ep = Episode(id="0" * 12, story=story, character="cat", outfit="")
    writer.write(ep)
    assert 2 <= len(ep.brief.beats) <= 11 and all(len(b.on_screen) <= 60 for b in ep.brief.beats)
    if len(story) < 2000:
        assert " ".join(b.voiceover for b in ep.brief.beats[:-1]).split() == story.split()


def test_ai_writer_gets_the_persona_and_rules(monkeypatch):
    seen = {}

    def ask(system, text, schema, **_):
        seen.update(system=system, text=text)
        return dict(title="Quán của Lan", hook="Ít khách?", caption="Chuyện quán nhỏ", hashtags=["quán nhỏ", "#kinhdoanh"], claims_to_verify=["Quán đông hơn"],
                    cast=[dict(name="Lan", look="woman", outfit="apron", colour="teal")],
                    beats=[dict(on_screen="Ít khách", actors=[dict(who="Lan", action="worry", feeling="worried", holds="none"), dict(who="Somebody", action="talk", feeling="sad", holds="none")], then=[], voiceover="Lan lo vì ít khách.", pose="worried", prop="customer", place="cafe", time="night"), dict(on_screen="Theo dõi", actors=[dict(who="Lan", action="cheer", feeling="joy", holds="none")], then=[], voiceover="Theo dõi nhé!", pose="celebrate", prop="none", place="auto", time="auto")])
    monkeypatch.setattr(llm, "available", lambda: True)
    monkeypatch.setattr(llm, "ask", ask)
    ep = Episode(id="0" * 12, story=STORY, context="Vốn 50 triệu", character="raccoon", outfit="")
    writer.write(ep)
    assert ep.brief_source == "llm" and ep.verify == ["Quán đông hơn"] and ep.brief.hashtags == ["#quánnhỏ", "#kinhdoanh"]
    assert (ep.brief.beats[0].visual.place, ep.brief.beats[0].visual.time, ep.brief.beats[1].visual.place) == ("cafe", "night", "")
    assert [(a.who, a.action) for a in ep.brief.beats[0].visual.actors] == [("Lan", "worry")]          # nobody outside the cast
    assert not ep.brief.beats[1].visual.actors and ep.brief.cast[0].look == "woman"                    # the goodbye belongs to the presenter
    assert CAST["raccoon"].rules[0] in seen["system"] and "Vốn 50 triệu" in seen["text"]
    assert ep.brief.presenter == "raccoon" and ep.brief.background == CAST["raccoon"].background


# ------------------------------------------------------------------ the line

def test_story_to_approved_video(quick):
    eid = finished(created_by="agent-7")
    ep = client.get(f"/api/episodes/{eid}").json()
    assert ep["status"] == "review" and ep["character"] == "fox" and ep["has_video"]
    assert client.get(f"/api/episodes/{eid}/video").headers["content-type"] == "video/mp4"
    assert client.post(f"/api/episodes/{eid}/post", json={"platform": "youtube"}).status_code == 409       # not approved yet
    assert client.post(f"/api/episodes/{eid}/approve", json={"who": "owner"}).json()["status"] == "approved"
    assert "AI" in ep["post_text"] and "#kinhdoanh" in ep["post_text"]


def test_real_character_video_goes_through(monkeypatch):
    eid = finished(use_voice=False, target_seconds=10, story="Quán nhỏ vắng khách. Hãy hỏi khách vì sao họ quay lại.")
    ep = client.get(f"/api/episodes/{eid}").json()
    assert ep["status"] == "review", ep["error"]
    assert all(c["ok"] for c in ep["checks"]), ep["checks"]


def test_script_can_be_read_first_and_editing_removes_approval(quick):
    eid = finished(check_script_first=True)
    ep = client.get(f"/api/episodes/{eid}").json()
    assert ep["status"] == "script" and not ep["has_video"]
    client.post(f"/api/episodes/{eid}/film", json={})
    factory.work_once()
    client.post(f"/api/episodes/{eid}/approve", json={})
    brief = {**ep["brief"], "hook": "Mới"}
    ep = client.put(f"/api/episodes/{eid}/script", json={"brief": brief}).json()
    assert ep["status"] == "script" and not ep["has_video"] and not ep["reviewed_by"]
    assert client.post(f"/api/episodes/{eid}/approve", json={}).status_code == 409


def test_field_rules_stop_the_line_before_filming():
    eid = finished(character="raccoon", story="Bạn nên mua bitcoin ngay hôm nay. Khoản này bao lời.")
    ep = client.get(f"/api/episodes/{eid}").json()
    assert ep["status"] == "script"
    bad = next(c for c in ep["checks"] if c["name"] == "Field rules")
    assert not bad["ok"] and "bitcoin" in bad["detail"]


def test_a_failure_is_shown_and_can_be_tried_again(monkeypatch, quick):
    good = factory.render_video
    monkeypatch.setattr(factory, "render_video", lambda *a: (_ for _ in ()).throw(RuntimeError("ffmpeg failed")))
    eid = finished()
    assert client.get(f"/api/episodes/{eid}").json()["error"] == "ffmpeg failed"
    monkeypatch.setattr(factory, "render_video", good)
    client.post(f"/api/episodes/{eid}/film", json={})
    factory.work_once()
    assert store.get(eid).status == "review"


def test_restart_films_again_but_never_posts_twice(quick):
    eid = finished()
    store.change(eid, lambda e: setattr(e, "posts", [Post(platform="youtube", status="sending")]))
    other = client.post("/api/episodes", json={"story": STORY}).json()["id"]
    store.change(other, lambda e: setattr(e, "status", "rendering"))
    factory.recover()
    assert store.get(eid).posts[0].status == "unknown" and store.get(other).status == "queued"


def test_batch_and_bad_input():
    assert len(client.post("/api/episodes/batch", json=[{"story": STORY}] * 3).json()) == 3
    assert client.post("/api/episodes", json={"story": STORY, "character": "wolf"}).status_code == 422
    assert client.post("/api/episodes", json={"story": STORY, "character": "fox", "outfit": "aodai"}).status_code == 422
    assert client.get("/api/episodes/..%2Fx").status_code == 404 and client.get("/api/episodes/zzz").status_code == 404


# ------------------------------------------------------------------ the AI corrects its own work

@pytest.fixture
def ai(monkeypatch, quick):
    """An AI that writes a script, and a reviewer whose answers are given by the test."""
    log = dict(notes=[], verdicts=[], added=[], voice="Lan lo vì ít khách.")

    def ask(system, text, schema, **_):
        if "approve" in schema["properties"]:
            return log["verdicts"].pop(0)
        if "added" in schema["properties"]:
            return dict(added=log["added"].pop(0) if log["added"] else [])
        log["notes"].append(text.split("note from the reviewer: ")[-1] if "note from the reviewer" in text else "")
        beat = lambda t, a: dict(on_screen="Quán của Lan", voiceover=t, pose="idle", prop="auto", place="cafe", time="auto", actors=a, then=[])
        return dict(title="Quán của Lan", hook="Ít khách?", caption="Chuyện quán", hashtags=["#kinhdoanh"], claims_to_verify=[], cast=[dict(name="Lan", look="woman", outfit="apron", colour="teal")],
                    beats=[beat(log["voice"], [dict(who="Lan", action="worry", feeling="worried", holds="none")]), beat("Theo dõi nhé!", [])])
    monkeypatch.setattr(llm, "available", lambda: True)
    monkeypatch.setattr(llm, "ask", ask)
    return log


GOOD, BAD = dict(approve=True, problems=[], summary="Fine", fix=""), dict(approve=False, problems=["Lan smiles while she worries"], summary="", fix="Lan should look worried")


def test_story_and_context_are_enough(ai):
    ai["verdicts"] = [GOOD]
    eid = client.post("/api/episodes", json={"story": STORY, "context": "Quán ở Huế"}).json()["id"]
    while factory.work_once():
        pass
    ep = store.get(eid)
    assert ep.status == "review" and ep.has_video and ep.brief_source == "llm" and ep.fixes == 0 and ep.brief.cast[0].name == "Lan"


def test_the_ai_corrects_its_video_before_anyone_sees_it(ai):
    ai["verdicts"] = [BAD, GOOD]
    ep = store.get(finished())
    assert ai["notes"] == ["", "Lan should look worried"] and ep.fixes == 1 and ep.status == "review"
    assert next(c for c in ep.checks if c.name == "AI reviewer").ok


def test_made_up_facts_are_taken_out_before_filming(ai):
    ai["verdicts"], ai["added"] = [GOOD], [[dict(words="Lan lo vì ít khách", why="not said")], [dict(words="words that nobody says", why="")]]
    ep = store.get(finished())
    assert len(ai["notes"]) == 2 and "Lan lo vì ít khách" in ai["notes"][1] and ep.status == "review"
    assert next(c for c in ep.checks if c.name == review.FACTS).ok and not ep.fixes


def test_ai_never_approves_a_script_with_made_up_facts(ai, monkeypatch):
    monkeypatch.setenv("ALLOW_AI_APPROVAL", "1")
    ai["verdicts"], ai["added"] = [GOOD], [[dict(words="Lan lo vì ít khách", why="")]] * 9
    ep = store.get(finished(reviewer="ai"))
    assert ep.status == "review" and not next(c for c in ep.checks if c.name == review.FACTS).ok


def test_corrections_end_and_a_person_decides(ai):
    ai["verdicts"] = [BAD] * 9
    ep = store.get(finished())
    assert ep.fixes == factory.MOST_FIXES and ep.status == "review" and len(ai["verdicts"]) == 9 - 1 - factory.MOST_FIXES


def test_a_script_someone_edited_is_never_rewritten(ai):
    ai["verdicts"] = [GOOD]
    eid = finished()
    client.put(f"/api/episodes/{eid}/script", json={"brief": store.get(eid).brief.model_dump()})
    ai["verdicts"] = [BAD]
    client.post(f"/api/episodes/{eid}/film", json={})
    while factory.work_once():
        pass
    assert store.get(eid).brief_source == "user" and store.get(eid).fixes == 0 and len(ai["notes"]) == 1


def test_a_script_that_breaks_a_field_rule_is_written_again(ai):
    ai["voice"] = "Bạn nên mua bitcoin ngay."
    eid = finished(character="raccoon")
    assert store.get(eid).status == "script" and len(ai["notes"]) == 1 + factory.MOST_FIXES and "bitcoin" in ai["notes"][1]


def test_a_wish_is_written_and_filmed_in_one_step(ai):
    ai["verdicts"] = [GOOD, GOOD]
    eid = finished()
    assert client.post(f"/api/episodes/{eid}/rewrite", json={"note": "Vui hơn", "film": True}).json()["status"] == "queued"
    while factory.work_once():
        pass
    assert store.get(eid).status == "review" and ai["notes"][-1] == "Vui hơn"


# ------------------------------------------------------------------ checks and approval

def test_new_numbers_and_missing_sources_are_pointed_out():
    ep = Episode(id="0" * 12, story="Thành cổ xây năm 1805 ở quê tôi.", character="buffalo", outfit="")
    writer.write(ep)
    ep.brief_source = "user"
    ep.brief.beats[0].voiceover += " Có 300 lính canh."
    found = {c.name: c for c in review.check_script(ep)}
    assert "300" in found["Numbers come from the story"].detail and "1805" not in found["Numbers come from the story"].detail
    assert not found["Sources"].ok


def test_listening_check_names_the_missed_words():
    share, missed = listen.compare("xin chào các bạn hôm nay trời đẹp", "Xin chào các bạn, hôm nay trời rất đẹp!")
    assert missed == ["rất"] and share == pytest.approx(8 / 9)
    assert listen.compare("", "một hai")[0] == 0
    assert listen.compare("dành 10 phút, ghi 3 việc", "dành mười phút, ghi ba việc") == (1, [])


def test_unclear_lines_are_spoken_again(monkeypatch):
    import numpy as np
    from app import voice
    takes, heard = iter([1, 2, 3]), {1: "xin chao", 2: "xin chào bạn", 3: "xin chào"}
    monkeypatch.setattr(voice, "_model", lambda: type("M", (), {"infer": lambda self, text, voice: np.full(48000, next(takes), np.float32)})())
    monkeypatch.setattr(listen, "available", lambda: True)
    monkeypatch.setattr(listen, "hear", lambda a, lang: heard[int(a[0])])
    assert voice.best_take("Xin chào bạn!", "vi", "x")[0] == 2 and next(takes) == 3


def test_ai_approves_only_when_the_owner_allows_it(monkeypatch):
    ep = Episode(id="0" * 12, story=STORY, reviewer="ai", checks=[Check(name="AI reviewer", ok=True), Check(name="Has sound", ok=True)])
    assert not review.ai_may_approve(ep)
    monkeypatch.setenv("ALLOW_AI_APPROVAL", "1")
    assert review.ai_may_approve(ep)
    for change in (dict(reviewer="human"), dict(sponsored=True), dict(checks=[Check(name="Has sound", ok=True)]), dict(checks=ep.checks + [Check(name="Field rules", ok=False)])):
        assert not review.ai_may_approve(ep.model_copy(update=change))


def test_owner_pin_guards_approval_and_accounts(monkeypatch, quick):
    eid = finished()
    monkeypatch.setenv("OWNER_PIN", "2468")
    for method, path in (("post", f"/episodes/{eid}/approve"), ("post", f"/episodes/{eid}/post"), ("post", "/connect/youtube"), ("delete", f"/episodes/{eid}")):
        assert client.request(method, "/api" + path, json={"platform": "youtube"}).status_code == 401
    assert client.post(f"/api/episodes/{eid}/approve", json={}, headers={"X-Owner-Pin": "2468"}).status_code == 200


def test_post_text_carries_notes_and_disclosures():
    ep = Episode(id="0" * 12, story=STORY, character="raccoon", outfit="", sponsored=True, sources=["Sách A"])
    writer.write(ep)
    text = review.post_text(ep)
    assert "không phải lời khuyên đầu tư" in text and "hợp tác quảng cáo" in text and "AI" in text and "Sách A" in text


# ------------------------------------------------------------------ posting

def platform(monkeypatch, answer):
    calls = []

    def handle(request):
        request.read()
        calls.append(request)
        return answer(request, len(calls))
    monkeypatch.setattr(publish, "http", lambda: httpx.Client(transport=httpx.MockTransport(handle)))
    monkeypatch.setattr(publish.time, "sleep", lambda s: None)
    return calls


def approved(platform_name, **more):
    eid = finished()
    client.post(f"/api/episodes/{eid}/approve", json={})
    r = client.post(f"/api/episodes/{eid}/post", json={"platform": platform_name, **more})
    assert r.status_code == 200, r.text
    return eid


def test_youtube_upload_resumes_after_a_broken_connection(monkeypatch, quick):
    connect()

    def answer(q, n):
        if n == 1:
            return httpx.Response(200, headers={"location": "https://up.example/s"})
        if n == 2:
            raise httpx.WriteError("broken")
        if n == 3:
            return httpx.Response(308, headers={"range": "bytes=0-99"})
        return httpx.Response(201, json={"id": "abc"})
    calls = platform(monkeypatch, answer)
    eid = approved("youtube", privacy="unlisted")
    factory.post_once(); factory.post_once()
    p = store.get(eid).posts[0]
    assert (p.status, p.url) == ("posted", "https://www.youtube.com/shorts/abc") and len(calls) == 4
    body = json.loads(calls[0].content)
    assert body["status"]["privacyStatus"] == "unlisted" and body["snippet"]["categoryId"] == "27"
    size = store.video(eid).stat().st_size
    assert calls[3].headers["content-range"] == f"bytes 100-{size - 1}/{size}" and len(calls[3].content) == size - 100


def test_unclear_result_is_not_sent_again(monkeypatch, quick):
    connect()
    calls = platform(monkeypatch, lambda q, n: httpx.Response(200, headers={"location": "https://up.example/s"}) if n == 1 else httpx.Response(503))
    eid = approved("youtube")
    factory.post_once()
    n = len(calls)
    factory.post_once()
    assert store.get(eid).posts[0].status == "unknown" and len(calls) == n
    assert client.post(f"/api/episodes/{eid}/post", json={"platform": "youtube"}).status_code == 409


def test_tiktok_inbox_then_followed_up(monkeypatch, quick):
    connect("tiktok")

    def answer(q, n):
        ok = {"error": {"code": "ok"}}
        if q.url.path.endswith("/inbox/video/init/"):
            return httpx.Response(200, json={**ok, "data": {"publish_id": "p1", "upload_url": "https://up.example/t"}})
        if q.method == "PUT":
            return httpx.Response(201)
        return httpx.Response(200, json={**ok, "data": {"status": "SEND_TO_USER_INBOX"}})
    calls = platform(monkeypatch, answer)
    eid = approved("tiktok")
    factory.post_once()
    assert store.get(eid).posts[0].status == "processing"
    factory.post_once()
    assert store.get(eid).posts[0].status == "in_inbox"
    info = json.loads(calls[0].content)["source_info"]
    assert info["video_size"] == info["chunk_size"] == len(calls[1].content) and info["total_chunk_count"] == 1


def test_tiktok_direct_labels_ai_and_respects_the_account(monkeypatch, quick):
    monkeypatch.setenv("TIKTOK_MODE", "direct")
    connect("tiktok")

    def answer(q, n):
        ok = {"error": {"code": "ok"}}
        if "creator_info" in q.url.path:
            return httpx.Response(200, json={**ok, "data": {"privacy_level_options": ["SELF_ONLY"], "creator_nickname": "T", "duet_disabled": True}})
        if q.method == "PUT":
            return httpx.Response(201)
        return httpx.Response(200, json={**ok, "data": {"publish_id": "p1", "upload_url": "https://up.example/t"}})
    calls = platform(monkeypatch, answer)
    eid = approved("tiktok", privacy="public")
    factory.post_once()
    p = store.get(eid).posts[0]
    assert p.status == "failed" and "SELF_ONLY" in p.error and len(calls) == 1
    client.post(f"/api/episodes/{eid}/post", json={"platform": "tiktok", "privacy": "private"})
    factory.post_once()
    info = json.loads(calls[2].content)["post_info"]
    assert info["is_aigc"] is True and info["privacy_level"] == "SELF_ONLY" and info["disable_duet"] is True


def test_scheduled_posts_wait_and_withdrawn_ones_stay_home(monkeypatch, quick):
    connect()
    calls = platform(monkeypatch, lambda q, n: httpx.Response(500))
    eid = approved("youtube", at="2099-01-01T08:00:00+07:00")
    factory.post_once()
    assert not calls and store.get(eid).posts[0].at == "2099-01-01T01:00:00+00:00"
    store.change(eid, lambda e: setattr(e.posts[0], "at", None))
    client.post(f"/api/episodes/{eid}/reject", json={"note": "không"})
    factory.post_once()
    assert not calls and not store.get(eid).posts


def test_characters_can_have_their_own_channel():
    connect(name="Chung"); connect(character="cat", name="Kênh của Mực")
    assert publish.account_for("youtube", "cat")["name"] == "Kênh của Mực" and publish.account_for("youtube", "fox")["name"] == "Chung"
    assert publish.account_for("tiktok", "fox") is None
    assert "access" not in json.dumps(client.get("/api/status").json()["accounts"])


def test_sign_in_checks_the_state_and_keeps_tokens_private(monkeypatch):
    monkeypatch.setenv("TIKTOK_CLIENT_KEY", "k"); monkeypatch.setenv("TIKTOK_CLIENT_SECRET", "s")
    platform(monkeypatch, lambda q, n: httpx.Response(200, json={"access_token": "A1", "refresh_token": "R1", "expires_in": 7200, "open_id": "u"} if "token" in q.url.path
                                                      else {"data": {"user": {"display_name": "Kênh"}}}))
    url = httpx.URL(client.post("/api/connect/tiktok").json()["url"])
    assert url.params["scope"] == "user.info.basic,video.upload" and len(url.params["code_challenge"]) == 64
    assert client.get("/api/connect/tiktok/callback", params={"state": "wrong", "code": "c"}).status_code == 400
    assert client.get("/api/connect/tiktok/callback", params={"state": url.params["state"], "code": "c"}, follow_redirects=False).status_code == 303
    assert publish.accounts()[0]["name"] == "Kênh" and oct(publish.FILE.stat().st_mode)[-3:] == "600"
    assert client.get("/api/connect/tiktok/callback", params={"state": url.params["state"], "code": "c"}).status_code == 400      # used once


def test_expired_token_is_renewed_and_replaced(monkeypatch):
    connect("tiktok")
    items = publish._read(); items[0]["until"] = 0; publish._write(items)
    platform(monkeypatch, lambda q, n: httpx.Response(200, json={"access_token": "A2", "refresh_token": "R2", "expires_in": 7200}))
    assert publish._access(items[0]) == "A2" and publish._read()[0]["refresh"] == "R2"


def test_portrait_is_a_small_picture_of_the_face():
    from io import BytesIO
    from PIL import Image
    im = Image.open(BytesIO(client.get("/api/characters/fox/portrait").content))
    assert im.size == (320, 320) and len(im.getcolors(200000)) > 2000
    assert client.get("/api/characters/wolf/portrait").status_code == 404


def test_places_and_things_can_be_listed_and_chosen():
    w = client.get("/api/world").json()
    assert "scarf" in w["things"] or "coins" in w["things"]
    assert all(isinstance(v, str) for v in {**w["places"], **w["things"]}.values())
    ep = client.post("/api/episodes", json={"story": STORY, "character": "fox", "check_script_first": True}).json()
    factory.work_once()
    b = client.get(f"/api/episodes/{ep['id']}").json()["brief"]
    assert b["beats"][0]["visual"]["prop"] == "auto" and b["beats"][-1]["visual"]["prop"] == "none"
    b["beats"][0]["visual"] |= dict(place="market", time="night", prop="lantern")
    saved = client.put(f"/api/episodes/{ep['id']}/script", json={"title": "Chợ đêm", "who": "owner", "brief": b}).json()
    assert saved["brief"]["beats"][0]["visual"] == {**b["beats"][0]["visual"], "prop": "lantern", "place": "market", "time": "night"}


def test_the_reviewer_looks_inside_each_scene(tmp_path):
    import subprocess
    from app import review
    from app.schemas import Beat, Brief, Episode, Visual
    v = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=s=64x64:d=6", "-metadata", "comment=scenes 2.00 5.00 6.00", str(v)], check=True)
    ep = Episode(id="x", character="fox", story="A story for the test.", brief=Brief(hook="x", caption="x", cta="x", beats=[Beat(on_screen="x", voiceover="x", visual=Visual()) for _ in range(3)]))
    assert [(round(t, 2), n) for t, n in review.moments(ep, v, 6)] == [(1.3, "Scene 1"), (3.95, "Scene 2"), (5.65, "Scene 3")]
    ep.brief.beats.pop()
    assert len(review.moments(ep, v, 6)) == 8                     # an older video, or a changed script: evenly spaced
