"""IU-016 (render_to_mail) — Bộ test Hộp đen.

Biến đầu vào: subject_template, text_template (str), event (None / có), locale (str / None),
safe_extra_context, context_kwargs (None / dict). Phụ thuộc get_mail_context, format_map,
render_mail_body, QueuedMail → stub ghi lại lời gọi. Biên: độ dài tiêu đề sau render, ngưỡng 200
→ xét {199, 200, 201}. nom: tiêu đề "Chào {name}", nội dung "Nội dung {name}", event None,
locale "vi", context_kwargs {"user": "U"}.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.common.exceptions import SendMailException
from pretalx.common.text.formatting import MODE_HTML, MODE_PLAIN, FormattedString
from pretalx.mail.domain import render as mod


@pytest.fixture
def rec(monkeypatch):
    r = {"ctx": [], "fmt": [], "fail": False}

    def fake_ctx(*, safe_extra_context=None, **kw):
        r["ctx"].append((safe_extra_context, kw))
        return "CTX"

    def fake_fmt(template, context, mode):
        r["fmt"].append((template, context, mode))
        if r["fail"]:
            raise KeyError("name")
        return f"{template}|{'P' if mode == MODE_PLAIN else 'H'}"

    monkeypatch.setattr(mod, "get_mail_context", fake_ctx)
    monkeypatch.setattr(mod, "format_map", fake_fmt)
    monkeypatch.setattr(mod, "render_mail_body", lambda html: "BODY<" + html + ">")
    monkeypatch.setattr(mod, "QueuedMail", lambda **kw: SimpleNamespace(**kw))
    return r


def _call(subject="Chào {name}", **kw):
    args = {"text_template": "Nội dung {name}", "locale": "vi", "context_kwargs": {"user": "U"}}
    args.update(kw)
    return mod.render_to_mail(subject_template=subject, **args)


def test_bb_01_all_nom(rec):
    """Phân hoạch | All-nom (P1) | Không | render_to_mail(subject_template="Chào {name}", text_template="Nội dung {name}", locale="vi", context_kwargs={"user": "U"}) | QueuedMail(event=None, subject="Chào {name}|P" kiểu FormattedString, text="Nội dung {name}|P", text_html="BODY<Nội dung {name}|H>", locale="vi"); get_mail_context(None, user="U", event=None)"""
    m = _call()
    assert m.subject == "Chào {name}|P" and isinstance(m.subject, FormattedString)
    assert (m.text, m.text_html, m.locale, m.event) == ("Nội dung {name}|P", "BODY<Nội dung {name}|H>", "vi", None)
    assert rec["ctx"] == [(None, {"user": "U", "event": None})]
    assert [f[2] for f in rec["fmt"]] == [MODE_PLAIN, MODE_PLAIN, MODE_HTML]


def test_bb_02_event_and_extra(rec):
    """Phân hoạch | event, safe_extra_context: P2 (có) | Không | render_to_mail(…, event=E, safe_extra_context={"url": "u"}) | get_mail_context nhận safe_extra_context {"url": "u"} và event=E; mail.event = E"""
    ev = object()
    m = _call(event=ev, safe_extra_context={"url": "u"})
    assert rec["ctx"] == [({"url": "u"}, {"user": "U", "event": ev})]
    assert m.event is ev


def test_bb_03_context_kwargs_none(rec):
    """Phân hoạch | context_kwargs: P3 (None) | Không | render_to_mail(…, context_kwargs=None) | get_mail_context chỉ nhận event=None"""
    _call(context_kwargs=None)
    assert rec["ctx"] == [(None, {"event": None})]


def test_bb_04_keyerror(rec):
    """Phân hoạch | Mẫu: I1 (placeholder không tồn tại → format_map ném KeyError) | format_map → KeyError | render_to_mail(…) | Ném SendMailException chứa "Experienced KeyError when rendering email text\""""
    rec["fail"] = True
    with pytest.raises(SendMailException, match="Experienced KeyError when rendering email text"):
        _call()


def test_bb_05_subject_199(rec):
    """Cận biên | Độ dài tiêu đề sau render = 199 (B-1) | format_map thêm "|P" | render_to_mail(subject_template="a"*197) | subject giữ nguyên (199 ký tự)"""
    assert len(_call(subject="a" * 197).subject) == 199


def test_bb_06_subject_200(rec):
    """Biên | Độ dài tiêu đề sau render = 200 (B) | format_map thêm "|P" | render_to_mail(subject_template="a"*198) | subject giữ nguyên (200 ký tự)"""
    assert _call(subject="a" * 198).subject == "a" * 198 + "|P"


def test_bb_07_subject_201(rec):
    """Cận biên | Độ dài tiêu đề sau render = 201 (B+1) | format_map thêm "|P" | render_to_mail(subject_template="a"*199) | subject = "a"*198 + "…" (199 ký tự)"""
    assert _call(subject="a" * 199).subject == "a" * 198 + "…"
