"""C3 bottom-up integration tests using real production modules and Django DB."""

import pytest
from django.core import mail as django_mail
from django.core.mail import mailers
from django.core.mail.exceptions import InvalidMailer
from django.test import override_settings
from django.utils.safestring import SafeString, mark_safe
from django_scopes import scopes_disabled

from pretalx.common.exceptions import SendMailException
from pretalx.common.ssrf import should_block_access
from pretalx.common.templatetags.rich_text import (
    render_mail_body,
    render_markdown_abslinks,
)
from pretalx.common.text.formatting import (
    MODE_HTML,
    MODE_PLAIN,
    EmailAlternativeString,
    FormattedString,
    format_map,
)
from pretalx.mail.domain.context import MailContext, get_mail_context
from pretalx.mail.domain.render import (
    build_trusted_mail,
    delivery_html_body,
    render_to_mail,
)
from pretalx.mail.domain.smtp import deliver_persisted, mail_backend_for_event
from pretalx.mail.enums import QueuedMailStates
from pretalx.mail.models import QueuedMail
from pretalx.mail.smtp import SMTP, SMTP_SSL, CustomSMTPBackend, create_connection
from tests.factories import EventFactory, QueuedMailFactory, SpeakerFactory, UserFactory

pytestmark = pytest.mark.integration
LOCMEM = {"default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}}


# ---------------------------------------------------------------------------
# B1 — Leaf modules:
#   common.exceptions, common.ssrf, common.templatetags.rich_text,
#   common.text.formatting, mail.models, mail.domain.context
# ---------------------------------------------------------------------------


def test_C3_B1_send_mail_exception_carries_message():
    """C3-B1-L-01: SendMailException is an Exception carrying the exact message."""
    exc = SendMailException("err")
    assert isinstance(exc, Exception)
    assert str(exc) == "err"


def test_C3_B1_should_block_access_allows_public_ip():
    """C3-B1-L-02: Public IPv4 address passes SSRF check."""
    assert should_block_access(("93.184.216.34", 25)) == (False, None)


def test_C3_B1_should_block_access_blocks_non_public():
    """C3-B1-G-KQ-01: Loopback, private, RFC 6598 CGNAT, and multicast are blocked."""
    cases = [
        ("127.0.0.1", "local address"),
        ("10.0.0.1", "private address"),
        ("::ffff:100.64.0.1", "RFC 6598"),
        ("224.0.0.1", "multicast address"),
    ]
    for ip, expected_fragment in cases:
        blocked, msg = should_block_access((ip, 25))
        assert blocked is True
        assert msg is not None and expected_fragment in msg


def test_C3_B1_rich_text_renders_and_sanitizes():
    """C3-B1-L-03: render_mail_body and render_markdown_abslinks sanitize and linkify."""
    rendered_mail = render_mail_body("https://ok.com <span>https://raw.com</span>")
    assert isinstance(rendered_mail, SafeString)
    assert 'href="https://ok.com"' in rendered_mail
    assert "<span>https://raw.com</span>" in rendered_mail
    assert 'href="https://raw.com"' not in rendered_mail
    assert render_mail_body("") == ""

    rendered_abs = render_markdown_abslinks("https://ok.com <script>alert(1)</script>")
    assert isinstance(rendered_abs, SafeString)
    assert 'href="https://ok.com"' in rendered_abs
    assert "<script>" not in rendered_abs
    assert render_markdown_abslinks("") == ""


def test_C3_B1_formatting_modes_and_missing_key():
    """C3-B1-L-04: format_map splits EmailAlternativeString by mode and raises KeyError."""
    alt = EmailAlternativeString(plain="P", html="<b>H</b>")
    plain_out = format_map("{val}", {"val": alt}, mode=MODE_PLAIN)
    html_out = format_map("{val}", {"val": alt}, mode=MODE_HTML)
    assert isinstance(plain_out, FormattedString)
    assert plain_out == "P"
    assert isinstance(html_out, FormattedString)
    assert html_out == "<b>H</b>"

    with pytest.raises(KeyError):
        format_map("{missing_key}", {"val": alt}, mode=MODE_PLAIN)


@pytest.mark.django_db
def test_C3_B1_get_mail_context_with_event_and_safe_extra():
    """C3-B1-L-05: get_mail_context builds MailContext with event placeholders and safe extras."""
    event = EventFactory()
    with scopes_disabled():
        ctx = get_mail_context(event=event, safe_extra_context={"name": mark_safe("Ada")})
    assert isinstance(ctx, MailContext)
    assert ctx["name"] == "Ada"
    assert len(ctx.placeholders) > 0


def test_C3_B1_get_mail_context_rejects_raw_str():
    """C3-B1-G-KQ-02: get_mail_context rejects unmarked raw str in safe_extra_context."""
    with pytest.raises(TypeError):
        get_mail_context(safe_extra_context={"name": "raw"})


@pytest.mark.django_db
def test_C3_B1_queued_mail_unsaved_defaults():
    """C3-B1-L-06: Constructing QueuedMail directly keeps it unsaved with DRAFT defaults."""
    before = QueuedMail.objects.count()
    mail = QueuedMail(subject="S", text="T")
    assert mail._state.adding is True
    assert mail.pk is None
    assert mail.state == QueuedMailStates.DRAFT
    assert mail.to is None
    assert QueuedMail.objects.count() == before


# ---------------------------------------------------------------------------
# B2 — + mail.smtp (IF-14)
# ---------------------------------------------------------------------------


def test_C3_B2_create_connection_blocks_loopback():
    """C3-B2-G-KQ-01: create_connection raises OSError on loopback 127.0.0.1."""
    with pytest.raises(OSError, match="local address"):
        create_connection(("127.0.0.1", 25))


def test_C3_B2_create_connection_blocks_ipv4_mapped_cgnat():
    """C3-B2-G-TS-01: create_connection blocks IPv4-mapped CGNAT ::ffff:100.64.0.1."""
    with pytest.raises(OSError, match="RFC 6598"):
        create_connection(("::ffff:100.64.0.1", 25))


def test_C3_B2_create_connection_blocks_private_and_multicast():
    """C3-B2-G-KQ-02: create_connection blocks private 10.0.0.1 and multicast 224.0.0.1."""
    with pytest.raises(OSError, match="private address"):
        create_connection(("10.0.0.1", 25))
    with pytest.raises(OSError, match="multicast address"):
        create_connection(("224.0.0.1", 25))


# ---------------------------------------------------------------------------
# B3 — + mail.domain.render (IF-01..IF-09)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_C3_B3_render_to_mail_with_event_and_safe_context():
    """C3-B3-L-01: render_to_mail collaborates with real context, formatting, rich_text, QueuedMail."""
    event = EventFactory()
    before = QueuedMail.objects.count()
    with scopes_disabled():
        mail = render_to_mail(
            subject_template="Hi {name}",
            text_template="Hello {name}",
            event=event,
            locale="en",
            safe_extra_context={"name": mark_safe("Ada")},
        )
    assert isinstance(mail, QueuedMail)
    assert mail._state.adding is True
    assert mail.pk is None
    assert mail.state == QueuedMailStates.DRAFT
    assert mail.to is None
    assert isinstance(mail.subject, FormattedString)
    assert str(mail.subject) == "Hi Ada"
    assert str(mail.text) == "Hello Ada"
    assert isinstance(mail.text_html, SafeString)
    assert "Hello Ada" in mail.text_html
    assert QueuedMail.objects.count() == before


@pytest.mark.django_db
def test_C3_B3_render_to_mail_truncation_and_email_alternative():
    """C3-B3-G-TS-01: >200 char subject truncates to 199 with ellipsis; EmailAlternativeString splits modes."""
    event = EventFactory()
    alt = EmailAlternativeString(
        plain="PLAIN_VAL", html="<span>https://untrusted.com</span>"
    )
    with scopes_disabled():
        mail = render_to_mail(
            subject_template="A" * 205,
            text_template="Body {alt} and https://trusted.com",
            event=event,
            locale="en",
            safe_extra_context={"alt": alt},
        )
    assert isinstance(mail.subject, FormattedString)
    assert len(mail.subject) == 199
    assert mail.subject.endswith("…")
    assert mail.text == "Body PLAIN_VAL and https://trusted.com"
    assert "<span>https://untrusted.com</span>" in mail.text_html
    assert '<a href="https://trusted.com"' in mail.text_html


@pytest.mark.django_db
def test_C3_B3_render_to_mail_missing_subject_key_raises_send_error():
    """C3-B3-G-KQ-01: Missing key in subject_template raises SendMailException."""
    event = EventFactory()
    with scopes_disabled(), pytest.raises(SendMailException, match="Experienced KeyError"):
        render_to_mail(
            subject_template="Hi {missing_sub}",
            text_template="Ok",
            event=event,
            locale="en",
        )


@pytest.mark.django_db
def test_C3_B3_render_to_mail_missing_text_key_raises_send_error():
    """C3-B3-G-KQ-02: Missing key in text_template raises SendMailException."""
    event = EventFactory()
    with scopes_disabled(), pytest.raises(SendMailException, match="Experienced KeyError"):
        render_to_mail(
            subject_template="Ok",
            text_template="Missing {unknown_key}",
            event=event,
            locale="en",
        )


@pytest.mark.django_db
def test_C3_B3_render_to_mail_raw_str_context_raises_type_error():
    """C3-B3-G-KQ-03: TypeError from get_mail_context propagates out of render_to_mail."""
    event = EventFactory()
    with scopes_disabled(), pytest.raises(TypeError):
        render_to_mail(
            subject_template="Subject",
            text_template="Body {name}",
            event=event,
            locale="en",
            safe_extra_context={"name": "raw-unmarked-string"},
        )


@pytest.mark.django_db
def test_C3_B3_render_to_mail_eventless_unsaved_mail():
    """C3-B3-G-HU-01: event=None system mail leaves event=None and writes nothing to DB."""
    before = QueuedMail.objects.count()
    with scopes_disabled():
        mail = render_to_mail(
            subject_template="Sys",
            text_template="Body",
            event=None,
            locale="en",
            safe_extra_context=None,
        )
    assert mail.event is None
    assert mail.pk is None
    assert mail._state.adding is True
    assert QueuedMail.objects.count() == before


@pytest.mark.django_db
def test_C3_B3_build_trusted_mail_returns_unsaved_safe_mail():
    """C3-B3-L-02: build_trusted_mail returns unsaved QueuedMail with truncated SafeStrings."""
    event = EventFactory()
    before = QueuedMail.objects.count()
    with scopes_disabled():
        mail = build_trusted_mail(
            event=event,
            to="a@example.net",
            subject="X" * 205,
            text="Trusted **body**",
            locale="en",
        )
    assert isinstance(mail, QueuedMail)
    assert isinstance(mail.subject, SafeString)
    assert isinstance(mail.text, SafeString)
    assert len(mail.subject) == 199
    assert mail.subject.endswith("…")
    assert mail.text_html is None
    assert mail.pk is None
    assert mail._state.adding is True
    assert QueuedMail.objects.count() == before


def test_C3_B3_delivery_html_body_abslinks_empty_and_preset():
    """C3-B3-L-03: delivery_html_body handles fallback abslinks, empty text, and preset HTML."""
    m_fallback = QueuedMail(
        subject="S",
        text="Go https://pretalx.com <script>x()</script>",
        text_html=None,
    )
    html_out = delivery_html_body(m_fallback)
    assert isinstance(html_out, SafeString)
    assert 'href="https://pretalx.com"' in html_out
    assert "<script>" not in html_out

    m_empty = QueuedMail(subject="S", text="", text_html=None)
    assert delivery_html_body(m_empty) == ""

    m_preset = QueuedMail(
        subject="S",
        text="Ignored https://pretalx.com",
        text_html="<p>Preset</p>",
    )
    preset_out = delivery_html_body(m_preset)
    assert isinstance(preset_out, SafeString)
    assert "<p>Preset</p>" in preset_out
    assert "pretalx.com" not in preset_out


# ---------------------------------------------------------------------------
# B4 — + mail.domain.smtp (IF-10..IF-13, root)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C3_B4_deliver_persisted_event_with_signature_and_speaker():
    """C3-B4-L-01: deliver_persisted renders text+HTML with signature and sends via locmem."""
    event = EventFactory()
    event.mail_settings["signature"] = "Event Team"
    event.save()
    speaker_user = UserFactory(email="speaker@pretalx.test")
    speaker = SpeakerFactory(event=event, user=speaker_user)
    with scopes_disabled():
        queued = QueuedMailFactory(
            event=event,
            to="direct@pretalx.test",
            subject="Hello",
            text="Visit https://pretalx.com",
            text_html=None,
            locale="en",
        )
        queued.to_speakers.add(speaker)

    django_mail.outbox.clear()
    with scopes_disabled():
        assert deliver_persisted(queued) is None

    assert len(django_mail.outbox) == 1
    msg = django_mail.outbox[0]
    assert msg.to == ["direct@pretalx.test", "speaker@pretalx.test"]
    assert msg.body == "Visit https://pretalx.com\n-- \nEvent Team"
    assert msg.alternatives and msg.alternatives[0][1] == "text/html"
    html_out = msg.alternatives[0][0]
    assert "Event Team" in html_out
    assert 'href="https://pretalx.com"' in html_out


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C3_B4_deliver_persisted_eventless_preset_html():
    """C3-B4-G-TS-01: deliver_persisted handles event=None with pre-rendered text_html."""
    with scopes_disabled():
        queued = QueuedMail.objects.create(
            event=None,
            to="sys@pretalx.test",
            subject="System notice",
            text="Plain body",
            text_html="<p>Ready</p>",
            locale="en",
        )

    django_mail.outbox.clear()
    with scopes_disabled():
        assert deliver_persisted(queued) is None

    assert len(django_mail.outbox) == 1
    msg = django_mail.outbox[0]
    assert msg.body == "Plain body"
    assert "-- " not in msg.body
    assert "Ready" in msg.alternatives[0][0]


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C3_B4_deliver_persisted_no_reachable_recipients_raises():
    """C3-B4-G-KQ-01: No reachable recipients raises SendMailException without sending."""
    event = EventFactory()
    speaker = SpeakerFactory(event=event, user=None)
    with scopes_disabled():
        queued = QueuedMailFactory(event=event, to="", text="Ignored")
        queued.to_speakers.add(speaker)

    django_mail.outbox.clear()
    with scopes_disabled(), pytest.raises(SendMailException, match="No reachable recipients"):
        deliver_persisted(queued)

    assert len(django_mail.outbox) == 0


@pytest.mark.django_db
def test_C3_B4_mail_backend_for_event_custom_tls():
    """C3-B4-L-02: smtp_use_custom=True resolves CustomSMTPBackend with timeout=600 and SMTP."""
    event = EventFactory()
    event.mail_settings.update(
        {
            "smtp_use_custom": True,
            "smtp_host": "smtp.pretalx.test",
            "smtp_port": 587,
            "smtp_username": "mailer",
            "smtp_password": "secret",
            "smtp_use_tls": True,
            "smtp_use_ssl": False,
        }
    )
    event.save()

    backend = mail_backend_for_event(event, force_custom=False)
    assert isinstance(backend, CustomSMTPBackend)
    assert backend.timeout == 600
    assert backend.host == "smtp.pretalx.test"
    assert backend.port == 587
    assert backend.username == "mailer"
    assert backend.password == "secret"
    assert backend.connection_class is SMTP


@pytest.mark.django_db
def test_C3_B4_mail_backend_for_event_force_custom_ssl():
    """C3-B4-G-TS-02: force_custom=True overrides smtp_use_custom=False with timeout=10 and SMTP_SSL."""
    event = EventFactory()
    event.mail_settings.update(
        {
            "smtp_use_custom": False,
            "smtp_host": "ssl.pretalx.test",
            "smtp_port": 465,
            "smtp_username": "ssluser",
            "smtp_password": "pw",
            "smtp_use_tls": False,
            "smtp_use_ssl": True,
        }
    )
    event.save()

    backend = mail_backend_for_event(event, force_custom=True)
    assert isinstance(backend, CustomSMTPBackend)
    assert backend.timeout == 10
    assert backend.connection_class is SMTP_SSL


@pytest.mark.django_db
def test_C3_B4_mail_backend_for_event_tls_and_ssl_raises_invalid_mailer():
    """C3-B4-G-KQ-02: Enabling both TLS and SSL causes CustomSMTPBackend to raise InvalidMailer."""
    event = EventFactory()
    event.mail_settings.update(
        {
            "smtp_use_custom": False,
            "smtp_host": "bad.pretalx.test",
            "smtp_port": 465,
            "smtp_username": "",
            "smtp_password": "",
            "smtp_use_tls": True,
            "smtp_use_ssl": True,
        }
    )
    event.save()

    with pytest.raises(InvalidMailer):
        mail_backend_for_event(event, force_custom=True)


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM)
def test_C3_B4_mail_backend_for_event_defaults_to_global_mailer():
    """C3-B4-G-KQ-03: Custom SMTP disabled returns default Django mailer."""
    event = EventFactory()
    event.mail_settings["smtp_use_custom"] = False
    event.save()

    backend = mail_backend_for_event(event, force_custom=False)
    assert type(backend) is type(mailers.default)
    assert not isinstance(backend, CustomSMTPBackend)


@pytest.mark.django_db
@override_settings(MAILERS=LOCMEM, CELERY_TASK_ALWAYS_EAGER=True)
def test_C3_B4_deliver_persisted_custom_smtp_loopback_blocked_by_ssrf():
    """C3-B4-G-HU-01: Custom SMTP pointing at 127.0.0.1 hits SSRF block during real delivery."""
    event = EventFactory()
    event.mail_settings.update(
        {
            "smtp_use_custom": True,
            "smtp_host": "127.0.0.1",
            "smtp_port": 25,
            "smtp_username": "",
            "smtp_password": "",
            "smtp_use_tls": False,
            "smtp_use_ssl": False,
        }
    )
    event.save()
    with scopes_disabled():
        queued = QueuedMailFactory(
            event=event,
            to="direct@pretalx.test",
            subject="Loopback block test",
            text="Should be blocked by SSRF before socket connect",
            text_html=None,
            locale="en",
        )

    django_mail.outbox.clear()
    with scopes_disabled(), pytest.raises(OSError, match="local address"):
        deliver_persisted(queued)

    assert len(django_mail.outbox) == 0
