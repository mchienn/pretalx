"""IU-011 (get_mail_context) — Bộ test Hộp trắng (C2), 14 nhánh.

register_mail_placeholders, recipient_account → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest
from django.utils.safestring import mark_safe

from pretalx.mail.domain import context as mod


def _ph(ident, required=("event",), account=False):
    return SimpleNamespace(identifier=ident, required_context=list(required), account_required=account)


@pytest.fixture
def env(monkeypatch):
    e = {"responses": [], "account": None}
    monkeypatch.setattr(mod, "register_mail_placeholders", SimpleNamespace(send=lambda sender: e["responses"]))
    monkeypatch.setattr(mod, "recipient_account", lambda u: e["account"])
    return e


def test_c2_p1_no_submission_no_responses(env):
    """L102→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) | get_mail_context(event=E), tín hiệu → [] | placeholders = {}, context_args = {"event": E}"""
    ctx = mod.get_mail_context(event="E")
    assert ctx.placeholders == {} and ctx.context_args == {"event": "E"}


def test_c2_p2_full(env):
    """L102→L103 (Đúng); L104→L105 (Đúng); L109→L110 (lặp); L113→L114 (lặp); L114→L115 (Đúng); L115→L116 (Đúng); L115→L118 (Sai); L114→L113 (Sai); L113→L109 (thoát vòng lặp); L119→L120 (Đúng) | get_mail_context(safe_extra_context={"k": mark_safe("v")}, event=E, submission=S(slot đủ), user=U); recipient_account → None; tín hiệu → [(r, [login(account, user), name(event), need_x(x)])] | values {"login": "", "k": "v"}; placeholders gồm "name"; context_args có "slot\""""
    slot = SimpleNamespace(start=1, room="R")
    env["responses"] = [(None, [_ph("login", ("user",), True), _ph("name"), _ph("need_x", ("x",))])]
    ctx = mod.get_mail_context(safe_extra_context={"k": mark_safe("v")}, event="E", submission=SimpleNamespace(slot=slot), user="U")
    assert ctx.context == {"login": "", "k": "v"}
    assert set(ctx.placeholders) == {"name"}
    assert ctx.context_args["slot"] is slot


def test_c2_p3_slot_incomplete(env):
    """L102→L103 (Đúng); L104→L106 (Sai) | get_mail_context(event=E, submission=S(slot None)) | context_args không có "slot\""""
    ctx = mod.get_mail_context(event="E", submission=SimpleNamespace(slot=None))
    assert "slot" not in ctx.context_args
