"""IU-012 (save_draft) — Bộ test Hộp đen.

Biến đầu vào: mail.to ban đầu (rỗng / có), to (None / chuỗi), to_speakers (None / danh sách;
mỗi speaker có/không email), submissions (None / danh sách), attachments (None / danh sách).
Biên: số speaker có email trong to_speakers có biên B = 0 (không còn người nhận): xét {0, 1, 2}.
nom: mail.to = "", to = "a@example.org", to_speakers None, submissions None, attachments None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from pretalx.mail.domain.queue import save_draft


def _mail(to=""):
    return SimpleNamespace(
        subject="Tiêu đề", to=to, attachments=None,
        save=MagicMock(), to_speakers=SimpleNamespace(add=MagicMock()),
        submissions=SimpleNamespace(add=MagicMock()),
    )


def _speaker(code, email):
    return SimpleNamespace(code=code, effective_email=email, log_action=MagicMock())


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: to là chuỗi, không speaker (P1) | Không | save_draft(mail(to=""), to="a@example.org") | Trả mail; mail.to = "a@example.org"; save(force_insert=True) 1 lần"""
    mail = _mail()
    assert save_draft(mail, to="a@example.org") is mail
    assert mail.to == "a@example.org"
    mail.save.assert_called_once_with(force_insert=True)


def test_bb_02_to_none_keep_existing():
    """Phân hoạch | to: P2 (None, mail.to đã có) | mail.to = "b@example.org" | save_draft(mail(to="b@example.org")) | Trả mail; mail.to giữ "b@example.org\""""
    mail = _mail(to="b@example.org")
    assert save_draft(mail) is mail and mail.to == "b@example.org"


def test_bb_03_no_recipient():
    """Phân hoạch | Người nhận: I1 (mail.to rỗng, to None, không speaker) | Không | save_draft(mail(to="")) | Trả None; không gọi save"""
    mail = _mail()
    assert save_draft(mail) is None
    mail.save.assert_not_called()


def test_bb_04_attachments():
    """Phân hoạch | attachments: P3 (danh sách) | Không | save_draft(mail, to="a@example.org", attachments=[{"name": "f.pdf"}]) | mail.attachments = [{"name": "f.pdf"}]"""
    mail = _mail()
    save_draft(mail, to="a@example.org", attachments=[{"name": "f.pdf"}])
    assert mail.attachments == [{"name": "f.pdf"}]


def test_bb_05_submissions():
    """Phân hoạch | submissions: P4 (danh sách 2 đề xuất) | Không | save_draft(mail, to="a@example.org", submissions=[s1, s2]) | mail.submissions.add(s1, s2)"""
    mail = _mail()
    save_draft(mail, to="a@example.org", submissions=["s1", "s2"])
    mail.submissions.add.assert_called_once_with("s1", "s2")


def test_bb_06_speakers_0_with_email():
    """Biên | Số speaker có email = 0 (B; 1 speaker không email, mail.to rỗng) | Không | save_draft(mail(to=""), to_speakers=[sp(email="")]) | Trả None; speaker ghi nhật ký "pretalx.mail.skipped" (orga=True, data {"subject": "Tiêu đề"}); không lưu"""
    mail, sp = _mail(), _speaker("AAA", "")
    assert save_draft(mail, to_speakers=[sp]) is None
    sp.log_action.assert_called_once_with("pretalx.mail.skipped", orga=True, data={"subject": "Tiêu đề"})
    mail.save.assert_not_called()


def test_bb_07_speakers_1_with_email():
    """Cận biên | Số speaker có email = 1 (B+1) | Không | save_draft(mail(to=""), to_speakers=[sp1(email="s1@example.org")]) | Trả mail; to_speakers.add(sp1)"""
    mail, sp = _mail(), _speaker("S1", "s1@example.org")
    assert save_draft(mail, to_speakers=[sp]) is mail
    mail.to_speakers.add.assert_called_once_with(sp)


def test_bb_08_speakers_2_mixed():
    """Cận biên | Số speaker có email = 2 (B+2, kèm 1 speaker không email) | Không | save_draft(mail(to=""), to_speakers=(sp1, sp_no_mail, sp2)) | Trả mail; to_speakers.add(sp1, sp2); sp_no_mail ghi nhật ký skipped"""
    mail = _mail()
    s1, s0, s2 = _speaker("S1", "s1@x.org"), _speaker("S0", None), _speaker("S2", "s2@x.org")
    assert save_draft(mail, to_speakers=(s1, s0, s2)) is mail
    mail.to_speakers.add.assert_called_once_with(s1, s2)
    s0.log_action.assert_called_once()
    s1.log_action.assert_not_called()
