"""IU-017 (send_system_mail) — Bộ test Hộp đen.

Biến đầu vào: subject, text, to (str), event, locale, context_kwargs, safe_extra_context (tuỳ chọn).
Phụ thuộc render_to_mail và send_transient → stub. Không biến nào có biên số → chỉ phân hoạch.
nom: subject "Đặt lại mật khẩu", text "Nhấn {url}", to "a@example.org", các tham số tuỳ chọn None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.mail.domain import send as mod


@pytest.fixture
def rec(monkeypatch):
    r = {"render": [], "send": [], "fail": False}

    def fake_render(**kw):
        r["render"].append(kw)
        if r["fail"]:
            raise RuntimeError("render lỗi")
        return SimpleNamespace(to=None)

    monkeypatch.setattr(mod, "render_to_mail", fake_render)
    monkeypatch.setattr(mod, "send_transient", lambda mail, **kw: r["send"].append((mail, kw)))
    return r


def test_bb_01_all_nom(rec):
    """Phân hoạch | All-nom (P1) | Không | send_system_mail(subject="Đặt lại mật khẩu", text="Nhấn {url}", to="a@example.org") | render_to_mail(subject_template, text_template, event=None, locale=None, context_kwargs=None, safe_extra_context=None); send_transient(mail có to="a@example.org", force_global_backend=True); trả None"""
    assert mod.send_system_mail(subject="Đặt lại mật khẩu", text="Nhấn {url}", to="a@example.org") is None
    assert rec["render"] == [{"subject_template": "Đặt lại mật khẩu", "text_template": "Nhấn {url}", "event": None, "locale": None, "context_kwargs": None, "safe_extra_context": None}]
    mail, kw = rec["send"][0]
    assert mail.to == "a@example.org" and kw == {"force_global_backend": True}


def test_bb_02_all_optional(rec):
    """Phân hoạch | Tham số tuỳ chọn: P2 (đều có) | Không | send_system_mail(…, event=E, locale="vi", context_kwargs={"user": U}, safe_extra_context={"url": u}) | render_to_mail nhận đúng các giá trị đó; send_transient vẫn force_global_backend=True"""
    ev = object()
    mod.send_system_mail(subject="s", text="t", to="a@example.org", event=ev, locale="vi", context_kwargs={"user": "U"}, safe_extra_context={"url": "u"})
    r = rec["render"][0]
    assert (r["event"], r["locale"], r["context_kwargs"], r["safe_extra_context"]) == (ev, "vi", {"user": "U"}, {"url": "u"})
    assert rec["send"][0][1] == {"force_global_backend": True}


def test_bb_03_render_error(rec):
    """Phân hoạch | render_to_mail: I1 (ném lỗi) | render_to_mail → RuntimeError | send_system_mail(…) | RuntimeError được truyền ra; không gọi send_transient"""
    rec["fail"] = True
    with pytest.raises(RuntimeError):
        mod.send_system_mail(subject="s", text="t", to="a@example.org")
    assert rec["send"] == []
