"""IU-009 (get_login_redirect) — Bộ test Hộp trắng (C2), 4 nhánh.

is_htmx, get_htmx_current_url, build_login_redirect_url, htmx_redirect → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.test import RequestFactory

from pretalx.common.views import redirect as mod

rf = RequestFactory()


@pytest.fixture
def env(monkeypatch):
    e = {"htmx": False, "current": None, "built": []}
    monkeypatch.setattr(mod, "is_htmx", lambda r: e["htmx"])
    monkeypatch.setattr(mod, "get_htmx_current_url", lambda r: e["current"])
    monkeypatch.setattr(mod, "build_login_redirect_url", lambda ev, nxt, **kw: (e["built"].append((nxt, kw["extra_params"])), "/login/")[1])
    monkeypatch.setattr(mod, "htmx_redirect", lambda url: SimpleNamespace(htmx=url))
    return e


def test_c2_p1_htmx_with_current(env):
    """L100→L103 (Đúng); L111→L112 (Đúng) | get_login_redirect(GET "/f?x=1") với is_htmx=True, current="/cur/" | htmx_redirect("/login/"); next_url "/cur/", extra_params \"\""""
    env["htmx"], env["current"] = True, "/cur/"
    assert mod.get_login_redirect(rf.get("/f", {"x": "1"})).htmx == "/login/"
    assert env["built"] == [("/cur/", "")]


def test_c2_p2_not_htmx(env):
    """L100→L104 (Sai); L111→L113 (Sai) | get_login_redirect(GET "/f?x=1") với is_htmx=False | HTTP 302 tới "/login/"; next_url "/f", extra_params "x=1\""""
    resp = mod.get_login_redirect(rf.get("/f", {"x": "1"}))
    assert resp.status_code == 302 and resp.url == "/login/"
    assert env["built"] == [("/f", "x=1")]
