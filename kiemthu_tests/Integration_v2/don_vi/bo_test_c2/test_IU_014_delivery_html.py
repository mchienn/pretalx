"""IU-014 (delivery_html) — Bộ test Hộp trắng (C2), 4 nhánh.

delivery_html_body, get_template → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.mail.domain import render as mod


@pytest.fixture
def seen(monkeypatch):
    s = {}
    monkeypatch.setattr(mod, "delivery_html_body", lambda m: "B")
    monkeypatch.setattr(mod, "get_template", lambda n: SimpleNamespace(render=lambda c: (s.update(c), "H")[1]))
    return s


def test_c2_p1_no_event(seen):
    """L181→L185 (Sai) | delivery_html(mail(event=None, locale="en")) | "H"; signature None"""
    assert mod.delivery_html(SimpleNamespace(event=None, locale="en", subject="s")) == "H"
    assert seen["signature"] is None


def test_c2_p2_event_sig_prefix(seen):
    """L181→L182 (Đúng); L183→L184 (Đúng) | delivery_html(mail(event chữ ký "-- Ký tên")) | signature "Ký tên\""""
    ev = SimpleNamespace(mail_settings={"signature": "-- Ký tên"}, primary_color="#000")
    mod.delivery_html(SimpleNamespace(event=ev, locale="en", subject="s"))
    assert seen["signature"] == "Ký tên"


def test_c2_p3_event_sig_plain(seen):
    """L181→L182 (Đúng); L183→L185 (Sai) | delivery_html(mail(event chữ ký "Ký tên")) | signature "Ký tên\""""
    ev = SimpleNamespace(mail_settings={"signature": "Ký tên"}, primary_color="#000")
    mod.delivery_html(SimpleNamespace(event=ev, locale="en", subject="s"))
    assert seen["signature"] == "Ký tên"
