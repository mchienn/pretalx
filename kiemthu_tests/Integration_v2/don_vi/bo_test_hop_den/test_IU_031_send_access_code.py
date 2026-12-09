"""IU-031 (send_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code (event, log_action), user, recipient, subject, text; kết quả
speaker_by_email (hồ sơ / None); trạng thái mail sau khi gửi (DRAFT / SENDING / SENT).
speaker_by_email, build_trusted_mail, save_draft, send_draft, get_language → stub.
Không có biên số → chỉ phân hoạch. nom: không có hồ sơ speaker, mail chuyển SENT.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.mail.enums import QueuedMailStates
from pretalx.submission.domain import access_code as mod


@pytest.fixture
def env(monkeypatch):
    e = {"speaker": None, "state": QueuedMailStates.SENT, "build": [], "save": [], "send": []}

    def fake_build(**kw):
        e["build"].append(kw)
        mail = SimpleNamespace(state=QueuedMailStates.DRAFT)
        mail.refresh_from_db = lambda fields: setattr(mail, "state", e["state"])
        return mail

    monkeypatch.setattr(mod, "speaker_by_email", lambda event, email: e["speaker"])
    monkeypatch.setattr(mod, "build_trusted_mail", fake_build)
    monkeypatch.setattr(mod, "save_draft", lambda mail, to_speakers=None: e["save"].append(to_speakers))
    monkeypatch.setattr(mod, "send_draft", lambda mail, requestor=None: e["send"].append(requestor))
    monkeypatch.setattr(mod, "get_language", lambda: "vi")
    return e


def _code():
    return SimpleNamespace(event="EV", log_action=MagicMock())


def _call(code, user="ORGA"):
    return mod.send_access_code(code, user=user, recipient="r@x.org", subject="Mã mời", text="Nội dung")


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: không có hồ sơ, mail SENT (P1) | speaker_by_email → None; trạng thái sau gửi SENT | send_access_code(code, user=ORGA, recipient="r@x.org", subject="Mã mời", text="Nội dung") | True; build_trusted_mail(event="EV", to="r@x.org", subject="Mã mời", text="Nội dung", locale="vi"); save_draft(to_speakers=None); send_draft(requestor=ORGA); log_action("pretalx.access_code.send", person=ORGA, orga=True, data={"email": "r@x.org"})"""
    code = _code()
    assert _call(code) is True
    assert env["build"] == [{"event": "EV", "to": "r@x.org", "subject": "Mã mời", "text": "Nội dung", "locale": "vi"}]
    assert env["save"] == [None]
    assert env["send"] == ["ORGA"]
    code.log_action.assert_called_once_with("pretalx.access_code.send", person="ORGA", orga=True, data={"email": "r@x.org"})


def test_bb_02_speaker_found(env):
    """Phân hoạch | speaker_by_email: P2 (có hồ sơ SP) | trạng thái sau gửi SENT | send_access_code(code, …) | build_trusted_mail to=None; save_draft(to_speakers=[SP]); True"""
    env["speaker"] = sp = object()
    assert _call(_code()) is True
    assert env["build"][0]["to"] is None
    assert env["save"] == [[sp]]


def test_bb_03_still_draft(env):
    """Phân hoạch | Trạng thái sau gửi: P3 (vẫn DRAFT – không gửi được) | trạng thái DRAFT | send_access_code(code, …) | False; không ghi nhật ký"""
    env["state"] = QueuedMailStates.DRAFT
    code = _code()
    assert _call(code) is False
    code.log_action.assert_not_called()


def test_bb_04_sending(env):
    """Phân hoạch | Trạng thái sau gửi: P4 (SENDING) | trạng thái SENDING | send_access_code(code, …) | True; ghi nhật ký"""
    env["state"] = QueuedMailStates.SENDING
    code = _code()
    assert _call(code) is True
    code.log_action.assert_called_once()
