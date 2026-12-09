"""IU-027 (shred_user) — Bộ test Hộp trắng (C2), 4 nhánh.

Submission, Answer, Feedback, actions_by, tín hiệu delete_user → stub; gọi qua `__wrapped__`.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.common.exceptions import UserDeletionError
from pretalx.person.domain import user as mod

fn = mod.shred_user.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"has_sub": False, "reviews": []}

    def answer_filter(**kw):
        if "review__user" in kw:
            return SimpleNamespace(select_related=lambda *a: list(e["reviews"]))
        return SimpleNamespace(exists=lambda: False)

    monkeypatch.setattr(mod, "Submission", SimpleNamespace(all_objects=SimpleNamespace(filter=lambda **k: SimpleNamespace(exists=lambda: e["has_sub"]))))
    monkeypatch.setattr(mod, "Answer", SimpleNamespace(objects=SimpleNamespace(filter=answer_filter)))
    monkeypatch.setattr(mod, "Feedback", SimpleNamespace(objects=SimpleNamespace(filter=lambda **k: MagicMock())))
    monkeypatch.setattr(mod, "actions_by", lambda u: MagicMock())
    monkeypatch.setattr(mod, "delete_user_signal", SimpleNamespace(send=lambda s, **kw: None))
    return e


def _user():
    return SimpleNamespace(email="a@x", teams=SimpleNamespace(exists=lambda: False),
                           logged_actions=MagicMock(), delete_files=MagicMock(), delete=MagicMock())


def test_c2_p1_blocked(env):
    """L110→L119 (Đúng) | shred_user(user có đề xuất) | Ném UserDeletionError"""
    env["has_sub"] = True
    with pytest.raises(UserDeletionError):
        fn(_user())


def test_c2_p2_delete_with_review(env):
    """L110→L122 (Sai); L125→L128 (lặp); L125→L129 (thoát vòng lặp) | shred_user(user không ràng buộc, 1 câu trả lời review) | review.delete(skip_log=True); user.delete()"""
    rev = MagicMock()
    env["reviews"] = [rev]
    u = _user()
    fn(u)
    rev.delete.assert_called_once_with(skip_log=True)
    u.delete.assert_called_once()
