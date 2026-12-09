"""IU-025 (deactivate_user) — Bộ test Hộp đen.

Biến đầu vào: user (thông tin cá nhân, profiles, teams), số lần email ngẫu nhiên bị trùng
(stub User.objects), số câu trả lời chứa dữ liệu cá nhân (stub Answer), số đội của người dùng.
get_random_string và tín hiệu delete_user → stub. Gọi qua `__wrapped__`.
Biên: số đội có biên B = 0: xét {0, 1, 2}; số lần trùng email B = 0: xét {0, 1}.
nom: không trùng email, 1 câu trả lời cá nhân, 1 đội.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.person.domain import user as mod
from pretalx.person.enums import EmailVerificationState

fn = mod.deactivate_user.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"dupes": 0, "answers": [MagicMock()], "signals": [], "rand": iter(f"R{i:011d}" for i in range(10))}

    def exists():
        e["dupes"] -= 1
        return e["dupes"] >= 0

    class _Users:
        def filter(self, **kw):
            return SimpleNamespace(exists=exists)

    class _AnswerQS:
        def select_related(self, *a):
            return self

        def distinct(self):
            return list(e["answers"])

    monkeypatch.setattr(mod, "User", SimpleNamespace(objects=_Users()))
    monkeypatch.setattr(mod, "Answer", SimpleNamespace(objects=SimpleNamespace(filter=lambda *a, **k: _AnswerQS())))
    monkeypatch.setattr(mod, "get_random_string", lambda n: next(e["rand"]))
    monkeypatch.setattr(mod, "delete_user_signal", SimpleNamespace(send=lambda s, **kw: e["signals"].append(kw)))
    return e


def _user(n_teams=1):
    teams = [SimpleNamespace(members=SimpleNamespace(remove=MagicMock())) for _ in range(n_teams)]
    u = SimpleNamespace(
        email="a@x.org", name="An", is_active=True, is_superuser=True, is_administrator=True,
        locale="vi", timezone="Asia/Ho_Chi_Minh", pw_reset_token="t", pw_reset_time="x",
        email_verification_state="verified", pending_email="b@x.org", pending_email_sent="x",
        profile_picture="pic", set_unusable_password=MagicMock(), delete_files=MagicMock(), save=MagicMock(),
        profiles=SimpleNamespace(update=MagicMock()), teams=SimpleNamespace(all=lambda: teams),
    )
    return u, teams


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom (P1) | không trùng email; 1 câu trả lời cá nhân; 1 đội | deactivate_user(user) | email "deleted_user_R00000000000@localhost"; name "Deleted User"; is_active/is_superuser/is_administrator False; locale "en"; timezone "UTC"; token/mốc/pending/ảnh = None; UNVERIFIED; set_unusable_password, delete_files, save được gọi; profiles.update không đụng code/guid/origin/has_arrived…; câu trả lời bị xoá; gỡ khỏi đội; tín hiệu delete_user(user, db_delete=True)"""
    u, teams = _user()
    fn(u)
    assert u.email == "deleted_user_R00000000000@localhost"
    assert (u.name, u.is_active, u.is_superuser, u.is_administrator, u.locale, u.timezone) == ("Deleted User", False, False, False, "en", "UTC")
    assert (u.pw_reset_token, u.pw_reset_time, u.pending_email, u.pending_email_sent, u.profile_picture) == (None,) * 5
    assert u.email_verification_state == EmailVerificationState.UNVERIFIED
    u.set_unusable_password.assert_called_once()
    u.delete_files.assert_called_once()
    u.save.assert_called_once()
    fields = u.profiles.update.call_args.kwargs
    assert fields
    assert not {"id", "user_id", "event_id", "code", "guid", "origin", "has_arrived", "created", "updated"} & set(fields)
    env["answers"][0].delete.assert_called_once()
    teams[0].members.remove.assert_called_once_with(u)
    assert env["signals"] == [{"user": u, "db_delete": True}]


def test_bb_02_dupe_1(env):
    """Cận biên | Số lần trùng email = 1 (B+1) | email ngẫu nhiên đầu đã tồn tại | deactivate_user(user) | email lấy chuỗi ngẫu nhiên thứ hai "deleted_user_R00000000001@localhost\""""
    env["dupes"] = 1
    u, _ = _user()
    fn(u)
    assert u.email == "deleted_user_R00000000001@localhost"


def test_bb_03_no_answers(env):
    """Phân hoạch | Câu trả lời cá nhân: P2 (không có) | Không | deactivate_user(user) | Không lỗi; vẫn phát tín hiệu delete_user"""
    env["answers"] = []
    u, _ = _user()
    fn(u)
    assert len(env["signals"]) == 1


def test_bb_04_teams_0(env):
    """Biên | Số đội = 0 (B) | Không | deactivate_user(user không đội) | Không gỡ đội nào; vẫn lưu và phát tín hiệu"""
    u, teams = _user(0)
    fn(u)
    assert teams == [] and u.save.called and len(env["signals"]) == 1


def test_bb_05_teams_2(env):
    """Cận biên | Số đội = 2 (B+2) | Không | deactivate_user(user 2 đội) | Gỡ người dùng khỏi cả 2 đội"""
    u, teams = _user(2)
    fn(u)
    for t in teams:
        t.members.remove.assert_called_once_with(u)
