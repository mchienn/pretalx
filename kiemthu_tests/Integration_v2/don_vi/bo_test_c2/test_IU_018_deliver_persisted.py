"""IU-018 (deliver_persisted) — Bộ test Hộp trắng (C2), 6 nhánh.

delivery_text, delivery_html, deliver_payload → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.common.exceptions import SendMailException
from pretalx.mail.domain import smtp as mod


@pytest.fixture
def sent(monkeypatch):
    out = []
    monkeypatch.setattr(mod, "delivery_text", lambda m: "T")
    monkeypatch.setattr(mod, "delivery_html", lambda m: "H")
    monkeypatch.setattr(mod, "deliver_payload", lambda **kw: out.append(kw))
    return out


def _mail(to, speakers):
    sps = [SimpleNamespace(code=c, effective_email=e) for c, e in speakers]
    return SimpleNamespace(pk=1, to=to, reply_to="", cc="", bcc="", event=None, prefixed_subject="S", attachments=None,
                           to_speakers=SimpleNamespace(select_related=lambda *f: sps))


def test_c2_p1_no_recipients(sent):
    """L250→L259 (thoát vòng lặp); L259→L260 (Đúng) | deliver_persisted(mail(to="", không speaker)) | Ném SendMailException"""
    with pytest.raises(SendMailException):
        mod.deliver_persisted(_mail("", []))
    assert sent == []


def test_c2_p2_speakers_mixed(sent):
    """L250→L251 (lặp); L251→L252 (Đúng); L251→L254 (Sai); L250→L259 (thoát vòng lặp); L259→L264 (Sai) | deliver_persisted(mail(to="", speaker có email "s@x", speaker không email)) | deliver_payload to ["s@x"]"""
    mod.deliver_persisted(_mail("", [("A", "s@x"), ("B", "")]))
    assert sent[0]["to"] == ["s@x"]
