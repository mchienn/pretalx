"""IU-004 (render_markdown_abslinks) — Bộ test Hộp đen.

Biến đầu vào: `text` (str markdown). Độ dài chuỗi có biên B = 0: xét {0, 1}.
nom: "Xem [trang](https://example.com/a)".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from pretalx.common.templatetags.rich_text import render_markdown_abslinks


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: liên kết markdown tuyệt đối (P1) | Không | render_markdown_abslinks("Xem [trang](https://example.com/a)") | Thẻ <a> có href="https://example.com/a", không có "/redirect/\""""
    out = render_markdown_abslinks("Xem [trang](https://example.com/a)")
    assert 'href="https://example.com/a"' in out
    assert "/redirect/" not in out


def test_bb_02_bare_url():
    """Phân hoạch | text: P2 (URL trần) | Không | render_markdown_abslinks("Vào https://example.org nhé") | Có liên kết tới "https://example.org", không có "/redirect/\""""
    out = render_markdown_abslinks("Vào https://example.org nhé")
    assert 'href="https://example.org"' in out
    assert "/redirect/" not in out


def test_bb_03_dangerous_tag():
    """Phân hoạch | text: P3 (thẻ nguy hiểm) | Không | render_markdown_abslinks("<script>x()</script>") | Không chứa "<script>\""""
    assert "<script>" not in render_markdown_abslinks("<script>x()</script>")


def test_bb_04_len_0():
    """Biên | Độ dài text = 0 (B) | Không | render_markdown_abslinks("") | "\""""
    assert render_markdown_abslinks("") == ""


def test_bb_05_len_1():
    """Cận biên | Độ dài text = 1 (B+1) | Không | render_markdown_abslinks("y") | HTML chứa "y\""""
    assert "y" in render_markdown_abslinks("y")
