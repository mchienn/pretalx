"""IU-020 (CustomSMTPBackend.__init__) — Bộ test Hộp đen.

Biến đầu vào: các tham số keyword host, port, username, password, use_tls, use_ssl, timeout.
Không có biên số được đặc tả → chỉ phân hoạch. nom: host "smtp.example.org", port 587,
username "u", password "p", use_tls True, use_ssl False, timeout 600.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

import pytest
from django.core.mail.exceptions import InvalidMailer

from pretalx.mail.smtp import CustomSMTPBackend

NOM = {"host": "smtp.example.org", "port": 587, "username": "u", "password": "p", "use_tls": True, "use_ssl": False, "timeout": 600}


def test_bb_01_all_nom():
    """Phân hoạch | All-nom (P1) | Không | CustomSMTPBackend(host="smtp.example.org", port=587, username="u", password="p", use_tls=True, use_ssl=False, timeout=600) | alias "event"; các thuộc tính đúng như truyền vào; chưa có kết nối (connection None)"""
    b = CustomSMTPBackend(**NOM)
    assert b.alias == "event"
    assert (b.host, b.port, b.username, b.password, b.use_tls, b.use_ssl, b.timeout) == ("smtp.example.org", 587, "u", "p", True, False, 600)
    assert b.connection is None


def test_bb_02_ssl():
    """Phân hoạch | use_tls/use_ssl: P2 (chỉ SSL, cổng 465) | Không | CustomSMTPBackend(…, port=465, use_tls=False, use_ssl=True) | use_ssl True, use_tls False, port 465"""
    b = CustomSMTPBackend(**{**NOM, "port": 465, "use_tls": False, "use_ssl": True})
    assert (b.use_ssl, b.use_tls, b.port) == (True, False, 465)


def test_bb_03_tls_and_ssl():
    """Phân hoạch | use_tls/use_ssl: I1 (cùng True) | Không | CustomSMTPBackend(…, use_tls=True, use_ssl=True) | Ném InvalidMailer (ImproperlyConfigured)"""
    with pytest.raises(InvalidMailer):
        CustomSMTPBackend(**{**NOM, "use_ssl": True})
