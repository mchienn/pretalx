"""C2 bottom-up integration tests using real production modules and Django DB.

Thứ tự lắp (integration_bottom_up/C2/thu_tu_lap.md):
  B1  lá: common.views.helpers, common.domain.queries.log, common.exceptions,
      mail.domain.send, person.signals
  B2  + common.views.redirect          (IF-03, IF-04, IF-05)
  B3  + person.domain.user             (IF-06 .. IF-11)
  B4  + cfp.views.auth                 (IF-01, IF-02) = toàn bộ cụm

Không dùng monkeypatch, MagicMock hay stub. Môi trường thật của test: CSDL
test, Celery đồng bộ (CELERY_TASK_ALWAYS_EAGER), backend thư locmem của Django.
Receiver của signal ``delete_user`` được kết nối thật để quan sát tham số.
"""

import datetime as dt
from contextlib import contextmanager
from urllib.parse import quote

import pytest
from django.contrib.messages import get_messages
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core import mail as django_mail
from django.test import RequestFactory
from django.urls import reverse
from django.utils.timezone import now

from pretalx.cfp.views.auth import RecoverView, VerifyView
from pretalx.common.domain.queries.log import actions_by
from pretalx.common.exceptions import UserDeletionError
from pretalx.common.models import ActivityLog
from pretalx.common.views.helpers import get_htmx_current_url, htmx_redirect, is_htmx
from pretalx.common.views.redirect import get_login_redirect
from pretalx.mail.domain.send import send_system_mail
from pretalx.person import signals as person_signals
from pretalx.person.domain import user as user_module
from pretalx.person.models import User
from tests.factories import (
    ActivityLogFactory,
    EventFactory,
    SubmissionFactory,
    TeamFactory,
    UserFactory,
)

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def _request(path, *, event=None, user=None, headers=None):
    extra = {
        f"HTTP_{key.upper().replace('-', '_')}": value
        for key, value in (headers or {}).items()
    }
    request = RequestFactory().get(path, **extra)
    request.session = {}
    request._messages = FallbackStorage(request)
    if event is not None:
        request.event = event
    if user is not None:
        request.user = user
    return request


@contextmanager
def _delete_user_receiver(receiver=None):
    """Kết nối receiver thật vào person.signals.delete_user trong lúc chạy ca."""
    received = []

    def default_receiver(sender, **kwargs):
        received.append(
            {
                "sender": sender,
                "user_pk": kwargs["user"].pk,
                "db_delete": kwargs.get("db_delete"),
                "user_in_db": User.objects.filter(pk=kwargs["user"].pk).exists(),
            }
        )

    handler = receiver or default_receiver
    person_signals.delete_user.connect(handler)
    try:
        yield received
    finally:
        person_signals.delete_user.disconnect(handler)


# --------------------------------------------------------------- B1: lá ----


def test_C2_B1_is_htmx_reads_hx_request_header():
    assert is_htmx(_request("/x/", headers={"HX-Request": "true"})) is True
    assert is_htmx(_request("/x/")) is False


def test_C2_B1_htmx_current_url_accepts_only_same_host():
    same = _request(
        "/x/", headers={"HX-Current-URL": "http://testserver/ev/schedule/?day=1"}
    )
    other = _request("/x/", headers={"HX-Current-URL": "https://evil.example/phish"})
    assert get_htmx_current_url(same) == "/ev/schedule/?day=1"
    assert get_htmx_current_url(other) is None
    assert get_htmx_current_url(_request("/x/")) is None


def test_C2_B1_htmx_redirect_builds_286_response():
    response = htmx_redirect("http://testserver/login/?next=%2Fa%2F")
    assert response.status_code == 286
    assert response["HX-Redirect"] == "http://testserver/login/?next=%2Fa%2F"


def test_C2_B1_actions_by_returns_only_logs_of_person():
    event = EventFactory()
    user = UserFactory()
    own = ActivityLogFactory(event=event, person=user, content_object=event)
    ActivityLogFactory(event=event, person=UserFactory(), content_object=event)
    assert list(actions_by(user)) == [own]


@pytest.mark.parametrize(
    ("to", "expected"),
    [("ada@example.org", "sent"), ("", "ValueError")],
    ids=["recipient", "empty-recipient"],
)
def test_C2_B1_send_system_mail_real_delivery(to, expected):
    if expected == "sent":
        send_system_mail(subject="Hello", text="Body text", to=to)
        assert [m.to for m in django_mail.outbox] == [[to]]
        assert django_mail.outbox[0].subject.endswith("Hello")
    else:
        with pytest.raises(ValueError, match="empty mail.to"):
            send_system_mail(subject="Hello", text="Body text", to=to)
        assert django_mail.outbox == []


def test_C2_B1_delete_user_signal_delivers_kwargs_to_receiver():
    user = UserFactory()
    with _delete_user_receiver() as received:
        person_signals.delete_user.send(None, user=user, db_delete=True)
    assert received == [
        {"sender": None, "user_pk": user.pk, "db_delete": True, "user_in_db": True}
    ]


def test_C2_B1_user_deletion_error_carries_message():
    with pytest.raises(UserDeletionError, match="Cannot delete user"):
        raise UserDeletionError("Cannot delete user <a@example.org>")


# ------------------------------------------- B2: + common.views.redirect ----


def test_C2_B2_non_htmx_request_gets_302_login_redirect():
    event = EventFactory()
    request = _request(f"/{event.slug}/submit/?next=/{event.slug}/me/&tab=profile", event=event)
    response = get_login_redirect(request)
    assert response.status_code == 302
    assert response.url == (
        f"{event.urls.login.full()}?next={quote(f'/{event.slug}/me/')}&tab=profile"
    )


def test_C2_B2_htmx_request_with_same_host_current_url():
    event = EventFactory()
    current = f"/{event.slug}/schedule/?day=1"
    request = _request(
        f"/{event.slug}/fragment/?ignored=1",
        event=event,
        headers={"HX-Request": "true", "HX-Current-URL": f"http://testserver{current}"},
    )
    response = get_login_redirect(request)
    assert response.status_code == 286
    assert response["HX-Redirect"] == f"{event.urls.login.full()}?next={quote(current)}"


def test_C2_B2_htmx_request_with_foreign_current_url_falls_back():
    event = EventFactory()
    request = _request(
        f"/{event.slug}/fragment/?keep=yes",
        event=event,
        headers={"HX-Request": "true", "HX-Current-URL": "https://evil.example/phish"},
    )
    response = get_login_redirect(request)
    assert response.status_code == 286
    assert response["HX-Redirect"] == (
        f"{event.urls.login.full()}?next={quote(f'/{event.slug}/fragment/')}&keep=yes"
    )
    assert "evil.example" not in response["HX-Redirect"]


def test_C2_B2_htmx_request_without_current_url_keeps_request_path():
    event = EventFactory()
    request = _request(
        f"/{event.slug}/fragment/", event=event, headers={"HX-Request": "true"}
    )
    response = get_login_redirect(request)
    assert response.status_code == 286
    assert response["HX-Redirect"] == (
        f"{event.urls.login.full()}?next={quote(f'/{event.slug}/fragment/')}"
    )


# ---------------------------------------------- B3: + person.domain.user ----


def test_C2_B3_deactivate_user_anonymises_and_emits_signal():
    event = EventFactory()
    user = UserFactory(name="Alice Example", email="alice@example.org", is_active=True)
    team = TeamFactory(organiser=event.organiser)
    team.members.add(user)
    with _delete_user_receiver() as received:
        user_module.deactivate_user(user)
    user.refresh_from_db()
    assert user.is_active is False
    assert user.name == "Deleted User"
    assert user.email.startswith("deleted_user_")
    assert not team.members.filter(pk=user.pk).exists()
    assert len(received) == 1
    assert received[0]["user_pk"] == user.pk


def test_C2_B3_deactivate_user_signal_db_delete_contract():
    """Theo person/signals.py: db_delete chỉ True khi User sắp bị xoá khỏi CSDL."""
    user = UserFactory(email="bob@example.org", is_active=True)
    with _delete_user_receiver() as received:
        user_module.deactivate_user(user)
    assert User.objects.filter(pk=user.pk).exists()
    assert len(received) == 1
    assert received[0]["db_delete"] is False, (
        "EO: db_delete=False vì User không bị xoá khỏi CSDL; "
        f"RO: receiver nhận db_delete={received[0]['db_delete']!r}"
    )


def test_C2_B3_shred_user_unlinks_logs_signals_and_deletes():
    event = EventFactory()
    user = UserFactory()
    user_pk = user.pk
    foreign_log = ActivityLogFactory(event=event, person=user, content_object=event)
    with _delete_user_receiver() as received:
        user_module.shred_user(user)
    assert not User.objects.filter(pk=user_pk).exists()
    foreign_log.refresh_from_db()
    assert foreign_log.person_id is None
    assert received == [
        {"sender": None, "user_pk": user_pk, "db_delete": True, "user_in_db": True}
    ]


@pytest.mark.parametrize("reason", ["submission", "team"])
def test_C2_B3_shred_user_refuses_user_with_data(reason):
    event = EventFactory()
    user = UserFactory(email="keep@example.org")
    if reason == "submission":
        submission = SubmissionFactory(event=event)
        submission.speakers.add(user.get_speaker(event))
    else:
        TeamFactory(organiser=event.organiser).members.add(user)
    log = ActivityLogFactory(event=event, person=user, content_object=event)
    with _delete_user_receiver() as received:
        with pytest.raises(UserDeletionError, match="keep@example.org"):
            user_module.shred_user(user)
    assert User.objects.filter(pk=user.pk).exists()
    log.refresh_from_db()
    assert log.person_id == user.pk
    assert received == []


def test_C2_B3_shred_user_receiver_error_rolls_back():
    user = UserFactory()
    event = EventFactory()
    log = ActivityLogFactory(event=event, person=user, content_object=event)

    def failing_receiver(sender, **kwargs):
        raise RuntimeError("receiver failed")

    with _delete_user_receiver(failing_receiver):
        with pytest.raises(RuntimeError, match="receiver failed"):
            user_module.shred_user(user)
    assert User.objects.filter(pk=user.pk).exists()
    log.refresh_from_db()
    assert log.person_id == user.pk


@pytest.mark.parametrize("orga", [False, True], ids=["cfp", "orga"])
def test_C2_B3_reset_password_sends_real_mail_with_token_url(orga):
    event = EventFactory()
    user = UserFactory(email="reset@example.org")
    user_module.reset_password(user, event=event, orga=orga)
    user.refresh_from_db()
    assert user.pw_reset_token and len(user.pw_reset_token) == 32
    assert user.pw_reset_time is not None
    assert [m.to for m in django_mail.outbox] == [["reset@example.org"]]
    route = "orga:event.auth.recover" if orga else "cfp:event.recover"
    path = reverse(route, kwargs={"token": user.pw_reset_token, "event": event.slug})
    assert path in django_mail.outbox[0].body
    assert user.logged_actions().filter(
        action_type="pretalx.user.password.reset"
    ).exists()


def test_C2_B3_reset_password_empty_email_rolls_back():
    user = UserFactory(email="")
    with pytest.raises(ValueError, match="empty mail.to"):
        user_module.reset_password(user)
    user.refresh_from_db()
    assert user.pw_reset_token is None
    assert django_mail.outbox == []


def test_C2_B3_change_password_sends_mail_and_clears_token():
    user = UserFactory(
        email="change@example.org", pw_reset_token="old-token", pw_reset_time=now()
    )
    user_module.change_password(user, "NewPassword!2026")
    user.refresh_from_db()
    assert user.check_password("NewPassword!2026")
    assert user.pw_reset_token is None
    assert user.pw_reset_time is None
    assert [m.to for m in django_mail.outbox] == [["change@example.org"]]
    assert user.logged_actions().filter(
        action_type="pretalx.user.password.update"
    ).exists()


def test_C2_B3_change_password_empty_email_rolls_back():
    user = UserFactory(email="", pw_reset_token="old-token", pw_reset_time=now())
    old_hash = user.password
    with pytest.raises(ValueError, match="empty mail.to"):
        user_module.change_password(user, "NewPassword!2026")
    user.refresh_from_db()
    assert user.password == old_hash
    assert user.pw_reset_token == "old-token"


# ------------------------------------------------ B4: + cfp.views.auth ----


def _verify_view(request):
    view = VerifyView()
    view.request = request
    return view


def test_C2_B4_verify_view_other_user_gets_login_redirect():
    event = EventFactory()
    request = _request(f"/{event.slug}/me/", event=event, user=UserFactory())
    request.session["verification_next"] = f"/{event.slug}/custom-next/"
    target = reverse("cfp:event.user.submissions", kwargs={"event": event.slug})
    result = _verify_view(request).get_success_url(UserFactory())
    assert result == f"{event.urls.login}?next={quote(target)}"
    assert request.session["verification_next"] == f"/{event.slug}/custom-next/"


@pytest.mark.parametrize("has_next", [True, False], ids=["session-next", "no-next"])
def test_C2_B4_verify_view_same_user_uses_session_target(has_next):
    event = EventFactory()
    user = UserFactory()
    request = _request(f"/{event.slug}/me/", event=event, user=user)
    if has_next:
        request.session["verification_next"] = f"/{event.slug}/after-verify/"
    result = _verify_view(request).get_success_url(user)
    target = reverse("cfp:event.user.submissions", kwargs={"event": event.slug})
    assert result == (f"/{event.slug}/after-verify/" if has_next else target)
    assert "verification_next" not in request.session


def _recover(event, token, password="NewPassword!2026"):
    request = _request(f"/{event.slug}/reset/{token}", event=event)
    view = RecoverView()
    view.request = request
    view.kwargs = {"event": event.slug, "token": token}
    form = type("Form", (), {"cleaned_data": {"password": password}})()
    return request, view.form_valid(form)


def test_C2_B4_recover_view_valid_token_changes_password():
    event = EventFactory()
    token = "valid-reset-token-1234567890abcd"
    user = UserFactory(email="rec@example.org", pw_reset_token=token, pw_reset_time=now())
    request, response = _recover(event, token)
    assert response.status_code == 302
    assert response.url == reverse("cfp:event.login", kwargs={"event": event.slug})
    assert len(list(get_messages(request))) == 1
    user.refresh_from_db()
    assert user.check_password("NewPassword!2026")
    assert user.pw_reset_token is None
    assert [m.to for m in django_mail.outbox] == [["rec@example.org"]]


def test_C2_B4_recover_view_expired_token_is_rejected():
    event = EventFactory()
    token = "expired-reset-token-1234567890ab"
    user = UserFactory(pw_reset_token=token, pw_reset_time=now() - dt.timedelta(days=2))
    old_hash = user.password
    request, response = _recover(event, token)
    assert response.status_code == 302
    assert response.url == reverse("cfp:event.reset", kwargs={"event": event.slug})
    user.refresh_from_db()
    assert user.password == old_hash
    assert user.pw_reset_token == token
    assert django_mail.outbox == []


def test_C2_B4_recover_view_user_without_email_propagates_error():
    event = EventFactory()
    token = "noemail-reset-token-1234567890ab"
    user = UserFactory(email="", pw_reset_token=token, pw_reset_time=now())
    old_hash = user.password
    with pytest.raises(ValueError, match="empty mail.to"):
        _recover(event, token)
    user.refresh_from_db()
    assert user.password == old_hash
    assert user.pw_reset_token == token
