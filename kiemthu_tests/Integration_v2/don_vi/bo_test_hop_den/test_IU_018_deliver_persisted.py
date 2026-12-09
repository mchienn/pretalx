"""IU-018 (deliver_persisted) — Bộ test Hộp đen.

Biến đầu vào: mail.to (str / rỗng), danh sách speaker (mỗi speaker có/không email), reply_to,
cc, bcc (str / rỗng), event, prefixed_subject, attachments. delivery_text, delivery_html,
deliver_payload → stub. Biên: tổng số người nhận có biên B = 0: xét {0, 1, 2}.
nom: mail.to "a@x.org", 1 speaker có email "s@x.org", reply_to/cc/bcc rỗng.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.common.exceptions import SendMailException
from pretalx.mail.domain import smtp as mod


@pytest.fixture
def sent(monkeypatch):
    out = []
    monkeypatch.setattr(mod, "delivery_text", lambda mail: "TEXT")
    monkeypatch.setattr(mod, "delivery_html", lambda mail: "HTML")
    monkeypatch.setattr(mod, "deliver_payload", lambda **kw: out.append(kw))
    return out


class _Speakers:
    def __init__(self, items):
        self.items = items

    def select_related(self, *f):
        return list(self.items)


def _mail(to="a@x.org", speakers=(("S1", "s@x.org"),), reply_to="", cc="", bcc=""):
    return SimpleNamespace(
        pk=5, to=to, reply_to=reply_to, cc=cc, bcc=bcc, event="EV", prefixed_subject="[X] Tiêu đề",
        attachments=["f"], to_speakers=_Speakers([SimpleNamespace(code=c, effective_email=e) for c, e in speakers]),
    )


def test_bb_01_all_nom(sent):
    """Phân hoạch | All-nom (P1) | Không | deliver_persisted(mail(to="a@x.org", speaker s@x.org)) | deliver_payload(event="EV", to=["a@x.org", "s@x.org"], subject="[X] Tiêu đề", body="TEXT", html="HTML", reply_to=[], cc=[], bcc=[], attachments=["f"]); trả None"""
    assert mod.deliver_persisted(_mail()) is None
    assert sent == [{"event": "EV", "to": ["a@x.org", "s@x.org"], "subject": "[X] Tiêu đề", "body": "TEXT", "html": "HTML", "reply_to": [], "cc": [], "bcc": [], "attachments": ["f"]}]


def test_bb_02_speaker_without_email(sent):
    """Phân hoạch | speaker: P2 (không email) | Không | deliver_persisted(mail(to="a@x.org", speaker không email)) | deliver_payload to = ["a@x.org"]"""
    mod.deliver_persisted(_mail(speakers=(("S0", ""),)))
    assert sent[0]["to"] == ["a@x.org"]


def test_bb_03_reply_cc_bcc(sent):
    """Phân hoạch | reply_to/cc/bcc: P3 (danh sách phân tách dấu phẩy) | Không | deliver_persisted(mail(reply_to="r@x.org", cc="c1@x.org,c2@x.org", bcc="b@x.org")) | reply_to ["r@x.org"], cc ["c1@x.org", "c2@x.org"], bcc ["b@x.org"]"""
    mod.deliver_persisted(_mail(reply_to="r@x.org", cc="c1@x.org,c2@x.org", bcc="b@x.org"))
    assert (sent[0]["reply_to"], sent[0]["cc"], sent[0]["bcc"]) == (["r@x.org"], ["c1@x.org", "c2@x.org"], ["b@x.org"])


def test_bb_04_recipients_0(sent):
    """Biên | Số người nhận = 0 (B; to rỗng, speaker không email) | Không | deliver_persisted(mail(to="", speaker không email)) | Ném SendMailException "No reachable recipients for mail 5"; không gọi deliver_payload"""
    with pytest.raises(SendMailException, match="No reachable recipients for mail 5"):
        mod.deliver_persisted(_mail(to="", speakers=(("S0", ""),)))
    assert sent == []


def test_bb_05_recipients_1(sent):
    """Cận biên | Số người nhận = 1 (B+1; chỉ speaker) | Không | deliver_persisted(mail(to="", speaker s@x.org)) | deliver_payload to = ["s@x.org"]"""
    mod.deliver_persisted(_mail(to=""))
    assert sent[0]["to"] == ["s@x.org"]


def test_bb_06_recipients_2(sent):
    """Cận biên | Số người nhận = 2 (B+2; to có 2 địa chỉ, không speaker) | Không | deliver_persisted(mail(to="a@x.org,b@x.org", không speaker)) | deliver_payload to = ["a@x.org", "b@x.org"]"""
    mod.deliver_persisted(_mail(to="a@x.org,b@x.org", speakers=()))
    assert sent[0]["to"] == ["a@x.org", "b@x.org"]
