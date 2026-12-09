"""IU-012 (save_draft) — Bộ test Hộp trắng (C2), 16 nhánh.

Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from pretalx.mail.domain.queue import save_draft


def _mail(to=""):
    return SimpleNamespace(subject="S", to=to, attachments=None, save=MagicMock(),
                           to_speakers=SimpleNamespace(add=MagicMock()), submissions=SimpleNamespace(add=MagicMock()))


def _sp(email):
    return SimpleNamespace(code="C", effective_email=email, log_action=MagicMock())


def test_c2_p1_no_recipients():
    """L31→L44 (Sai); L44→L46 (Sai); L46→L47 (Đúng) | save_draft(mail(to="")) | None; không lưu"""
    mail = _mail()
    assert save_draft(mail) is None
    mail.save.assert_not_called()


def test_c2_p2_speakers_mixed_attachments_submissions():
    """L31→L32 (Đúng); L33→L34 (lặp); L34→L35 (Đúng); L34→L33 (Sai); L33→L43 (thoát vòng lặp); L44→L46 (Sai); L46→L48 (Sai); L48→L49 (Đúng); L55→L56 (Đúng); L57→L58 (Đúng) | save_draft(mail(to=""), to_speakers=[sp(""), sp("a@x")], submissions=["S1"], attachments=["f"]) | Trả mail; to_speakers.add(sp_a); submissions.add("S1"); attachments ["f"]"""
    mail, s0, s1 = _mail(), _sp(""), _sp("a@x")
    assert save_draft(mail, to_speakers=[s0, s1], submissions=["S1"], attachments=["f"]) is mail
    mail.to_speakers.add.assert_called_once_with(s1)
    mail.submissions.add.assert_called_once_with("S1")
    assert mail.attachments == ["f"]
    s0.log_action.assert_called_once()


def test_c2_p3_to_only():
    """L31→L44 (Sai); L44→L45 (Đúng); L46→L48 (Sai); L48→L54 (Sai); L55→L57 (Sai); L57→L59 (Sai) | save_draft(mail, to="b@x") | Trả mail; mail.to = "b@x"; không add speaker/submission"""
    mail = _mail()
    assert save_draft(mail, to="b@x") is mail
    assert mail.to == "b@x"
    mail.to_speakers.add.assert_not_called()
    mail.submissions.add.assert_not_called()
