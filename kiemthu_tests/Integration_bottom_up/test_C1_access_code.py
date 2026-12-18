"""C1 bottom-up integration tests using real production modules and Django DB."""

import socket

import pytest
from django.core import mail as django_mail
from django.test import override_settings
from django_scopes import scope, scopes_disabled
from rest_framework.exceptions import ValidationError as DRFValidationError

from pretalx.api.views.access_code import SubmitterAccessCodeViewSet
from pretalx.common.exceptions import SubmissionError
from pretalx.common.models.log import ActivityLog
from pretalx.mail.domain.queue import save_draft
from pretalx.mail.domain.render import build_trusted_mail
from pretalx.mail.domain.send import send_draft
from pretalx.mail.enums import QueuedMailStates
from pretalx.mail.models.queued_mail import QueuedMail
from pretalx.person.domain.queries.profile import speaker_by_email
from pretalx.person.enums import SpeakerProfileOrigin
from pretalx.submission.domain.access_code import redeem_access_code, send_access_code
from pretalx.submission.models.access_code import SubmitterAccessCode
from tests.factories import (
    EventFactory,
    SpeakerFactory,
    SubmissionFactory,
    SubmitterAccessCodeFactory,
    UserFactory,
)


pytestmark = pytest.mark.integration
LOCMEM = {"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}}


@pytest.mark.django_db
@pytest.mark.parametrize("found", [True, False], ids=["profile-found", "no-profile"])
def test_C1_B1_profile_lookup_uses_event_and_email(found):
    event = EventFactory()
    email = "speaker-c1@example.net"
    speaker = None
    if found:
        speaker = SpeakerFactory(
            event=event,
            user=None,
            email=email,
            origin=SpeakerProfileOrigin.ORGA,
        )

    with scope(event=event):
        result = speaker_by_email(event, email)

    assert result == speaker
    if speaker:
        assert result.event == event


@pytest.mark.django_db
def test_C1_B1_build_trusted_mail_constructs_real_unsaved_mail():
    event = EventFactory()

    mail = build_trusted_mail(
        event=event,
        to="speaker-c1@example.net",
        subject="Access code invitation",
        text="Submit your proposal.",
        locale="en",
    )

    assert isinstance(mail, QueuedMail)
    assert mail._state.adding is True
    assert mail.pk is None
    assert mail.event == event
    assert mail.to == "speaker-c1@example.net"
    assert str(mail.subject) == "Access code invitation"
    assert str(mail.text) == "Submit your proposal."
    assert mail.locale == "en"


@pytest.mark.django_db
def test_C1_B1_save_draft_persists_direct_recipient():
    event = EventFactory()
    mail = build_trusted_mail(
        event=event,
        to="speaker-c1@example.net",
        subject="Access code invitation",
        text="Submit your proposal.",
        locale="en",
    )

    saved = save_draft(mail)

    assert saved is mail
    assert mail.pk is not None
    assert mail.state == QueuedMailStates.DRAFT
    assert QueuedMail.objects.filter(pk=mail.pk, to="speaker-c1@example.net").exists()


@pytest.mark.django_db
def test_C1_B1_save_draft_persists_speaker_relation():
    event = EventFactory()
    speaker = SpeakerFactory(
        event=event,
        user=None,
        email="speaker-c1@example.net",
        origin=SpeakerProfileOrigin.ORGA,
    )
    mail = build_trusted_mail(
        event=event,
        to=None,
        subject="Access code invitation",
        text="Submit your proposal.",
        locale="en",
    )

    saved = save_draft(mail, to_speakers=[speaker])

    assert saved is mail
    assert mail.pk is not None
    assert mail.to_speakers.filter(pk=speaker.pk).exists()


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C1_B1_send_draft_delivers_saved_mail_through_locmem():
    django_mail.outbox = []
    event = EventFactory()
    requestor = UserFactory()
    mail = build_trusted_mail(
        event=event,
        to="speaker-c1@example.net",
        subject="Access code invitation",
        text="Submit your proposal.",
        locale="en",
    )
    save_draft(mail)

    send_draft(mail, requestor=requestor)
    mail.refresh_from_db()

    assert mail.state == QueuedMailStates.SENT
    assert mail.sent is not None
    assert len(django_mail.outbox) == 1
    assert django_mail.outbox[0].to == ["speaker-c1@example.net"]
    assert django_mail.outbox[0].subject == "Access code invitation"


@pytest.mark.django_db
def test_C1_B2_redeem_valid_code_increments_real_record_once():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event, maximum_uses=2, redeemed=0)

    assert redeem_access_code(code) is None

    code.refresh_from_db(fields=["redeemed"])
    assert code.redeemed == 1


@pytest.mark.django_db
def test_C1_B2_redeem_missing_code_raises_submission_error():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event, maximum_uses=2, redeemed=0)
    code.delete()

    with pytest.raises(SubmissionError, match="can no longer be used"):
        redeem_access_code(code)


@pytest.mark.django_db
def test_C1_B2_redeem_exhausted_code_raises_without_increment():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event, maximum_uses=1, redeemed=1)

    with pytest.raises(SubmissionError, match="can no longer be used"):
        redeem_access_code(code)

    code.refresh_from_db(fields=["redeemed"])
    assert code.redeemed == 1


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C1_B2_send_access_code_to_direct_recipient():
    django_mail.outbox = []
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event)
    user = UserFactory()

    with scope(event=event):
        result = send_access_code(
            code,
            user=user,
            recipient="new-speaker-c1@example.net",
            subject="Access code invitation",
            text="Submit your proposal.",
        )

    mail = QueuedMail.objects.get(event=event)
    assert result is True
    assert mail.to == "new-speaker-c1@example.net"
    assert not mail.to_speakers.exists()
    assert mail.state == QueuedMailStates.SENT
    assert len(django_mail.outbox) == 1
    assert django_mail.outbox[0].to == ["new-speaker-c1@example.net"]
    assert ActivityLog.objects.filter(
        action_type="pretalx.access_code.send", object_id=code.pk
    ).exists()


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C1_B2_send_access_code_to_matching_speaker():
    django_mail.outbox = []
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event)
    user = UserFactory()
    speaker = SpeakerFactory(
        event=event,
        user=None,
        email="matched-speaker-c1@example.net",
        origin=SpeakerProfileOrigin.ORGA,
    )

    with scope(event=event):
        result = send_access_code(
            code,
            user=user,
            recipient="matched-speaker-c1@example.net",
            subject="Access code invitation",
            text="Submit your proposal.",
        )

    mail = QueuedMail.objects.get(event=event)
    assert result is True
    assert mail.to in (None, "")
    assert mail.to_speakers.filter(pk=speaker.pk).exists()
    assert mail.state == QueuedMailStates.SENT
    assert len(django_mail.outbox) == 1
    assert django_mail.outbox[0].to == ["matched-speaker-c1@example.net"]


def _closed_loopback_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C1_B2_send_access_code_reports_real_smtp_connection_failure():
    port = _closed_loopback_port()
    event = EventFactory(
        mail_settings={
            "smtp_use_custom": True,
            "smtp_host": "127.0.0.1",
            "smtp_port": port,
        }
    )
    code = SubmitterAccessCodeFactory(event=event)
    user = UserFactory()

    with scope(event=event):
        result = send_access_code(
            code,
            user=user,
            recipient="new-speaker-c1@example.net",
            subject="Access code invitation",
            text="Submit your proposal.",
        )

    mail = QueuedMail.objects.get(event=event)
    assert result is False
    assert mail.state == QueuedMailStates.DRAFT
    assert mail.error_data["type"] in {"ConnectionRefusedError", "OSError"}
    assert not ActivityLog.objects.filter(
        action_type="pretalx.access_code.send", object_id=code.pk
    ).exists()


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C1_B2_empty_recipient_returns_false_without_crashing():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event)
    user = UserFactory()

    with scopes_disabled():
        result = send_access_code(
            code,
            user=user,
            recipient="",
            subject="Access code invitation",
            text="Submit your proposal.",
        )

    assert result is False


@pytest.mark.django_db
def test_C1_B3_api_delete_unused_access_code():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event)
    code_pk = code.pk
    view = SubmitterAccessCodeViewSet()

    view.perform_destroy(code)

    assert not SubmitterAccessCode.objects.filter(pk=code_pk).exists()


@pytest.mark.django_db
def test_C1_B3_api_rejects_deleting_used_access_code():
    event = EventFactory()
    code = SubmitterAccessCodeFactory(event=event)
    SubmissionFactory(event=event, access_code=code)
    view = SubmitterAccessCodeViewSet()

    with pytest.raises(
        DRFValidationError,
        match="You cannot delete an access code that has been used already.",
    ):
        view.perform_destroy(code)

    assert SubmitterAccessCode.objects.filter(pk=code.pk).exists()
