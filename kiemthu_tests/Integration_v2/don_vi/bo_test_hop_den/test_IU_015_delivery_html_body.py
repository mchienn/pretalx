"""IU-015 (delivery_html_body) — Bộ test Hộp đen.

Biến đầu vào: mail.text_html (str / rỗng / None), mail.text (str). render_markdown_abslinks là
phụ thuộc → stub. Độ dài text_html có biên B = 0: xét {0, 1} (rỗng vẫn khác None).
nom: text_html "<p>Đã render</p>", text "**md**".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.utils.safestring import SafeString

from pretalx.mail.domain import render as mod


@pytest.fixture
def calls(monkeypatch):
    seen = []
    monkeypatch.setattr(mod, "render_markdown_abslinks", lambda text: (seen.append(text), "MD:" + text)[1])
    return seen


def test_bb_01_all_nom(calls):
    """Phân hoạch | All-nom: text_html có (P1) | Không | delivery_html_body(mail(text_html="<p>Đã render</p>", text="**md**")) | SafeString "<p>Đã render</p>"; không gọi render_markdown_abslinks"""
    out = mod.delivery_html_body(SimpleNamespace(text_html="<p>Đã render</p>", text="**md**"))
    assert out == "<p>Đã render</p>" and isinstance(out, SafeString)
    assert calls == []


def test_bb_02_text_html_none(calls):
    """Phân hoạch | text_html: P2 (None) | Không | delivery_html_body(mail(text_html=None, text="**md**")) | "MD:**md**" (kết quả render_markdown_abslinks(text))"""
    assert mod.delivery_html_body(SimpleNamespace(text_html=None, text="**md**")) == "MD:**md**"
    assert calls == ["**md**"]


def test_bb_03_len_0(calls):
    """Biên | Độ dài text_html = 0 (B, chuỗi rỗng) | Không | delivery_html_body(mail(text_html="", text="**md**")) | SafeString ""; không gọi render_markdown_abslinks"""
    out = mod.delivery_html_body(SimpleNamespace(text_html="", text="**md**"))
    assert out == "" and isinstance(out, SafeString) and calls == []


def test_bb_04_len_1(calls):
    """Cận biên | Độ dài text_html = 1 (B+1) | Không | delivery_html_body(mail(text_html="x", text="**md**")) | SafeString "x\""""
    assert mod.delivery_html_body(SimpleNamespace(text_html="x", text="**md**")) == "x"
