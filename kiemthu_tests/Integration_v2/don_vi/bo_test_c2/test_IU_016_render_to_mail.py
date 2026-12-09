"""IU-016 (render_to_mail) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 2 do khối try/except KeyError (cạnh ngoại lệ không phải nhánh của coverage.py). Vẫn phủ cả hai đường.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.common.exceptions import SendMailException
from pretalx.mail.domain import render as mod


@pytest.fixture
def fail(monkeypatch):
    f = {"on": False}

    def fmt(t, c, mode):
        if f["on"]:
            raise KeyError("x")
        return t

    monkeypatch.setattr(mod, "get_mail_context", lambda **kw: "CTX")
    monkeypatch.setattr(mod, "format_map", fmt)
    monkeypatch.setattr(mod, "render_mail_body", lambda h: "B")
    monkeypatch.setattr(mod, "QueuedMail", lambda **kw: SimpleNamespace(**kw))
    return f


def test_c2_p1_ok(fail):
    """Đường render thành công | render_to_mail(subject_template="s", text_template="t") | QueuedMail subject "s", text "t", text_html "B\""""
    m = mod.render_to_mail(subject_template="s", text_template="t")
    assert (m.subject, m.text, m.text_html) == ("s", "t", "B")


def test_c2_p2_keyerror(fail):
    """Đường ngoại lệ KeyError | render_to_mail(...), format_map ném KeyError | Ném SendMailException"""
    fail["on"] = True
    with pytest.raises(SendMailException):
        mod.render_to_mail(subject_template="s", text_template="t")
