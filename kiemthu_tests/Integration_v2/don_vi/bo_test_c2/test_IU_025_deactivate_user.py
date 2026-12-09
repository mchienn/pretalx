"""IU-025 (deactivate_user) — Bộ test Hộp trắng (C2), 6 nhánh.

User.objects, Answer, get_random_string, tín hiệu delete_user → stub; gọi qua `__wrapped__`.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.person.domain import user as mod

fn = mod.deactivate_user.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"exists": [], "answers": [], "signals": 0}

    def exists():
        return e["exists"].pop(0) if e["exists"] else False

    qs = SimpleNamespace(select_related=lambda *a: SimpleNamespace(distinct=lambda: list(e["answers"])))
    monkeypatch.setattr(mod, "User", SimpleNamespace(objects=SimpleNamespace(filter=lambda **k: SimpleNamespace(exists=exists))))
    monkeypatch.setattr(mod, "Answer", SimpleNamespace(objects=SimpleNamespace(filter=lambda *a, **k: qs)))
    monkeypatch.setattr(mod, "get_random_string", lambda n: "r" * n)

    def send(sender, **kw):
        e["signals"] += 1

    monkeypatch.setattr(mod, "delete_user_signal", SimpleNamespace(send=send))
    return e


def _user(teams):
    return SimpleNamespace(set_unusable_password=MagicMock(), delete_files=MagicMock(), save=MagicMock(),
                           profiles=SimpleNamespace(update=MagicMock()), teams=SimpleNamespace(all=lambda: teams))


def test_c2_p1_no_loops(env):
    """L55→L57 (Sai); L90→L99 (thoát vòng lặp); L99→L101 (thoát vòng lặp) | deactivate_user(user không đội), không trùng email, không câu trả lời | Lưu; phát tín hiệu 1 lần"""
    u = _user([])
    fn(u)
    u.save.assert_called_once()
    assert env["signals"] == 1


def test_c2_p2_all_loops(env):
    """L55→L56 (Đúng); L55→L57 (Sai); L90→L98 (lặp); L90→L99 (thoát vòng lặp); L99→L100 (lặp); L99→L101 (thoát vòng lặp) | deactivate_user(user 1 đội), email trùng 1 lần, 1 câu trả lời | Câu trả lời bị xoá; gỡ khỏi đội"""
    env["exists"] = [True, False]
    ans = MagicMock()
    env["answers"] = [ans]
    team = SimpleNamespace(members=SimpleNamespace(remove=MagicMock()))
    u = _user([team])
    fn(u)
    ans.delete.assert_called_once()
    team.members.remove.assert_called_once_with(u)
