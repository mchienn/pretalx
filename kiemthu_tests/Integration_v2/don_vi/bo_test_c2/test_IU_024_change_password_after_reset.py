"""IU-024 (change_password_after_reset) — Bộ test Hộp trắng (C2), 4 nhánh.

User.objects, change_password → stub; gọi qua `__wrapped__` (bỏ transaction.atomic).
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.person.domain import user as mod

fn = mod.change_password_after_reset.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"found": None, "changed": []}
    q = SimpleNamespace(filter=lambda **k: SimpleNamespace(first=lambda: e["found"]))
    monkeypatch.setattr(mod, "User", SimpleNamespace(objects=SimpleNamespace(select_for_update=lambda of: q)))
    monkeypatch.setattr(mod, "change_password", lambda u, p: e["changed"].append(p))
    return e


def test_c2_p1_no_token(env):
    """L201→L202 (Đúng) | change_password_after_reset("", "p") | False"""
    assert fn("", "p") is False


def test_c2_p2_user_not_found(env):
    """L201→L203 (Sai); L208→L209 (Đúng) | change_password_after_reset("t", "p"), truy vấn → None | False"""
    assert fn("t", "p") is False


def test_c2_p3_user_found(env):
    """L201→L203 (Sai); L208→L210 (Sai) | change_password_after_reset("t", "p"), truy vấn → U | True; change_password(U, "p")"""
    env["found"] = object()
    assert fn("t", "p") is True
    assert env["changed"] == ["p"]
