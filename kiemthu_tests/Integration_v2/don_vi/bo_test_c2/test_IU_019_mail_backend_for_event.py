"""IU-019 (mail_backend_for_event) — Bộ test Hộp trắng (C2), 2 nhánh.

CustomSMTPBackend, mailers → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.mail.domain import smtp as mod

DEFAULT = object()
SETTINGS = {"smtp_host": "h", "smtp_port": 25, "smtp_username": "u", "smtp_password": "p", "smtp_use_tls": False, "smtp_use_ssl": False}


@pytest.fixture(autouse=True)
def stubs(monkeypatch):
    monkeypatch.setattr(mod, "CustomSMTPBackend", lambda **kw: SimpleNamespace(**kw))
    monkeypatch.setattr(mod, "mailers", SimpleNamespace(default=DEFAULT))


def test_c2_p1_custom():
    """L46→L47 (Đúng) | mail_backend_for_event(event(smtp_use_custom=True)) | CustomSMTPBackend(timeout=600, host="h", …)"""
    b = mod.mail_backend_for_event(SimpleNamespace(mail_settings={**SETTINGS, "smtp_use_custom": True}))
    assert b.timeout == 600 and b.host == "h"


def test_c2_p2_default():
    """L46→L57 (Sai) | mail_backend_for_event(event(smtp_use_custom=False)) | mailers.default"""
    assert mod.mail_backend_for_event(SimpleNamespace(mail_settings={**SETTINGS, "smtp_use_custom": False})) is DEFAULT
