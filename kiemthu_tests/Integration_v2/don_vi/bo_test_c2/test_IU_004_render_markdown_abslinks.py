"""IU-004 (render_markdown_abslinks) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.common.templatetags.rich_text import render_markdown_abslinks


def test_c2_p1_single_path():
    """Đường duy nhất | render_markdown_abslinks("[a](https://x.org)") | href="https://x.org\""""
    assert 'href="https://x.org"' in render_markdown_abslinks("[a](https://x.org)")
