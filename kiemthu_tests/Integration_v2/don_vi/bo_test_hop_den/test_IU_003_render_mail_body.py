"""IU-003 (render_mail_body) — Bộ test Hộp đen.

Biến đầu vào: `text` (str markdown). Biến độ dài chuỗi có biên B = 0 (rỗng): xét {0, 1}
(độ dài -1 bất khả thi). nom: "Xin chào **Nam**" (độ dài 16).
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from pretalx.common.templatetags.rich_text import render_mail_body


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: markdown thường (P1) | Không | render_mail_body("Xin chào **Nam**") | HTML chứa "<strong>Nam</strong>\""""
    assert "<strong>Nam</strong>" in render_mail_body("Xin chào **Nam**")


def test_bb_02_dangerous_tag():
    """Phân hoạch | text: P2 (có thẻ nguy hiểm) | Không | render_mail_body("a<script>alert(1)</script>") | Kết quả không chứa thẻ "<script>\""""
    assert "<script>" not in render_mail_body("a<script>alert(1)</script>")


def test_bb_03_len_0():
    """Biên | Độ dài text = 0 (B) | Không | render_mail_body("") | "" (chuỗi rỗng)"""
    assert render_mail_body("") == ""


def test_bb_04_len_1():
    """Cận biên | Độ dài text = 1 (B+1) | Không | render_mail_body("x") | HTML chứa "x\""""
    assert "x" in render_mail_body("x")
