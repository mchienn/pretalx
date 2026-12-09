"""IU-026 (reset_password) — Bộ test Hộp đen.

Biến đầu vào: user (email, locale), event (None / có), orga (bool), log_actor (None / User),
mail_text (None / rỗng / str). get_random_string, now, get_password_reset_url, send_system_mail
→ stub. Gọi qua `__wrapped__`. Biên: độ dài mail_text có biên B = 0 (rỗng → dùng mẫu mặc định):
xét {0, 1}. nom: event None, orga False, log_actor None, mail_text None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.mail.template_phrases import PASSWORD_RESET_SUBJECT, PASSWORD_RESET_TEXT
from pretalx.person.domain import user as mod

fn = mod.reset_password.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"sent": [], "url": []}
    monkeypatch.setattr(mod, "get_random_string", lambda n: "T" * n)
    monkeypatch.setattr(mod, "now", lambda: "NOW")

    def fake_url(user, *, event=None, orga=False):
        e["url"].append((event, orga))
        return "URL"

    monkeypatch.setattr(mod, "get_password_reset_url", fake_url)
    monkeypatch.setattr(mod, "send_system_mail", lambda **kw: e["sent"].append(kw))
    return e


def _user():
    return SimpleNamespace(email="a@x.org", locale="vi", save=MagicMock(), log_action=MagicMock())


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom (P1) | Không | reset_password(user(email="a@x.org", locale="vi")) | token = "T"*32; pw_reset_time = now(); save(update_fields=["pw_reset_token", "pw_reset_time"]); send_system_mail(subject=PASSWORD_RESET_SUBJECT, text=PASSWORD_RESET_TEXT, to="a@x.org", event=None, locale="vi", safe_extra_context={"url": "URL"}, context_kwargs={"user": user}); log_action(action="pretalx.user.password.reset", person=None, orga=False)"""
    u = _user()
    fn(u)
    assert u.pw_reset_token == "T" * 32 and u.pw_reset_time == "NOW"
    u.save.assert_called_once_with(update_fields=["pw_reset_token", "pw_reset_time"])
    assert env["sent"] == [{"subject": PASSWORD_RESET_SUBJECT, "text": PASSWORD_RESET_TEXT, "to": "a@x.org", "event": None, "locale": "vi", "safe_extra_context": {"url": "URL"}, "context_kwargs": {"user": u}}]
    u.log_action.assert_called_once_with(action="pretalx.user.password.reset", person=None, orga=False)


def test_bb_02_event_orga_actor(env):
    """Phân hoạch | event, orga, log_actor: P2 (có sự kiện, orga=True, có người thực hiện) | Không | reset_password(user, event=E, orga=True, log_actor=A) | get_password_reset_url(event=E, orga=True); mail có event=E; log_action(person=A, orga=True)"""
    u, ev, actor = _user(), object(), object()
    fn(u, event=ev, orga=True, log_actor=actor)
    assert env["url"] == [(ev, True)]
    assert env["sent"][0]["event"] is ev
    u.log_action.assert_called_once_with(action="pretalx.user.password.reset", person=actor, orga=True)


def test_bb_03_mail_text(env):
    """Phân hoạch | mail_text: P3 (nội dung riêng) | Không | reset_password(user, mail_text="Mẫu riêng {url}") | send_system_mail text = "Mẫu riêng {url}\""""
    fn(_user(), mail_text="Mẫu riêng {url}")
    assert env["sent"][0]["text"] == "Mẫu riêng {url}"


def test_bb_04_mail_text_len0(env):
    """Biên | Độ dài mail_text = 0 (B, "") | Không | reset_password(user, mail_text="") | send_system_mail text = PASSWORD_RESET_TEXT"""
    fn(_user(), mail_text="")
    assert env["sent"][0]["text"] == PASSWORD_RESET_TEXT


def test_bb_05_mail_text_len1(env):
    """Cận biên | Độ dài mail_text = 1 (B+1, "x") | Không | reset_password(user, mail_text="x") | send_system_mail text = "x\""""
    fn(_user(), mail_text="x")
    assert env["sent"][0]["text"] == "x"
