"""IU-009 (get_login_redirect) — Bộ test Hộp đen.

Biến đầu vào: request.GET (có/không `next`, có/không tham số khác), request.path (bắt đầu /orga
hay không), request.event (có/không), kết quả is_htmx (bool, stub), kết quả get_htmx_current_url
(str / None, stub). Độ dài giá trị `next` có biên B = 0 (rỗng → dùng path): xét {0, 1}.
Các hàm phụ thuộc build_login_redirect_url, htmx_redirect được thay bằng stub ghi lại lời gọi.
nom: GET "/democon/cfp" không query, không htmx, không có event.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.test import RequestFactory

from pretalx.common.views import redirect as mod

rf = RequestFactory()


@pytest.fixture
def env(monkeypatch):
    rec = {"build": [], "htmx": [], "is_htmx": False, "current": None}
    monkeypatch.setattr(mod, "is_htmx", lambda request: rec["is_htmx"])
    monkeypatch.setattr(mod, "get_htmx_current_url", lambda request: rec["current"])

    def fake_build(event, next_url, **kw):
        rec["build"].append((event, next_url, kw))
        return "/login/?next=STUB"

    monkeypatch.setattr(mod, "build_login_redirect_url", fake_build)
    monkeypatch.setattr(mod, "htmx_redirect", lambda url: SimpleNamespace(htmx_url=url))
    return rec


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: không htmx, không next (P1) | is_htmx → False | get_login_redirect(GET "/democon/cfp") | HTTP 302 tới "/login/?next=STUB"; build(None, "/democon/cfp", orga=False, absolute=True, extra_params="")"""
    resp = mod.get_login_redirect(rf.get("/democon/cfp"))
    assert resp.status_code == 302 and resp.url == "/login/?next=STUB"
    assert env["build"] == [(None, "/democon/cfp", {"orga": False, "absolute": True, "extra_params": ""})]


def test_bb_02_next_and_extra(env):
    """Phân hoạch | GET: P2 (có next và tham số khác) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=/democon/me/&lang=vi") | build nhận next_url "/democon/me/", extra_params "lang=vi\""""
    mod.get_login_redirect(rf.get("/democon/cfp", {"next": "/democon/me/", "lang": "vi"}))
    _, next_url, kw = env["build"][0]
    assert next_url == "/democon/me/" and kw["extra_params"] == "lang=vi"


def test_bb_03_next_len0(env):
    """Biên | Độ dài next = 0 (B) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=") | next_url = "/democon/cfp" (dùng path)"""
    mod.get_login_redirect(rf.get("/democon/cfp", {"next": ""}))
    assert env["build"][0][1] == "/democon/cfp"


def test_bb_04_next_len1(env):
    """Cận biên | Độ dài next = 1 (B+1) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=/") | next_url = "/\""""
    mod.get_login_redirect(rf.get("/democon/cfp", {"next": "/"}))
    assert env["build"][0][1] == "/"


def test_bb_05_orga_path(env):
    """Phân hoạch | path: P3 (bắt đầu /orga) | is_htmx → False | get_login_redirect(GET "/orga/event/") | build nhận orga=True"""
    mod.get_login_redirect(rf.get("/orga/event/"))
    assert env["build"][0][2]["orga"] is True


def test_bb_06_event_present(env):
    """Phân hoạch | request.event: P4 (có sự kiện) | is_htmx → False | get_login_redirect(GET "/democon/cfp", request.event=E) | build nhận event = E"""
    req = rf.get("/democon/cfp")
    req.event = sentinel = object()
    mod.get_login_redirect(req)
    assert env["build"][0][0] is sentinel


def test_bb_07_htmx_with_current(env):
    """Phân hoạch | htmx: P5 (htmx, có URL hiện tại) | is_htmx → True; current → "/democon/me/" | get_login_redirect(GET "/democon/fragment?lang=vi") | Trả htmx_redirect("/login/?next=STUB"); build nhận next_url "/democon/me/", extra_params \"\""""
    env["is_htmx"], env["current"] = True, "/democon/me/"
    resp = mod.get_login_redirect(rf.get("/democon/fragment", {"lang": "vi"}))
    assert resp.htmx_url == "/login/?next=STUB"
    _, next_url, kw = env["build"][0]
    assert next_url == "/democon/me/" and kw["extra_params"] == ""


def test_bb_08_htmx_without_current(env):
    """Phân hoạch | htmx: P6 (htmx, không có URL hiện tại) | is_htmx → True; current → None | get_login_redirect(GET "/democon/fragment?lang=vi") | Trả htmx_redirect; next_url "/democon/fragment", extra_params "lang=vi\""""
    env["is_htmx"] = True
    resp = mod.get_login_redirect(rf.get("/democon/fragment", {"lang": "vi"}))
    assert resp.htmx_url == "/login/?next=STUB"
    _, next_url, kw = env["build"][0]
    assert next_url == "/democon/fragment" and kw["extra_params"] == "lang=vi"
