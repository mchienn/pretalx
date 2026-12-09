"""C2 top-down integration drivers (I6).

Each driver is repeated for every installation state from its first applicable
step through step 7. Dependent module aliases are patched at the caller,
following integration_v2/C2_cfp.views.auth/stubs_C2.py.
"""

import datetime as dt
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock
from urllib.parse import quote

import pytest
from django.contrib.messages import get_messages
from django.contrib.messages.storage.fallback import FallbackStorage
from django.http import HttpResponse
from django.test import RequestFactory
from django.urls import reverse
from django.utils.timezone import now
from django_scopes import scopes_disabled

from pretalx.cfp.views import auth as auth_module
from pretalx.cfp.views.auth import RecoverView, VerifyView
from pretalx.common.exceptions import UserDeletionError
from pretalx.common.models import ActivityLog
from pretalx.common.views import redirect as redirect_module
from pretalx.mail.domain import send as send_module
from pretalx.mail.enums import QueuedMailStates
from pretalx.person import signals as person_signals
from pretalx.person.domain import user as user_module
from pretalx.person.models import User
from tests.factories import (
    ActivityLogFactory,
    EventFactory,
    SpeakerFactory,
    SubmissionFactory,
    TeamFactory,
    UserFactory,
)

pytestmark = pytest.mark.integration

_STUBS_PATH = (
    Path(__file__).resolve().parents[2]
    / "integration_v2"
    / "C2_cfp.views.auth"
    / "stubs_C2.py"
)
_STUBS_SPEC = importlib.util.spec_from_file_location("c2_stubs_for_tests", _STUBS_PATH)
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


class _FakeTransientMail:
    def __init__(self, **fields):
        self.subject = str(fields.get("subject_template", ""))
        self.text = str(fields.get("text_template", ""))
        self.text_html = None
        self.prefixed_subject = f"[pretalx] {self.subject}"
        self.event = fields.get("event")
        self.locale = fields.get("locale")
        self.to = None
        self.reply_to = ""
        self.cc = ""
        self.bcc = ""
        self.attachments = None
        self.sent = None
        self.state = QueuedMailStates.DRAFT
        self._state = SimpleNamespace(adding=True)


def _patch_mail_external_stubs(monkeypatch, step, *, dispatch_error=None):
    """Stub mail.domain.send external dependencies (outside C2) when step >= 6."""
    calls = {"render": [], "assert_rendered": [], "apply_async": None}
    if _interface_is_stubbed("send_system_mail", step):
        return calls

    def fake_render_to_mail(**kwargs):
        calls["render"].append(kwargs)
        return _FakeTransientMail(**kwargs)

    def fake_assert_rendered(subject, text, text_html):
        calls["assert_rendered"].append((subject, text, text_html))

    def fake_to_recipients(value):
        if not value:
            return []
        return [item.strip() for item in str(value).split(",") if item.strip()]

    apply_async = MagicMock(side_effect=dispatch_error) if dispatch_error else MagicMock()
    calls["apply_async"] = apply_async

    monkeypatch.setattr(send_module, "render_to_mail", fake_render_to_mail)
    monkeypatch.setattr(send_module, "assert_rendered", fake_assert_rendered)
    monkeypatch.setattr(send_module, "delivery_text", lambda mail: mail.text)
    monkeypatch.setattr(send_module, "delivery_html", lambda mail: mail.text_html)
    monkeypatch.setattr(send_module, "to_recipients", fake_to_recipients)
    monkeypatch.setattr(
        send_module,
        "mail_tasks",
        SimpleNamespace(task_send_transient=SimpleNamespace(apply_async=apply_async)),
    )
    return calls


def _make_request_with_messages(path, *, event=None, user=None, headers=None, secure=False):
    rf = RequestFactory()
    extra = {}
    if headers:
        for key, value in headers.items():
            extra[f"HTTP_{key.upper().replace('-', '_')}"] = value
    request = rf.get(path, secure=secure, **extra)
    request.session = {}
    request._messages = FallbackStorage(request)
    if event is not None:
        request.event = event
    if user is not None:
        request.user = user
    return request


# ---------------------------------------------------------------------------
# C2-IF-01: VerifyView.get_success_url -> build_login_redirect_url (L51)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(0, 8),
    ids=[f"C2-B{step}-L-01" for step in range(0, 8)],
)
def test_c2_verify_view_different_user_redirects_to_login(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        logged_in_user = UserFactory()
        verified_user = UserFactory()

    request = _make_request_with_messages(f"/{event.slug}/me/", event=event, user=logged_in_user)
    request.session["verification_next"] = f"/{event.slug}/custom-next/"

    view = VerifyView()
    view.request = request
    target = reverse("cfp:event.user.submissions", kwargs={"event": event.slug})

    stub_build = None
    if _interface_is_stubbed("build_login_redirect_url", step):
        stub_build = MagicMock(
            return_value=f"{event.urls.login}?next={quote(target)}"
        )
        monkeypatch.setattr(auth_module, "build_login_redirect_url", stub_build)

    result = view.get_success_url(verified_user)

    assert result == f"{event.urls.login}?next={quote(target)}"
    assert request.session["verification_next"] == f"/{event.slug}/custom-next/"
    if stub_build is not None:
        stub_build.assert_called_once_with(event, target)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(0, 8),
    ids=[f"C2-B{step}-G-KQ-01" for step in range(0, 8)],
)
def test_c2_verify_view_same_user_pops_session_without_redirect_builder(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        user = UserFactory()

    request = _make_request_with_messages(f"/{event.slug}/me/", event=event, user=user)
    request.session["verification_next"] = f"/{event.slug}/after-verify/"

    view = VerifyView()
    view.request = request

    stub_build = None
    if _interface_is_stubbed("build_login_redirect_url", step):
        stub_build = MagicMock(side_effect=AssertionError("should not be called"))
        monkeypatch.setattr(auth_module, "build_login_redirect_url", stub_build)

    result = view.get_success_url(user)

    assert result == f"/{event.slug}/after-verify/"
    assert "verification_next" not in request.session


# ---------------------------------------------------------------------------
# C2-IF-02: RecoverView.form_valid -> change_password_after_reset (L127)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(0, 8),
    ids=[f"C2-B{step}-L-02" for step in range(0, 8)],
)
def test_c2_recover_view_valid_token_resets_password(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        token = "valid-reset-token-1234567890abcd"
        user = UserFactory(pw_reset_token=token, pw_reset_time=now())

    request = _make_request_with_messages(f"/{event.slug}/reset/{token}", event=event)
    view = RecoverView()
    view.request = request
    view.kwargs = {"event": event.slug, "token": token}
    form = SimpleNamespace(cleaned_data={"password": "NewPassword!2026"})

    stub_reset = None
    stub_send = None
    mail_calls = None
    if _interface_is_stubbed("change_password_after_reset", step):
        stub_reset = MagicMock(return_value=True)
        monkeypatch.setattr(auth_module, "change_password_after_reset", stub_reset)
    elif _interface_is_stubbed("send_system_mail", step):
        stub_send = MagicMock()
        monkeypatch.setattr(user_module, "send_system_mail", stub_send)
    else:
        mail_calls = _patch_mail_external_stubs(monkeypatch, step)

    response = view.form_valid(form)

    assert response.status_code == 302
    assert response.url == reverse("cfp:event.login", kwargs={"event": event.slug})
    msgs = [m.message for m in get_messages(request)]
    assert len(msgs) == 1

    if stub_reset is not None:
        stub_reset.assert_called_once_with(token, "NewPassword!2026")
    else:
        user.refresh_from_db()
        assert user.check_password("NewPassword!2026")
        assert user.pw_reset_token is None
        assert user.pw_reset_time is None
        if stub_send is not None:
            assert stub_send.call_count == 1
        else:
            assert mail_calls["apply_async"].call_count == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(0, 8),
    ids=[f"C2-B{step}-G-KQ-02" for step in range(0, 8)],
)
def test_c2_recover_view_expired_token_calls_token_invalid(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        token = "expired-reset-token-1234567890ab"
        user = UserFactory(
            pw_reset_token=token,
            pw_reset_time=now() - dt.timedelta(days=2),
        )
        old_hash = user.password

    request = _make_request_with_messages(f"/{event.slug}/reset/{token}", event=event)
    view = RecoverView()
    view.request = request
    view.kwargs = {"event": event.slug, "token": token}
    form = SimpleNamespace(cleaned_data={"password": "NewPassword!2026"})

    stub_reset = None
    if _interface_is_stubbed("change_password_after_reset", step):
        stub_reset = MagicMock(return_value=False)
        monkeypatch.setattr(auth_module, "change_password_after_reset", stub_reset)

    response = view.form_valid(form)

    assert response.status_code == 302
    assert response.url == reverse("cfp:event.reset", kwargs={"event": event.slug})
    msgs = [m.message for m in get_messages(request)]
    assert len(msgs) == 1
    user.refresh_from_db()
    assert user.password == old_hash
    if stub_reset is not None:
        stub_reset.assert_called_once_with(token, "NewPassword!2026")


# ---------------------------------------------------------------------------
# C2-IF-03/04/05: get_login_redirect -> is_htmx / get_htmx_current_url / htmx_redirect
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(1, 8),
    ids=[f"C2-B{step}-G-TS-01" for step in range(1, 8)],
)
def test_c2_get_login_redirect_non_htmx_returns_302(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()

    request = _make_request_with_messages(
        f"/{event.slug}/submit/?next=/{event.slug}/me/&tab=profile",
        event=event,
    )

    if _interface_is_stubbed("is_htmx", step):
        monkeypatch.setattr(redirect_module, "is_htmx", MagicMock(return_value=False))
        monkeypatch.setattr(
            redirect_module,
            "get_htmx_current_url",
            MagicMock(side_effect=AssertionError("should not call get_htmx_current_url")),
        )
        monkeypatch.setattr(
            redirect_module,
            "htmx_redirect",
            MagicMock(side_effect=AssertionError("should not call htmx_redirect")),
        )

    response = redirect_module.get_login_redirect(request)

    assert response.status_code == 302
    expected = (
        f"{event.urls.login.full()}?next={quote(f'/{event.slug}/me/')}&tab=profile"
    )
    assert response.url == expected


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(1, 8),
    ids=[f"C2-B{step}-G-TS-02" for step in range(1, 8)],
)
def test_c2_get_login_redirect_htmx_valid_current_url(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()

    current_path = f"/{event.slug}/schedule/?day=1"
    request = _make_request_with_messages(
        f"/{event.slug}/fragment/?ignored=1",
        event=event,
        headers={
            "HX-Request": "true",
            "HX-Current-URL": f"http://testserver{current_path}",
        },
    )

    stub_htmx_redirect = None
    if _interface_is_stubbed("is_htmx", step):
        monkeypatch.setattr(redirect_module, "is_htmx", MagicMock(return_value=True))
        monkeypatch.setattr(
            redirect_module,
            "get_htmx_current_url",
            MagicMock(return_value=current_path),
        )

        def fake_htmx_redirect(url):
            resp = HttpResponse(status=286)
            resp["HX-Redirect"] = str(url)
            return resp

        stub_htmx_redirect = MagicMock(side_effect=fake_htmx_redirect)
        monkeypatch.setattr(redirect_module, "htmx_redirect", stub_htmx_redirect)

    response = redirect_module.get_login_redirect(request)

    expected = f"{event.urls.login.full()}?next={quote(current_path)}"
    assert response.status_code == 286
    assert response["HX-Redirect"] == expected
    if stub_htmx_redirect is not None:
        stub_htmx_redirect.assert_called_once_with(expected)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(5, 8),
    ids=[f"C2-B{step}-G-KQ-03" for step in range(5, 8)],
)
def test_c2_get_login_redirect_htmx_external_host_falls_back(step):
    with scopes_disabled():
        event = EventFactory()

    request = _make_request_with_messages(
        f"/{event.slug}/fragment/?keep=yes",
        event=event,
        headers={
            "HX-Request": "true",
            "HX-Current-URL": "https://evil.example/phish",
        },
    )

    response = redirect_module.get_login_redirect(request)

    expected = (
        f"{event.urls.login.full()}?next={quote(f'/{event.slug}/fragment/')}&keep=yes"
    )
    assert response.status_code == 286
    assert response["HX-Redirect"] == expected


# ---------------------------------------------------------------------------
# C2-IF-07/08/09: shred_user -> UserDeletionError / actions_by / delete_user.send
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(2, 8),
    ids=[f"C2-B{step}-G-HU-01" for step in range(2, 8)],
)
def test_c2_shred_user_clears_actions_sends_signal_and_deletes(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        user = UserFactory()
        user_pk = user.pk
        log_entry = ActivityLogFactory(
            event=event,
            person=user,
            content_object=event,
            action_type="pretalx.event.update",
        )

    stub_actions = None
    if _interface_is_stubbed("actions_by", step):
        stub_qs = MagicMock()

        def fake_update(**kwargs):
            ActivityLog.objects.filter(person=user).update(**kwargs)
            return 1

        stub_qs.update.side_effect = fake_update
        stub_actions = MagicMock(return_value=stub_qs)
        monkeypatch.setattr(user_module, "actions_by", stub_actions)

    received = []
    stub_signal = None
    if _interface_is_stubbed("delete_user_signal", step):
        stub_signal = SimpleNamespace(send=MagicMock())
        monkeypatch.setattr(user_module, "delete_user_signal", stub_signal)
    else:
        def receiver(sender, **kwargs):
            received.append((sender, kwargs["user"].pk, kwargs.get("db_delete")))

        person_signals.delete_user.connect(receiver)

    try:
        user_module.shred_user(user)
    finally:
        if stub_signal is None:
            person_signals.delete_user.disconnect(receiver)

    assert not User.objects.filter(pk=user_pk).exists()
    log_entry.refresh_from_db()
    assert log_entry.person_id is None
    if stub_actions is not None:
        stub_actions.assert_called_once_with(user)
    if stub_signal is not None:
        stub_signal.send.assert_called_once_with(None, user=user, db_delete=True)
    else:
        assert len(received) == 1
        sender, received_pk, db_delete = received[0]
        assert sender is None
        assert received_pk == user_pk
        assert db_delete is True


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(2, 8),
    ids=[f"C2-B{step}-G-KQ-04" for step in range(2, 8)],
)
def test_c2_shred_user_blocked_by_submission_raises_user_deletion_error(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        profile = SpeakerFactory(event=event)
        submission = SubmissionFactory(event=event)
        submission.speakers.add(profile)
        speaker = profile.user
        user_pk = speaker.pk
        user_email = speaker.email

    expected_exc = UserDeletionError
    if _interface_is_stubbed("UserDeletionError", step):
        class _StubUserDeletionError(Exception):
            pass

        expected_exc = _StubUserDeletionError
        monkeypatch.setattr(user_module, "UserDeletionError", _StubUserDeletionError)

    if _interface_is_stubbed("actions_by", step):
        monkeypatch.setattr(
            user_module,
            "actions_by",
            MagicMock(side_effect=AssertionError("actions_by must not be called")),
        )
    if _interface_is_stubbed("delete_user_signal", step):
        monkeypatch.setattr(
            user_module,
            "delete_user_signal",
            SimpleNamespace(send=MagicMock(side_effect=AssertionError("signal must not fire"))),
        )

    with pytest.raises(expected_exc) as exc_info:
        user_module.shred_user(speaker)

    assert user_email in str(exc_info.value)
    assert User.objects.filter(pk=user_pk).exists()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    [7],
    ids=["C2-B7-G-KQ-05"],
)
def test_c2_shred_user_signal_receiver_error_rolls_back(step):
    with scopes_disabled():
        user = UserFactory()
        user_pk = user.pk

    def failing_receiver(sender, **kwargs):
        raise RuntimeError("receiver failed")

    person_signals.delete_user.connect(failing_receiver)
    try:
        with pytest.raises(RuntimeError, match="receiver failed"):
            user_module.shred_user(user)
    finally:
        person_signals.delete_user.disconnect(failing_receiver)

    assert User.objects.filter(pk=user_pk).exists()


# ---------------------------------------------------------------------------
# C2-IF-06: deactivate_user -> delete_user.send (L101)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(2, 8),
    ids=[f"C2-B{step}-G-HU-04" for step in range(2, 8)],
)
def test_c2_deactivate_user_anonymises_and_emits_signal(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        user = UserFactory(name="Alice Example", email="alice@example.org", is_active=True)
        team = TeamFactory(organiser=event.organiser)
        team.members.add(user)
        user_pk = user.pk

    received = []
    stub_signal = None
    if _interface_is_stubbed("delete_user_signal", step):
        stub_signal = SimpleNamespace(send=MagicMock())
        monkeypatch.setattr(user_module, "delete_user_signal", stub_signal)
    else:
        def receiver(sender, **kwargs):
            received.append((sender, kwargs["user"].pk, kwargs.get("db_delete")))

        person_signals.delete_user.connect(receiver)

    try:
        user_module.deactivate_user(user)
    finally:
        if stub_signal is None:
            person_signals.delete_user.disconnect(receiver)

    user.refresh_from_db()
    assert User.objects.filter(pk=user_pk).exists()
    assert user.is_active is False
    assert user.name == "Deleted User"
    assert user.email.startswith("deleted_user_")
    assert not team.members.filter(pk=user_pk).exists()
    if stub_signal is not None:
        assert stub_signal.send.call_count == 1
        assert stub_signal.send.call_args.kwargs["user"] == user
    else:
        assert len(received) == 1
        assert received[0][1] == user_pk


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    [7],
    ids=["C2-B7-G-TS-03"],
)
def test_c2_deactivate_user_signal_db_delete_flag_contract(step):
    """Per person/signals.py, db_delete is True only when the User row is deleted from DB."""
    with scopes_disabled():
        user = UserFactory(email="bob@example.org", is_active=True)
        user_pk = user.pk

    received = []

    def receiver(sender, **kwargs):
        received.append(kwargs)

    person_signals.delete_user.connect(receiver)
    try:
        user_module.deactivate_user(user)
    finally:
        person_signals.delete_user.disconnect(receiver)

    assert User.objects.filter(pk=user_pk).exists()
    assert len(received) == 1
    assert received[0]["db_delete"] is False


# ---------------------------------------------------------------------------
# C2-IF-10: reset_password -> send_system_mail (L161)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(2, 8),
    ids=[f"C2-B{step}-G-HU-02" for step in range(2, 8)],
)
def test_c2_reset_password_mints_token_sends_mail_and_logs(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        user = UserFactory(email="reset-me@example.org", locale="en")

    stub_send = None
    mail_calls = None
    if _interface_is_stubbed("send_system_mail", step):
        stub_send = MagicMock()
        monkeypatch.setattr(user_module, "send_system_mail", stub_send)
    else:
        mail_calls = _patch_mail_external_stubs(monkeypatch, step)

    user_module.reset_password(user, event=event, orga=False)

    user.refresh_from_db()
    assert user.pw_reset_token and len(user.pw_reset_token) == 32
    assert user.pw_reset_time is not None
    assert user.logged_actions().filter(action_type="pretalx.user.password.reset").exists()

    if stub_send is not None:
        stub_send.assert_called_once()
        kwargs = stub_send.call_args.kwargs
        assert kwargs["to"] == "reset-me@example.org"
        assert kwargs["event"] == event
        assert kwargs["context_kwargs"] == {"user": user}
        assert user.pw_reset_token in str(kwargs["safe_extra_context"]["url"])
    else:
        assert len(mail_calls["render"]) == 1
        assert mail_calls["render"][0]["event"] == event
        mail_calls["apply_async"].assert_called_once()
        async_kwargs = mail_calls["apply_async"].call_args.kwargs["kwargs"]
        assert async_kwargs["to"] == ["reset-me@example.org"]
        assert async_kwargs["event_id"] is None


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(6, 8),
    ids=[f"C2-B{step}-G-KQ-06" for step in range(6, 8)],
)
def test_c2_reset_password_swallows_broker_oserror(monkeypatch, step):
    with scopes_disabled():
        event = EventFactory()
        user = UserFactory(email="broker-down@example.org")

    mail_calls = _patch_mail_external_stubs(
        monkeypatch, step, dispatch_error=OSError("broker unreachable")
    )

    user_module.reset_password(user, event=event)

    user.refresh_from_db()
    assert user.pw_reset_token and len(user.pw_reset_token) == 32
    assert user.logged_actions().filter(action_type="pretalx.user.password.reset").exists()
    mail_calls["apply_async"].assert_called_once()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(6, 8),
    ids=[f"C2-B{step}-G-KQ-07" for step in range(6, 8)],
)
def test_c2_reset_password_empty_email_raises_value_error_and_rolls_back(monkeypatch, step):
    with scopes_disabled():
        user = UserFactory(email="")

    _patch_mail_external_stubs(monkeypatch, step)

    with pytest.raises(ValueError, match="empty mail.to"):
        user_module.reset_password(user)

    user.refresh_from_db()
    assert user.pw_reset_token is None


# ---------------------------------------------------------------------------
# C2-IF-11: change_password -> send_system_mail (L186)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(2, 8),
    ids=[f"C2-B{step}-G-HU-03" for step in range(2, 8)],
)
def test_c2_change_password_updates_clears_token_sends_mail_and_logs(monkeypatch, step):
    with scopes_disabled():
        user = UserFactory(
            email="change-me@example.org",
            pw_reset_token="old-token-12345678901234567890ab",
            pw_reset_time=now(),
        )

    stub_send = None
    mail_calls = None
    if _interface_is_stubbed("send_system_mail", step):
        stub_send = MagicMock()
        monkeypatch.setattr(user_module, "send_system_mail", stub_send)
    else:
        mail_calls = _patch_mail_external_stubs(monkeypatch, step)

    user_module.change_password(user, "UpdatedSecret!99")

    user.refresh_from_db()
    assert user.check_password("UpdatedSecret!99")
    assert user.pw_reset_token is None
    assert user.pw_reset_time is None
    assert user.logged_actions().filter(action_type="pretalx.user.password.update").exists()

    if stub_send is not None:
        stub_send.assert_called_once()
        kwargs = stub_send.call_args.kwargs
        assert kwargs["to"] == "change-me@example.org"
        assert kwargs["context_kwargs"] == {"user": user}
    else:
        assert len(mail_calls["render"]) == 1
        mail_calls["apply_async"].assert_called_once()
        async_kwargs = mail_calls["apply_async"].call_args.kwargs["kwargs"]
        assert async_kwargs["to"] == ["change-me@example.org"]
        assert async_kwargs["event_id"] is None


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    range(6, 8),
    ids=[f"C2-B{step}-G-KQ-08" for step in range(6, 8)],
)
def test_c2_change_password_swallows_broker_oserror(monkeypatch, step):
    with scopes_disabled():
        user = UserFactory(email="change-broker-down@example.org")

    mail_calls = _patch_mail_external_stubs(
        monkeypatch, step, dispatch_error=OSError("broker unreachable")
    )

    user_module.change_password(user, "UpdatedSecret!99")

    user.refresh_from_db()
    assert user.check_password("UpdatedSecret!99")
    assert user.logged_actions().filter(action_type="pretalx.user.password.update").exists()
    mail_calls["apply_async"].assert_called_once()
