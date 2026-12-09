"""C1 top-down integration drivers (I6).

Each driver is repeated for every installation state from its first applicable
step through step 6. The dependent module aliases are patched at the caller,
following integration_v2/C1_api.views.access_code/stubs_C1.py.
"""

import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from django.utils.safestring import SafeString
from django_scopes import scopes_disabled
from rest_framework import exceptions

from pretalx.api.views import access_code as api_access_code
from pretalx.api.views.mixins import PretalxViewSetMixin
from pretalx.api.views.access_code import SubmitterAccessCodeViewSet
from pretalx.common.exceptions import SubmissionError
from pretalx.mail.enums import QueuedMailStates
from pretalx.mail.domain import queue as queue_module
from pretalx.mail.domain import render as render_module
from pretalx.mail.domain import send as send_module
from pretalx.person.enums import SpeakerProfileOrigin
from pretalx.submission.domain import access_code as access_code_module
from tests.factories import (
    EventFactory,
    SpeakerFactory,
    SubmissionFactory,
    SubmitterAccessCodeFactory,
)

pytestmark = pytest.mark.integration
_STUBS_PATH = (
    Path(__file__).resolve().parents[2]
    / "integration_v2"
    / "C1_api.views.access_code"
    / "stubs_C1.py"
)
_STUBS_SPEC = importlib.util.spec_from_file_location("c1_stubs_for_tests", _STUBS_PATH)
assert _STUBS_SPEC and _STUBS_SPEC.loader
STUB_CONFIG = importlib.util.module_from_spec(_STUBS_SPEC)
_STUBS_SPEC.loader.exec_module(STUB_CONFIG)


def _interface_target(alias):
    for mapping in STUB_CONFIG.INTERFACE_STUBS.values():
        for patch_target, target_module in mapping.items():
            if patch_target.endswith(f".{alias}"):
                return target_module.removeprefix("pretalx.")
    raise KeyError(f"No interface stub config for alias: {alias}")


def _interface_is_stubbed(alias, step):
    return _interface_target(alias) in STUB_CONFIG.stubbed_modules(step)


def _patch_back_edges(monkeypatch, step, calls, mail):
    modules = {
        "pretalx.mail.domain.queue": queue_module,
        "pretalx.mail.domain.render": render_module,
        "pretalx.mail.domain.send": send_module,
    }
    stubbed = set(STUB_CONFIG.stubbed_modules(step))
    external = {
        item.removeprefix("pretalx.") for item in STUB_CONFIG.EXTERNAL_STUBS
    }
    for install_step, aliases in STUB_CONFIG.BACK_EDGE_STUBS.items():
        if install_step > step:
            continue
        for patch_target, target_module in aliases.items():
            module_name, attribute = patch_target.rsplit(".", 1)
            target_module = target_module.removeprefix("pretalx.")
            if target_module in stubbed:
                monkeypatch.setattr(
                    modules[module_name], attribute, MagicMock(name=f"stub_{attribute}")
                )
                continue
            if not any(item == target_module or item.startswith(target_module + ".") for item in external):
                continue
            if attribute == "QueuedMail":
                def queued_mail_factory(**fields):
                    calls["queued_mail"].append(fields)
                    mail.__dict__.update(fields)
                    return mail

                monkeypatch.setattr(modules[module_name], attribute, queued_mail_factory)
            elif attribute == "task_send_draft":
                calls["task"] = SimpleNamespace(apply_async=MagicMock())
                monkeypatch.setattr(modules[module_name], attribute, calls["task"])
            else:
                signal = SimpleNamespace(send_robust=MagicMock())
                calls[attribute] = signal
                monkeypatch.setattr(modules[module_name], attribute, signal)


class _FakeMail:
    def __init__(self, **fields):
        self.__dict__.update(fields)
        self.state = QueuedMailStates.DRAFT
        self._state = SimpleNamespace(adding=True)
        self.pk = None
        self.sent = None
        self.text_html = None
        self.error_data = None
        self.error_timestamp = None
        self.attachments = None
        self.save_calls = []
        self.to_speakers = MagicMock()
        self.to_speakers.select_related.return_value = []
        self.submissions = MagicMock()
        self.log_action = MagicMock()

    def save(self, **kwargs):
        self.save_calls.append(kwargs)
        if kwargs.get("force_insert"):
            self.pk = 700
        self._state.adding = False

    def refresh_from_db(self, *, fields):
        assert fields == ["state"]

    def mark_failed(self, exc):
        self.state = QueuedMailStates.DRAFT
        self.error_data = {"error": str(exc), "type": type(exc).__name__}
        self.error_timestamp = "set"
        self.save(update_fields=["state", "error_data", "error_timestamp"])


class _Speaker:
    code = "SP-C1"
    effective_email = "speaker@example.org"

    def __init__(self):
        self.log_action = MagicMock()


def _stub_mail_chain(monkeypatch, step, *, speaker=None, send_state=None, event=None):
    """Patch only not-yet-installed C1 dependencies at their import aliases."""
    calls = {"speaker": [], "build": [], "save": [], "send": [], "queued_mail": []}
    mail = _FakeMail()
    # Keep a real Event for step 6, where speaker_by_email is no longer stubbed
    # and executes submitters_for_event's ORM query.
    event = event or EventFactory()

    if _interface_is_stubbed("speaker_by_email", step):
        monkeypatch.setattr(
            access_code_module,
            "speaker_by_email",
            lambda ev, email: calls["speaker"].append((ev, email)) or speaker,
        )

    if _interface_is_stubbed("build_trusted_mail", step):
        def stub_build(**kwargs):
            calls["build"].append(kwargs)
            mail.__dict__.update(kwargs)
            return mail

        monkeypatch.setattr(access_code_module, "build_trusted_mail", stub_build)

    if _interface_is_stubbed("save_draft", step):
        def stub_save(target, *, to_speakers=None):
            calls["save"].append((target, to_speakers))
            return target

        monkeypatch.setattr(access_code_module, "save_draft", stub_save)

    if _interface_is_stubbed("send_draft", step):
        def stub_send(target, *, requestor=None):
            calls["send"].append((target, requestor))
            target.state = send_state or QueuedMailStates.SENDING

        monkeypatch.setattr(access_code_module, "send_draft", stub_send)

    _patch_back_edges(monkeypatch, step, calls, mail)

    monkeypatch.setattr(access_code_module, "get_language", lambda: "vi")
    return calls, mail, event


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(7), ids=lambda step: f"C1-B{step}-L-01"
)
def test_C1_root_delete_allowed_regression(step, monkeypatch):
    """L/G-TS: unused access code; rerun at every installation step."""
    if _interface_is_stubbed("can_delete_access_code", step):
        monkeypatch.setattr(api_access_code, "can_delete_access_code", lambda _: True)

    super_destroy = MagicMock()
    monkeypatch.setattr(PretalxViewSetMixin, "perform_destroy", super_destroy)
    view = SubmitterAccessCodeViewSet.__new__(SubmitterAccessCodeViewSet)
    event = EventFactory()
    instance = SubmitterAccessCodeFactory(event=event)

    with scopes_disabled():
        assert view.perform_destroy(instance) is None
    super_destroy.assert_called_once_with(instance)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(7), ids=lambda step: f"C1-B{step}-G-KQ-01"
)
def test_C1_root_delete_rejected_regression(step, monkeypatch):
    """L/G-KQ: used access code prevents deletion; rerun through step 6."""
    if _interface_is_stubbed("can_delete_access_code", step):
        monkeypatch.setattr(api_access_code, "can_delete_access_code", lambda _: False)

    super_destroy = MagicMock()
    monkeypatch.setattr(PretalxViewSetMixin, "perform_destroy", super_destroy)
    view = SubmitterAccessCodeViewSet.__new__(SubmitterAccessCodeViewSet)
    event = EventFactory()
    instance = SubmitterAccessCodeFactory(event=event)
    SubmissionFactory(event=event, access_code=instance)

    with scopes_disabled():
        with pytest.raises(
            exceptions.ValidationError,
            match="You cannot delete an access code that has been used already.",
        ):
            view.perform_destroy(instance)
    super_destroy.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(2, 7), ids=lambda step: f"C1-B{step}-G-HU-01"
)
def test_C1_redeem_valid_code_regression(step):
    """L/G-HU: real redeem path increments and refreshes the redeemed count."""
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event, maximum_uses=2, redeemed=0)

    with scopes_disabled():
        assert access_code_module.redeem_access_code(code) is None
        code.refresh_from_db(fields=["redeemed"])
    assert code.redeemed == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("step", "condition"),
    [
        pytest.param(
            step,
            condition,
            id=f"C1-B{step}-G-KQ-{'02' if condition == 'row-missing' else '03'}",
        )
        for step in range(2, 7)
        for condition in ("row-missing", "no-redemptions-left")
    ],
)
def test_C1_redeem_invalid_code_raises_interface_error(step, condition):
    """G-KQ: missing/expired locked row raises SubmissionError; no update."""
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event, maximum_uses=1, redeemed=0)
    if condition == "row-missing":
        with scopes_disabled():
            code.delete()
    else:
        code.redeemed = 1
        with scopes_disabled():
            code.save(update_fields=["redeemed"])

    with scopes_disabled():
        with pytest.raises(SubmissionError, match="can no longer be used"):
            access_code_module.redeem_access_code(code)
        if condition == "no-redemptions-left":
            code.refresh_from_db(fields=["redeemed"])
    if condition == "no-redemptions-left":
        assert code.redeemed == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(3, 7), ids=lambda step: f"C1-B{step}-G-TS-01"
)
def test_C1_send_access_code_direct_recipient_regression(step, monkeypatch):
    """G-TS/G-HU: no matching speaker, trusted mail is saved and dispatched."""
    event = EventFactory()
    calls, mail, event = _stub_mail_chain(monkeypatch, step, event=event)
    access_code = SimpleNamespace(event=event, log_action=MagicMock())
    user = SimpleNamespace(pk=501)

    with scopes_disabled():
        result = access_code_module.send_access_code(
            access_code,
            user=user,
            recipient="new-person@example.org",
            subject="Invitation",
            text="Please submit a proposal",
        )

    assert result is True
    assert mail.to == "new-person@example.org"
    assert mail.event is event
    assert mail.subject == "Invitation"
    assert mail.text == "Please submit a proposal"
    assert mail.locale == "vi"
    if step >= 4:
        assert isinstance(mail.subject, SafeString)
        assert isinstance(mail.text, SafeString)
    if step in (3, 4):
        assert mail.save_calls == [{"force_insert": True}]
    elif step >= 5:
        assert mail.save_calls[:2] == [
            {"force_insert": True},
            {"update_fields": ["state", "error_data", "error_timestamp"]},
        ]
    assert access_code.log_action.call_count == 1
    if _interface_is_stubbed("speaker_by_email", step):
        assert calls["speaker"] == [(event, "new-person@example.org")]
    if _interface_is_stubbed("build_trusted_mail", step):
        assert calls["build"] == [
            {
                "event": event,
                "to": "new-person@example.org",
                "subject": "Invitation",
                "text": "Please submit a proposal",
                "locale": "vi",
            }
        ]
    else:
        assert calls["queued_mail"][0]["to"] == "new-person@example.org"
    if _interface_is_stubbed("save_draft", step):
        assert calls["save"]
    if _interface_is_stubbed("send_draft", step):
        assert calls["send"] == [(mail, user)]
    else:
        assert mail.state == QueuedMailStates.SENDING


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(3, 7), ids=lambda step: f"C1-B{step}-G-TS-02"
)
def test_C1_send_access_code_matching_speaker_regression(step, monkeypatch):
    """G-TS/G-HU: a matching profile becomes a speaker recipient."""
    event = EventFactory()
    speaker = SpeakerFactory(
        event=event,
        user=None,
        email="speaker@example.org",
        origin=SpeakerProfileOrigin.ORGA,
    )
    calls, mail, event = _stub_mail_chain(
        monkeypatch, step, speaker=speaker, event=event
    )
    access_code = SimpleNamespace(event=event, log_action=MagicMock())

    with scopes_disabled():
        result = access_code_module.send_access_code(
            access_code,
            user=SimpleNamespace(pk=502),
            recipient="speaker@example.org",
            subject="Invitation",
            text="Please submit",
        )
    assert result is True
    assert mail.to is None
    if not _interface_is_stubbed("speaker_by_email", step):
        assert speaker.event is event
    if step in (3, 4):
        assert mail.save_calls == [{"force_insert": True}]
    elif step >= 5:
        assert mail.save_calls[:2] == [
            {"force_insert": True},
            {"update_fields": ["state", "error_data", "error_timestamp"]},
        ]
    if _interface_is_stubbed("save_draft", step):
        assert calls["save"][0][1] == [speaker]
    else:
        mail.to_speakers.add.assert_called_once_with(speaker)
    if _interface_is_stubbed("speaker_by_email", step):
        assert calls["speaker"] == [(event, "speaker@example.org")]
    access_code.log_action.assert_called_once()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", range(3, 5), ids=lambda step: f"C1-B{step}-G-KQ-04"
)
def test_C1_send_access_code_draft_result_regression(step, monkeypatch):
    """G-KQ: caller returns False and does not log when result remains DRAFT."""
    calls, mail, event = _stub_mail_chain(
        monkeypatch, step, send_state=QueuedMailStates.DRAFT
    )
    access_code = SimpleNamespace(event=event, log_action=MagicMock())

    with scopes_disabled():
        result = access_code_module.send_access_code(
            access_code,
            user=SimpleNamespace(pk=503),
            recipient="new-person@example.org",
            subject="Invitation",
            text="Please submit",
        )
    assert result is False
    access_code.log_action.assert_not_called()
    if _interface_is_stubbed("send_draft", step):
        assert calls["send"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", [5, 6], ids=lambda step: f"C1-B{step}-G-KQ-05"
)
def test_C1_send_draft_dispatch_failure_is_observed(step, monkeypatch):
    """G-KQ: queue dispatch OSError leaves the mail DRAFT; caller returns False."""
    calls, mail, event = _stub_mail_chain(monkeypatch, step)
    task = calls["task"]
    task.apply_async.side_effect = OSError("broker unavailable")
    access_code = SimpleNamespace(event=event, log_action=MagicMock())

    with scopes_disabled():
        result = access_code_module.send_access_code(
            access_code,
            user=SimpleNamespace(pk=504),
            recipient="new-person@example.org",
            subject="Invitation",
            text="Please submit",
        )
    assert result is False
    assert mail.state == QueuedMailStates.DRAFT
    assert mail.error_data["type"] == "OSError"
    access_code.log_action.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", [5, 6], ids=lambda step: f"C1-B{step}-G-KQ-06"
)
def test_C1_unsaved_mail_is_rejected_by_real_send_module(step, monkeypatch):
    """EO is False without a crash; the current call chain violates this contract."""
    event = EventFactory()
    calls, mail, event = _stub_mail_chain(monkeypatch, step, event=event)
    access_code = SimpleNamespace(event=event, log_action=MagicMock())
    try:
        with scopes_disabled():
            result = access_code_module.send_access_code(
                access_code,
                user=SimpleNamespace(pk=505),
                recipient="",
                subject="Invitation",
                text="Please submit",
            )
    except RuntimeError as exc:
        pytest.fail(
            "EO: send_access_code returns False without crashing; "
            f"observed RuntimeError: {exc}"
        )
    assert result is False
    assert access_code.log_action.call_count == 0

