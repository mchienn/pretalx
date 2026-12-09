"""IU-019 (mail_backend_for_event) — Bộ test Hộp đen.

Biến đầu vào: event.mail_settings["smtp_use_custom"] (bool), force_custom (bool), các thông số
SMTP. CustomSMTPBackend và mailers.default → stub. Không có biên số → chỉ phân hoạch.
nom: smtp_use_custom True, force_custom False, host "smtp.example.org", port 587, user "u",
password "p", use_tls True, use_ssl False.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.mail.domain import smtp as mod

DEFAULT = object()


@pytest.fixture(autouse=True)
def stubs(monkeypatch):
    monkeypatch.setattr(mod, "CustomSMTPBackend", lambda **kw: SimpleNamespace(**kw))
    monkeypatch.setattr(mod, "mailers", SimpleNamespace(default=DEFAULT))


def _event(custom=True):
    return SimpleNamespace(mail_settings={
        "smtp_use_custom": custom, "smtp_host": "smtp.example.org", "smtp_port": 587,
        "smtp_username": "u", "smtp_password": "p", "smtp_use_tls": True, "smtp_use_ssl": False,
    })


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: dùng SMTP riêng, không ép (P1) | Không | mail_backend_for_event(event(smtp_use_custom=True)) | CustomSMTPBackend(timeout=600, host="smtp.example.org", port=587, username="u", password="p", use_tls=True, use_ssl=False)"""
    b = mod.mail_backend_for_event(_event())
    assert vars(b) == {"timeout": 600, "host": "smtp.example.org", "port": 587, "username": "u", "password": "p", "use_tls": True, "use_ssl": False}


def test_bb_02_force_custom():
    """Phân hoạch | force_custom: P2 (True, sự kiện không bật SMTP riêng) | Không | mail_backend_for_event(event(smtp_use_custom=False), force_custom=True) | CustomSMTPBackend với timeout=10"""
    assert mod.mail_backend_for_event(_event(custom=False), force_custom=True).timeout == 10


def test_bb_03_global():
    """Phân hoạch | smtp_use_custom: P3 (False, không ép) | Không | mail_backend_for_event(event(smtp_use_custom=False)) | mailers.default"""
    assert mod.mail_backend_for_event(_event(custom=False)) is DEFAULT


def test_bb_04_both():
    """Phân hoạch | Cả hai: P4 (smtp_use_custom=True, force_custom=True) | Không | mail_backend_for_event(event(True), force_custom=True) | CustomSMTPBackend với timeout=10"""
    assert mod.mail_backend_for_event(_event(), force_custom=True).timeout == 10
