"""IU-011 (get_mail_context) — Bộ test Hộp đen.

Biến đầu vào: safe_extra_context (None / dict an toàn / chứa UrlString / chứa str thường),
kwargs (có/không event, submission, slot, user; giá trị None), slot của submission (đủ/thiếu
start-room), kết quả recipient_account (stub), phản hồi tín hiệu register_mail_placeholders
(stub, placeholder đơn hoặc danh sách). Số placeholder phản hồi có biên B = 0: xét {0, 1, 2}.
nom: không safe_extra_context, kwargs {event: E}, tín hiệu trả 1 placeholder "event_name"
yêu cầu ["event"].
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.utils.safestring import mark_safe
from urlman import UrlString

from pretalx.mail.domain import context as mod
from pretalx.mail.domain.context import MailContext

EVENT = SimpleNamespace(name="DemoCon")


def _ph(ident, required=("event",), account=False):
    return SimpleNamespace(identifier=ident, required_context=list(required), account_required=account)


@pytest.fixture
def env(monkeypatch):
    rec = {"responses": [(None, _ph("event_name"))], "account": object()}
    monkeypatch.setattr(mod, "register_mail_placeholders", SimpleNamespace(send=lambda sender: rec["responses"]))
    monkeypatch.setattr(mod, "recipient_account", lambda user: rec["account"])
    return rec


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: kwargs {event}, 1 placeholder đủ ngữ cảnh (P1) | tín hiệu → [event_name] | get_mail_context(event=E) | MailContext; placeholders gồm "event_name"; context_args = {"event": E}; values (ctx.context) = {}"""
    ctx = mod.get_mail_context(event=EVENT)
    assert isinstance(ctx, MailContext)
    assert set(ctx.placeholders) == {"event_name"}
    assert ctx.context_args == {"event": EVENT}
    assert ctx.context == {}


def test_bb_02_none_kwargs_dropped(env):
    """Phân hoạch | kwargs: P2 (có giá trị None) | Không | get_mail_context(event=E, user=None) | context_args = {"event": E}"""
    assert mod.get_mail_context(event=EVENT, user=None).context_args == {"event": EVENT}


def test_bb_03_safe_extra(env):
    """Phân hoạch | safe_extra_context: P3 (SafeString) | Không | get_mail_context(safe_extra_context={"code": mark_safe("ABC")}, event=E) | values (ctx.context) = {"code": "ABC"}"""
    ctx = mod.get_mail_context(safe_extra_context={"code": mark_safe("ABC")}, event=EVENT)
    assert ctx.context == {"code": "ABC"}


def test_bb_04_safe_extra_url(env):
    """Phân hoạch | safe_extra_context: P4 (UrlString) | Không | get_mail_context(safe_extra_context={"url": UrlString("https://x.example/r")}, event=E) | values (ctx.context)["url"] = "https://x.example/r\""""
    ctx = mod.get_mail_context(safe_extra_context={"url": UrlString("https://x.example/r")}, event=EVENT)
    assert ctx.context["url"] == "https://x.example/r"


def test_bb_05_unsafe_extra(env):
    """Phân hoạch | safe_extra_context: I1 (str thường) | Không | get_mail_context(safe_extra_context={"x": "plain"}, event=E) | Ném TypeError"""
    with pytest.raises(TypeError):
        mod.get_mail_context(safe_extra_context={"x": "plain"}, event=EVENT)


def test_bb_06_submission_slot_complete(env):
    """Phân hoạch | slot của submission: P5 (có start và room) | Không | get_mail_context(event=E, submission=S(slot đủ)) | context_args["slot"] là slot của S"""
    slot = SimpleNamespace(start="2026-06-15 10:00", room="R1")
    ctx = mod.get_mail_context(event=EVENT, submission=SimpleNamespace(slot=slot))
    assert ctx.context_args["slot"] is slot


def test_bb_07_submission_slot_incomplete(env):
    """Phân hoạch | slot của submission: P6 (thiếu room) | Không | get_mail_context(event=E, submission=S(slot thiếu room)) | context_args không có "slot\""""
    slot = SimpleNamespace(start="2026-06-15 10:00", room=None)
    ctx = mod.get_mail_context(event=EVENT, submission=SimpleNamespace(slot=slot))
    assert "slot" not in ctx.context_args


def test_bb_08_account_required_no_account(env):
    """Phân hoạch | recipient_account: P7 (None, placeholder cần tài khoản) | tín hiệu → [login(account_required, cần user)] | get_mail_context(event=E, user=U) | placeholders không có "login"; values (ctx.context)["login"] = \"\""""
    env["account"] = None
    env["responses"] = [(None, _ph("login", required=("user",), account=True))]
    ctx = mod.get_mail_context(event=EVENT, user=SimpleNamespace())
    assert "login" not in ctx.placeholders
    assert ctx.context == {"login": ""}


def test_bb_09_account_required_with_account(env):
    """Phân hoạch | recipient_account: P8 (có tài khoản) | tín hiệu → [login(account_required, cần user)] | get_mail_context(event=E, user=U) | placeholders có "login\""""
    env["responses"] = [(None, _ph("login", required=("user",), account=True))]
    ctx = mod.get_mail_context(event=EVENT, user=SimpleNamespace())
    assert "login" in ctx.placeholders


def test_bb_10_missing_required(env):
    """Phân hoạch | placeholder: P9 (thiếu ngữ cảnh bắt buộc) | tín hiệu → [speaker_name cần "submission"] | get_mail_context(event=E) | placeholders rỗng"""
    env["responses"] = [(None, _ph("speaker_name", required=("submission",)))]
    assert mod.get_mail_context(event=EVENT).placeholders == {}


def test_bb_11_count_0(env):
    """Biên | Số placeholder phản hồi = 0 (B) | tín hiệu → [] | get_mail_context(event=E) | placeholders = {}, values (ctx.context) = {}"""
    env["responses"] = []
    ctx = mod.get_mail_context(event=EVENT)
    assert ctx.placeholders == {} and ctx.context == {}


def test_bb_12_count_2_list(env):
    """Cận biên | Số placeholder phản hồi = 2 (B+2, dạng danh sách) | tín hiệu → [(r, [a, b])] | get_mail_context(event=E) | placeholders gồm "a" và "b\""""
    env["responses"] = [(None, [_ph("a"), _ph("b")])]
    assert set(mod.get_mail_context(event=EVENT).placeholders) == {"a", "b"}
