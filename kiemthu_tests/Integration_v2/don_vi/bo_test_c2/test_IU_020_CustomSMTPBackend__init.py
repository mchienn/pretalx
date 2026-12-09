"""IU-020 (CustomSMTPBackend.__init__) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.mail.smtp import CustomSMTPBackend


def test_c2_p1_single_path():
    """Đường duy nhất | CustomSMTPBackend(host="h", port=25) | alias "event", host "h", port 25"""
    b = CustomSMTPBackend(host="h", port=25)
    assert (b.alias, b.host, b.port) == ("event", "h", 25)
