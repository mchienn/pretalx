"""IU-027 (shred_user) — Bộ test Hộp đen.

Biến đầu vào: user; 4 điều kiện chặn xoá (có đề xuất / có đội / có câu trả lời speaker / có câu
trả lời đề xuất – mỗi cái bool, stub CSDL); số câu trả lời review (stub). actions_by, Feedback,
tín hiệu delete_user → stub. Gọi qua `__wrapped__`. Biên: số câu trả lời review B = 0: xét {0, 1, 2}.
nom: không có điều kiện chặn, 1 câu trả lời review.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.common.exceptions import UserDeletionError
from pretalx.person.domain import user as mod

fn = mod.shred_user.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"sub": False, "ans_speaker": False, "ans_sub": False, "reviews": [MagicMock()], "log": [], "actions": MagicMock(), "feedback": MagicMock()}

    def answer_filter(**kw):
        if "review__user" in kw:
            return SimpleNamespace(select_related=lambda *a: list(e["reviews"]))
        key = "ans_speaker" if "speaker__user" in kw else "ans_sub"
        return SimpleNamespace(exists=lambda: e[key])

    submissions = SimpleNamespace(filter=lambda **k: SimpleNamespace(exists=lambda: e["sub"]))
    monkeypatch.setattr(mod, "Submission", SimpleNamespace(all_objects=submissions))
    monkeypatch.setattr(mod, "Answer", SimpleNamespace(objects=SimpleNamespace(filter=answer_filter)))
    monkeypatch.setattr(mod, "Feedback", SimpleNamespace(objects=SimpleNamespace(filter=lambda **k: e["feedback"])))
    monkeypatch.setattr(mod, "actions_by", lambda u: e["actions"])
    monkeypatch.setattr(mod, "delete_user_signal", SimpleNamespace(send=lambda s, **kw: e["log"].append(("signal", kw))))
    return e


def _user(teams=False):
    return SimpleNamespace(
        email="a@x.org", teams=SimpleNamespace(exists=lambda: teams),
        logged_actions=MagicMock(), delete_files=MagicMock(), delete=MagicMock(),
    )


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: không có điều kiện chặn (P1) | 1 câu trả lời review | shred_user(user) | Xoá nhật ký; actions_by(user).update(person=None); delete_files; review.delete(skip_log=True); Feedback.delete(); tín hiệu delete_user(user, db_delete=True); user.delete()"""
    u = _user()
    fn(u)
    u.logged_actions.return_value.delete.assert_called_once()
    env["actions"].update.assert_called_once_with(person=None)
    u.delete_files.assert_called_once()
    env["reviews"][0].delete.assert_called_once_with(skip_log=True)
    env["feedback"].delete.assert_called_once()
    assert env["log"] == [("signal", {"user": u, "db_delete": True})]
    u.delete.assert_called_once()


@pytest.mark.parametrize("which", ["sub", "teams", "ans_speaker", "ans_sub"])
def test_bb_02_blocked(env, which):
    """Phân hoạch | Điều kiện chặn: I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) | đúng 1 điều kiện là True | shred_user(user) | Ném UserDeletionError chứa "Cannot delete user <a@x.org>"; không xoá người dùng"""
    u = _user(teams=which == "teams")
    if which != "teams":
        env[which] = True
    with pytest.raises(UserDeletionError, match="Cannot delete user <a@x.org>"):
        fn(u)
    u.delete.assert_not_called()


def test_bb_03_reviews_0(env):
    """Biên | Số câu trả lời review = 0 (B) | Không | shred_user(user) | Vẫn xoá người dùng"""
    env["reviews"] = []
    u = _user()
    fn(u)
    u.delete.assert_called_once()


def test_bb_04_reviews_2(env):
    """Cận biên | Số câu trả lời review = 2 (B+2) | Không | shred_user(user) | Cả 2 câu trả lời được delete(skip_log=True)"""
    env["reviews"] = [MagicMock(), MagicMock()]
    fn(_user())
    for a in env["reviews"]:
        a.delete.assert_called_once_with(skip_log=True)
