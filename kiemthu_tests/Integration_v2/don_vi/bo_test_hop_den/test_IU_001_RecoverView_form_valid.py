"""IU-001 (RecoverView.form_valid) — Bộ test Hộp đen (phân hoạch yếu + biên mạnh).

Biến đầu vào: kết quả đổi mật khẩu `change_password_after_reset` (bool, stub), token trong URL
(str hoặc thiếu), mật khẩu trong form (str), slug sự kiện (str). Không có biến mang biên số
(bool / chuỗi tự do) → chỉ phân hoạch. nom: token "tok-123", mật khẩu "Matkhau#2026", slug "democon",
kết quả đổi mật khẩu True. Mỗi hàm test có docstring:
Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.cfp.views import auth as auth_mod
from pretalx.cfp.views.auth import RecoverView
from pretalx.common.text.phrases import phrases


@pytest.fixture
def env(monkeypatch):
    calls = {"reset": [], "messages": []}
    state = {"ok": True}

    def fake_reset(token, password):
        calls["reset"].append((token, password))
        return state["ok"]

    monkeypatch.setattr(auth_mod, "change_password_after_reset", fake_reset)
    monkeypatch.setattr(
        auth_mod, "messages",
        SimpleNamespace(success=lambda req, msg: calls["messages"].append(msg)),
    )
    return calls, state


def _view(kwargs=None, slug="democon"):
    return SimpleNamespace(
        kwargs={"token": "tok-123"} if kwargs is None else kwargs,
        request=SimpleNamespace(event=SimpleNamespace(slug=slug)),
        token_invalid=lambda: "TOKEN_INVALID",
    )


def _form(password="Matkhau#2026"):
    return SimpleNamespace(cleaned_data={"password": password})


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: đổi mật khẩu thành công (P1) | change_password_after_reset → True | form_valid(view(token="tok-123", slug="democon"), form(password="Matkhau#2026")) | HTTP 302 tới "/democon/login/"; thêm 1 thông báo auth_reset_success; gọi change_password_after_reset("tok-123", "Matkhau#2026") 1 lần"""
    calls, _ = env
    resp = RecoverView.form_valid(_view(), _form())
    assert resp.status_code == 302
    assert resp.url == "/democon/login/"
    assert calls["messages"] == [phrases.cfp.auth_reset_success]
    assert calls["reset"] == [("tok-123", "Matkhau#2026")]


def test_bb_02_reset_failed(env):
    """Phân hoạch | Kết quả đổi mật khẩu: P2 (False – token sai/hết hạn) | change_password_after_reset → False | form_valid(view(token="tok-123"), form()) | Trả kết quả token_invalid() ("TOKEN_INVALID"); không thêm thông báo thành công"""
    calls, state = env
    state["ok"] = False
    assert RecoverView.form_valid(_view(), _form()) == "TOKEN_INVALID"
    assert calls["messages"] == []


def test_bb_03_token_missing(env):
    """Phân hoạch | Token trong URL: P3 (không có khoá token) | change_password_after_reset → True | form_valid(view(kwargs={}), form()) | Gọi change_password_after_reset(None, "Matkhau#2026")"""
    calls, _ = env
    RecoverView.form_valid(_view(kwargs={}), _form())
    assert calls["reset"] == [(None, "Matkhau#2026")]


def test_bb_04_other_event_slug(env):
    """Phân hoạch | Slug sự kiện: P4 (slug khác "my-event-2026") | change_password_after_reset → True | form_valid(view(slug="my-event-2026"), form()) | HTTP 302 tới "/my-event-2026/login/\""""
    resp = RecoverView.form_valid(_view(slug="my-event-2026"), _form())
    assert resp.url == "/my-event-2026/login/"
