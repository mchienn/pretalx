"""IU-003 (render_mail_body) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.common.templatetags.rich_text import render_mail_body


def test_c2_p1_single_path():
    """Đường duy nhất | render_mail_body("*a*") | HTML chứa "<em>a</em>\""""
    assert "<em>a</em>" in render_mail_body("*a*")
