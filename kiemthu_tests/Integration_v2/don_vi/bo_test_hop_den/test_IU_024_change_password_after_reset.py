"""IU-024 (change_password_after_reset) — Bộ test Hộp đen.

Biến đầu vào: token (str / rỗng / None), new_password, người dùng tìm được theo token còn hạn
(stub User.objects), change_password (stub). Gọi qua `__wrapped__` (bỏ transaction.atomic).
Biên: độ dài token có biên B = 0: xét {0, 1}; mốc hạn = now() − 1 ngày được kiểm qua tham số lọc.
nom: token "tok-123", tìm thấy người dùng.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

import datetime as dt
from types import SimpleNamespace

import pytest

from pretalx.person.domain import user as mod

fn = mod.change_password_after_reset.__wrapped__
NOW = dt.datetime(2026, 6, 15, 12, 0, tzinfo=dt.UTC)


@pytest.fixture
def env(monkeypatch):
    e = {"found": SimpleNamespace(name="U"), "filters": [], "changed": []}

    class _Q:
        def filter(self, **kw):
            e["filters"].append(kw)
            return self

        def first(self):
            return e["found"]

    objects = SimpleNamespace(select_for_update=lambda of: _Q())
    monkeypatch.setattr(mod, "User", SimpleNamespace(objects=objects))
    monkeypatch.setattr(mod, "now", lambda: NOW)
    monkeypatch.setattr(mod, "change_password", lambda u, p: e["changed"].append((u, p)))
    return e


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: token hợp lệ, tìm thấy người dùng (P1) | now() = 2026-06-15 12:00 UTC | change_password_after_reset("tok-123", "Moi#2026") | True; change_password(U, "Moi#2026"); lọc pw_reset_token="tok-123", pw_reset_time__gte=2026-06-14 12:00 UTC"""
    assert fn("tok-123", "Moi#2026") is True
    assert env["changed"] == [(env["found"], "Moi#2026")]
    assert env["filters"] == [{"pw_reset_token": "tok-123", "pw_reset_time__gte": NOW - dt.timedelta(days=1)}]


def test_bb_02_token_none(env):
    """Phân hoạch | token: I1 (None) | Không | change_password_after_reset(None, "Moi#2026") | False; không truy vấn, không đổi mật khẩu"""
    assert fn(None, "Moi#2026") is False
    assert env["filters"] == [] and env["changed"] == []


def test_bb_03_not_found(env):
    """Phân hoạch | Người dùng theo token: P2 (không tìm thấy / hết hạn) | truy vấn → None | change_password_after_reset("tok-old", "Moi#2026") | False; không đổi mật khẩu"""
    env["found"] = None
    assert fn("tok-old", "Moi#2026") is False
    assert env["changed"] == []


def test_bb_04_len_0(env):
    """Biên | Độ dài token = 0 (B, "") | Không | change_password_after_reset("", "Moi#2026") | False; không truy vấn"""
    assert fn("", "Moi#2026") is False
    assert env["filters"] == []


def test_bb_05_len_1(env):
    """Cận biên | Độ dài token = 1 (B+1, "a") | tìm thấy người dùng | change_password_after_reset("a", "Moi#2026") | True"""
    assert fn("a", "Moi#2026") is True
