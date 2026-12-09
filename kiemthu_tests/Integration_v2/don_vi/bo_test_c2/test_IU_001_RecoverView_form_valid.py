"""IU-001 (RecoverView.form_valid) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 2 nhưng nhánh `token_invalid()` có `# pragma: no cover` nên coverage.py không tính nhánh. Vẫn phủ cả hai đường.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.cfp.views import auth as mod
from pretalx.cfp.views.auth import RecoverView


@pytest.fixture
def result(monkeypatch):
    r = {"ok": True}
    monkeypatch.setattr(mod, "change_password_after_reset", lambda t, p: r["ok"])
    monkeypatch.setattr(mod, "messages", SimpleNamespace(success=lambda req, msg: None))
    return r


def _view():
    return SimpleNamespace(kwargs={"token": "t"}, request=SimpleNamespace(event=SimpleNamespace(slug="e")), token_invalid=lambda: "INVALID")


def test_c2_p1_success(result):
    """Đường chính (không có nhánh đo được) | form_valid(view, form(password="p")), đổi mật khẩu thành công | HTTP 302 tới "/e/login/\""""
    assert RecoverView.form_valid(_view(), SimpleNamespace(cleaned_data={"password": "p"})).url == "/e/login/"


def test_c2_p2_invalid(result):
    """Đường token_invalid (dòng bị loại khỏi đo) | form_valid(view, form), đổi mật khẩu thất bại | "INVALID\""""
    result["ok"] = False
    assert RecoverView.form_valid(_view(), SimpleNamespace(cleaned_data={"password": "p"})) == "INVALID"
