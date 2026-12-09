"""IU-023 (change_password) — Bộ test Hộp đen.

Biến đầu vào: user (email, locale), new_password (str), kết quả send_system_mail (stub: thành công /
ném lỗi). Hàm được gọi qua `__wrapped__` để bỏ decorator transaction.atomic của Django (không dùng
CSDL thật). Không có biên số → chỉ phân hoạch. nom: user email "a@x.org", locale "vi",
mật khẩu mới "Moi#2026".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.mail.template_phrases import PASSWORD_CHANGED_SUBJECT, PASSWORD_CHANGED_TEXT
from pretalx.person.domain import user as mod

change_password = mod.change_password.__wrapped__


@pytest.fixture
def mails(monkeypatch):
    m = {"sent": [], "fail": False}

    def fake_send(**kw):
        if m["fail"]:
            raise RuntimeError("mail lỗi")
        m["sent"].append(kw)

    monkeypatch.setattr(mod, "send_system_mail", fake_send)
    return m


def _user():
    return SimpleNamespace(email="a@x.org", locale="vi", pw_reset_token="t", pw_reset_time="x", set_password=MagicMock(), save=MagicMock(), log_action=MagicMock())


def test_bb_01_all_nom(mails):
    """Phân hoạch | All-nom (P1) | send_system_mail thành công | change_password(user(email="a@x.org", locale="vi"), "Moi#2026") | set_password("Moi#2026"); pw_reset_token/time = None; save(update_fields=["password", "pw_reset_token", "pw_reset_time"]); send_system_mail(subject=PASSWORD_CHANGED_SUBJECT, text=PASSWORD_CHANGED_TEXT, to="a@x.org", locale="vi", context_kwargs={"user": user}); log_action("pretalx.user.password.update")"""
    u = _user()
    change_password(u, "Moi#2026")
    u.set_password.assert_called_once_with("Moi#2026")
    assert u.pw_reset_token is None and u.pw_reset_time is None
    u.save.assert_called_once_with(update_fields=["password", "pw_reset_token", "pw_reset_time"])
    assert mails["sent"] == [{"subject": PASSWORD_CHANGED_SUBJECT, "text": PASSWORD_CHANGED_TEXT, "to": "a@x.org", "locale": "vi", "context_kwargs": {"user": u}}]
    u.log_action.assert_called_once_with("pretalx.user.password.update")


def test_bb_02_mail_error(mails):
    """Phân hoạch | send_system_mail: I1 (ném lỗi) | send_system_mail → RuntimeError | change_password(user, "Moi#2026") | RuntimeError truyền ra; không ghi nhật ký"""
    mails["fail"] = True
    u = _user()
    with pytest.raises(RuntimeError):
        change_password(u, "Moi#2026")
    u.log_action.assert_not_called()
