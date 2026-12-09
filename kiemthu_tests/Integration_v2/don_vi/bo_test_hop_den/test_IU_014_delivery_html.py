"""IU-014 (delivery_html) — Bộ test Hộp đen.

Biến đầu vào: mail.event (None / có), chữ ký (có tiền tố "-- " / không), primary_color (có / rỗng),
mail.locale (RTL / không), mail.subject. delivery_html_body và get_template được thay bằng stub
ghi lại ngữ cảnh render. Không biến nào có biên số → chỉ phân hoạch.
nom: event có chữ ký "Ban tổ chức", màu "#112233", locale "vi", subject "Xin chào".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.conf import settings

from pretalx.mail.domain import render as mod


@pytest.fixture
def ctx(monkeypatch):
    seen = {}
    monkeypatch.setattr(mod, "delivery_html_body", lambda mail: "<p>BODY</p>")

    def fake_get_template(name):
        seen["template"] = name
        return SimpleNamespace(render=lambda c: (seen.update(context=c), "HTML")[1])

    monkeypatch.setattr(mod, "get_template", fake_get_template)
    return seen


def _mail(event="default", locale="vi"):
    if event == "default":
        event = SimpleNamespace(mail_settings={"signature": "Ban tổ chức"}, primary_color="#112233")
    return SimpleNamespace(event=event, locale=locale, subject="Xin chào")


def test_bb_01_all_nom(ctx):
    """Phân hoạch | All-nom (P1) | Không | delivery_html(mail(event có, chữ ký "Ban tổ chức", màu "#112233", locale "vi")) | "HTML" render từ "mail/mailwrapper.html"; body "<p>BODY</p>", color "#112233", signature "Ban tổ chức", rtl False, subject "Xin chào\""""
    mail = _mail()
    assert mod.delivery_html(mail) == "HTML"
    c = ctx["context"]
    assert ctx["template"] == "mail/mailwrapper.html"
    assert (c["body"], c["color"], c["signature"], c["rtl"], c["subject"], c["locale"]) == ("<p>BODY</p>", "#112233", "Ban tổ chức", False, "Xin chào", "vi")
    assert c["event"] is mail.event


def test_bb_02_event_none(ctx):
    """Phân hoạch | event: P2 (None) | Không | delivery_html(mail(event=None)) | signature None; color = settings.DEFAULT_EVENT_PRIMARY_COLOR"""
    mod.delivery_html(_mail(event=None))
    assert ctx["context"]["signature"] is None
    assert ctx["context"]["color"] == settings.DEFAULT_EVENT_PRIMARY_COLOR


def test_bb_03_signature_prefix(ctx):
    """Phân hoạch | Chữ ký: P3 (có tiền tố "-- ") | Không | delivery_html(mail(chữ ký "  -- Ban tổ chức  ")) | signature "Ban tổ chức\""""
    ev = SimpleNamespace(mail_settings={"signature": "  -- Ban tổ chức  "}, primary_color="#112233")
    mod.delivery_html(_mail(event=ev))
    assert ctx["context"]["signature"] == "Ban tổ chức"


def test_bb_04_no_color(ctx):
    """Phân hoạch | primary_color: P4 (rỗng) | Không | delivery_html(mail(màu "")) | color = settings.DEFAULT_EVENT_PRIMARY_COLOR"""
    ev = SimpleNamespace(mail_settings={"signature": "x"}, primary_color="")
    mod.delivery_html(_mail(event=ev))
    assert ctx["context"]["color"] == settings.DEFAULT_EVENT_PRIMARY_COLOR


def test_bb_05_rtl(ctx):
    """Phân hoạch | locale: P5 (RTL "ar") | Không | delivery_html(mail(locale="ar")) | rtl True"""
    mod.delivery_html(_mail(locale="ar"))
    assert ctx["context"]["rtl"] is True
