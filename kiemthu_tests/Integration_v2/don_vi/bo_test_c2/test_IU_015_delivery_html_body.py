"""IU-015 (delivery_html_body) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 2 nhưng dòng `return mark_safe(...)` có `# noqa` nên coverage.py không tính nhánh. Vẫn phủ cả hai đường.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

from pretalx.mail.domain import render as mod


def test_c2_p1_prerendered(monkeypatch):
    """Đường text_html có sẵn (dòng bị loại khỏi đo) | delivery_html_body(mail(text_html="<p>x</p>")) | "<p>x</p>\""""
    monkeypatch.setattr(mod, "render_markdown_abslinks", lambda t: "MD")
    assert mod.delivery_html_body(SimpleNamespace(text_html="<p>x</p>", text="t")) == "<p>x</p>"


def test_c2_p2_fallback(monkeypatch):
    """Đường dự phòng | delivery_html_body(mail(text_html=None, text="t")) | "MD" (render_markdown_abslinks)"""
    monkeypatch.setattr(mod, "render_markdown_abslinks", lambda t: "MD")
    assert mod.delivery_html_body(SimpleNamespace(text_html=None, text="t")) == "MD"
