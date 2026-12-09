"""IU-031 (send_access_code) — Bộ test Hộp trắng (C2), 2 nhánh.

speaker_by_email, build_trusted_mail, save_draft, send_draft, get_language → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.mail.enums import QueuedMailStates
from pretalx.submission.domain import access_code as mod


@pytest.fixture
def state(monkeypatch):
    s = {"after": QueuedMailStates.DRAFT}

    def build(**kw):
        mail = SimpleNamespace(state=QueuedMailStates.DRAFT)
        mail.refresh_from_db = lambda fields: setattr(mail, "state", s["after"])
        return mail

    monkeypatch.setattr(mod, "speaker_by_email", lambda ev, email: None)
    monkeypatch.setattr(mod, "build_trusted_mail", build)
    monkeypatch.setattr(mod, "save_draft", lambda mail, to_speakers=None: None)
    monkeypatch.setattr(mod, "send_draft", lambda mail, requestor=None: None)
    monkeypatch.setattr(mod, "get_language", lambda: "en")
    return s


def _call(code):
    return mod.send_access_code(code, user="U", recipient="r@x", subject="s", text="t")


def test_c2_p1_still_draft(state):
    """L74→L75 (Đúng) | send_access_code(...), mail vẫn DRAFT | False"""
    code = SimpleNamespace(event="E", log_action=MagicMock())
    assert _call(code) is False
    code.log_action.assert_not_called()


def test_c2_p2_sent(state):
    """L74→L76 (Sai) | send_access_code(...), mail chuyển SENT | True; ghi nhật ký"""
    state["after"] = QueuedMailStates.SENT
    code = SimpleNamespace(event="E", log_action=MagicMock())
    assert _call(code) is True
    code.log_action.assert_called_once()
