"""IU-013 (build_trusted_mail) — Bộ test Hộp đen.

Biến đầu vào: event (None), to (str / None), subject (str, độ dài), text (str), locale (str / None).
Biên: độ dài subject, ngưỡng 200 ký tự → xét {199, 200, 201}. nom: subject "Mời bạn gửi đề xuất"
(19 ký tự), to "a@example.org", text "Nội dung", locale "vi", event None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from django.utils.safestring import SafeString

from pretalx.mail.domain.render import build_trusted_mail
from pretalx.mail.models import QueuedMail


def _call(subject="Mời bạn gửi đề xuất", to="a@example.org", locale="vi"):
    return build_trusted_mail(event=None, to=to, subject=subject, text="Nội dung", locale=locale)


def test_bb_01_all_nom():
    """Phân hoạch | All-nom (P1) | Không | build_trusted_mail(event=None, to="a@example.org", subject="Mời bạn gửi đề xuất", text="Nội dung", locale="vi") | QueuedMail chưa lưu; to, subject, text, locale đúng như vào; subject và text là SafeString; text_html None"""
    m = _call()
    assert isinstance(m, QueuedMail) and m.pk is None
    assert (m.to, m.subject, m.text, m.locale) == ("a@example.org", "Mời bạn gửi đề xuất", "Nội dung", "vi")
    assert isinstance(m.subject, SafeString) and isinstance(m.text, SafeString)
    assert m.text_html is None


def test_bb_02_to_none_locale_none():
    """Phân hoạch | to, locale: P2 (None) | Không | build_trusted_mail(event=None, to=None, subject=…, text=…, locale=None) | to = None, locale = None"""
    m = _call(to=None, locale=None)
    assert m.to is None and m.locale is None


def test_bb_03_subject_199():
    """Cận biên | Độ dài subject = 199 (B-1) | Không | build_trusted_mail(subject="a"*199, …) | subject giữ nguyên 199 ký tự"""
    assert _call(subject="a" * 199).subject == "a" * 199


def test_bb_04_subject_200():
    """Biên | Độ dài subject = 200 (B) | Không | build_trusted_mail(subject="a"*200, …) | subject giữ nguyên 200 ký tự"""
    assert _call(subject="a" * 200).subject == "a" * 200


def test_bb_05_subject_201():
    """Cận biên | Độ dài subject = 201 (B+1) | Không | build_trusted_mail(subject="a"*201, …) | subject = "a"*198 + "…" (199 ký tự)"""
    assert _call(subject="a" * 201).subject == "a" * 198 + "…"
