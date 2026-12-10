"""C3 top-down integration drivers (I6).

Each driver is repeated for every installation state from its first applicable
step through step 8. Dependent module aliases are patched at the caller,
following integration_v2/C3_mail.domain.smtp/stubs_C3.py.
"""

import importlib.util
import socket as real_socket
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from django.core import mail as django_mail
from django.core.mail.exceptions import InvalidMailer
from django.utils.safestring import SafeString, mark_safe
from django_scopes import scopes_disabled

from pretalx.common.exceptions import SendMailException
from pretalx.common.templatetags import rich_text as rich_text_module
from pretalx.common.text.formatting import EmailAlternativeString, FormattedString
from pretalx.mail import smtp as mail_smtp_module
from pretalx.mail.domain import context as mail_context_module
from pretalx.mail.domain import render as render_module
from pretalx.mail.domain import smtp as smtp_domain_module
from pretalx.mail.enums import QueuedMailStates
from pretalx.mail.models import QueuedMail
from pretalx.mail.smtp import SMTP, SMTP_SSL
from tests.factories import EventFactory, QueuedMailFactory, SpeakerFactory, UserFactory

pytestmark = pytest.mark.integration
_STUBS_PATH = (
    Path(__file__).resolve().parents[2]
    / "integration_v2"
    / "C3_mail.domain.smtp"
    / "stubs_C3.py"
)
_STUBS_SPEC = importlib.util.spec_from_file_location("c3_stubs_for_tests", _STUBS_PATH)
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


def _patch_back_edges(monkeypatch, step):
    """Patch external/back-edge dependencies registered in stubs_C3.py."""
    modules = {
        "pretalx.common.templatetags.rich_text": rich_text_module,
        "pretalx.mail.domain.context": mail_context_module,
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
            if not any(
                item == target_module or item.startswith(target_module + ".")
                for item in external
            ):
                continue
            if attribute == "sl":
                monkeypatch.setattr(
                    modules[module_name],
                    attribute,
                    SimpleNamespace(safelink=lambda *a, **kw: ""),
                )
            elif attribute == "register_mail_placeholders":
                monkeypatch.setattr(
                    modules[module_name],
                    attribute,
                    SimpleNamespace(send=MagicMock(return_value=[])),
                )
            elif attribute == "recipient_account":
                monkeypatch.setattr(
                    modules[module_name], attribute, lambda user: bool(user)
                )
            elif attribute == "recipient_speaker":
                monkeypatch.setattr(
                    modules[module_name], attribute, lambda speaker: bool(speaker)
                )
            else:
                monkeypatch.setattr(
                    modules[module_name], attribute, MagicMock(name=f"ext_{attribute}")
                )


class _DummySendMailException(Exception):
    pass


class _StubSocket:
    def __init__(self, af, st, pr, state):
        self.state = state
        self.calls = []
        state["sockets"].append(self)

    def settimeout(self, timeout):
        self.calls.append(("settimeout", timeout))

    def bind(self, addr):
        self.calls.append(("bind", addr))

    def connect(self, sa):
        self.calls.append(("connect", sa))

    def close(self):
        self.calls.append(("close",))


def _stub_socket_env(monkeypatch, step, *, addrs, blocked_ips=None):
    blocked_ips = blocked_ips or set()
    state = {"addrs": list(addrs), "sockets": [], "ssrf_calls": []}
    fake_socket = SimpleNamespace(
        getaddrinfo=lambda h, p, f, t: [
            (2, 1, 6, "", (addr, p)) for addr in state["addrs"]
        ],
        socket=lambda af, st, pr: _StubSocket(af, st, pr, state),
        SOCK_STREAM=real_socket.SOCK_STREAM,
        _GLOBAL_DEFAULT_TIMEOUT=real_socket._GLOBAL_DEFAULT_TIMEOUT,
    )
    monkeypatch.setattr(mail_smtp_module, "socket", fake_socket)
    if _interface_is_stubbed("should_block_access", step):
        def stub_ssrf(sa):
            state["ssrf_calls"].append(sa)
            if sa[0] in blocked_ips:
                return True, f"blocked {sa[0]}"
            return False, None

        monkeypatch.setattr(mail_smtp_module, "should_block_access", stub_ssrf)
    return state


def _stub_render_chain(monkeypatch, step):
    """Patch not-yet-installed dependencies of mail.domain.render for a step."""
    calls = {"ctx": [], "fmt": [], "body": [], "fstr": [], "mail": []}
    _patch_back_edges(monkeypatch, step)

    if _interface_is_stubbed("get_mail_context", step):
        def stub_ctx(*, safe_extra_context=None, **kw):
            calls["ctx"].append((safe_extra_context, kw))
            values = dict(safe_extra_context or {})
            values.update(kw)
            return values

        monkeypatch.setattr(render_module, "get_mail_context", stub_ctx)

    if _interface_is_stubbed("format_map", step):
        def stub_fmt(template, context, mode=1):
            calls["fmt"].append((template, context, mode))
            rendered = str(template)
            if isinstance(context, dict):
                for key, val in context.items():
                    rendered = rendered.replace("{" + str(key) + "}", str(val))
            return rendered

        monkeypatch.setattr(render_module, "format_map", stub_fmt)

    if _interface_is_stubbed("FormattedString", step):
        def stub_fstr(val):
            calls["fstr"].append(val)
            return str(val)

        monkeypatch.setattr(render_module, "FormattedString", stub_fstr)

    if _interface_is_stubbed("render_mail_body", step):
        def stub_body(text):
            calls["body"].append(text)
            return mark_safe(f"<p>{text}</p>")

        monkeypatch.setattr(render_module, "render_mail_body", stub_body)

    if _interface_is_stubbed("render_markdown_abslinks", step):
        def stub_abslinks(text):
            calls["body"].append(text)
            return mark_safe(f"<p>{text}</p>")

        monkeypatch.setattr(render_module, "render_markdown_abslinks", stub_abslinks)

    if _interface_is_stubbed("QueuedMail", step):
        def stub_queued_mail(**kw):
            calls["mail"].append(kw)
            return SimpleNamespace(pk=None, state=QueuedMailStates.DRAFT, **kw)

        monkeypatch.setattr(render_module, "QueuedMail", stub_queued_mail)

    return calls


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(9), ids=lambda step: f"C3-B{step}-L-01")
def test_C3_deliver_persisted_with_signature_and_markdown(step, monkeypatch, mailoutbox):
    """L/G-HU: deliver_persisted renders text+HTML and delivers via locmem outbox."""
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

    _patch_back_edges(monkeypatch, step)
    if _interface_is_stubbed("delivery_text", step):
        monkeypatch.setattr(
            smtp_domain_module, "delivery_text", lambda m: f"STUB_TEXT:{m.text}"
        )
    if _interface_is_stubbed("delivery_html", step):
        monkeypatch.setattr(
            smtp_domain_module, "delivery_html", lambda m: f"<html><body>{m.text}</body></html>"
        )
    if not _interface_is_stubbed("delivery_html", step) and _interface_is_stubbed(
        "render_markdown_abslinks", step
    ):
        monkeypatch.setattr(
            render_module,
            "render_markdown_abslinks",
            lambda txt: mark_safe(f"<p>{txt}</p>"),
        )

    mailoutbox.clear()
    with scopes_disabled():
        assert smtp_domain_module.deliver_persisted(queued) is None

    assert len(mailoutbox) == 1
    msg = mailoutbox[0]
    assert msg.to == ["direct@pretalx.test", "speaker@pretalx.test"]
    if step >= 2:
        assert msg.body == "Visit https://pretalx.com\n-- \nEvent Team"
        assert msg.alternatives and msg.alternatives[0][1] == "text/html"
        html_out = msg.alternatives[0][0]
        assert "Event Team" in html_out
        if step >= 5:
            assert 'href="https://pretalx.com"' in html_out


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(9), ids=lambda step: f"C3-B{step}-G-KQ-01")
def test_C3_deliver_persisted_no_reachable_recipients_raises(step, monkeypatch, mailoutbox):
    """L/G-KQ: empty to + speaker without email raises SendMailException before render."""
    event = EventFactory()
    speaker = SpeakerFactory(event=event, user=None)
    with scopes_disabled():
        queued = QueuedMailFactory(event=event, to="", text="Ignored")
        queued.to_speakers.add(speaker)

    exc_cls = (
        _DummySendMailException
        if _interface_is_stubbed("SendMailException", step)
        else SendMailException
    )
    if _interface_is_stubbed("SendMailException", step):
        monkeypatch.setattr(smtp_domain_module, "SendMailException", exc_cls)

    text_spy = MagicMock()
    html_spy = MagicMock()
    monkeypatch.setattr(smtp_domain_module, "delivery_text", text_spy)
    monkeypatch.setattr(smtp_domain_module, "delivery_html", html_spy)

    mailoutbox.clear()
    with scopes_disabled(), pytest.raises(exc_cls, match="No reachable recipients"):
        smtp_domain_module.deliver_persisted(queued)

    text_spy.assert_not_called()
    html_spy.assert_not_called()
    assert len(mailoutbox) == 0


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(2, 9), ids=lambda step: f"C3-B{step}-G-TS-01")
def test_C3_deliver_persisted_eventless_pre_rendered_html(step, monkeypatch, mailoutbox):
    """G-TS/G-KQ: event=None and preset text_html skips signature and abslinks fallback."""
    _patch_back_edges(monkeypatch, step)
    abslinks_spy = MagicMock()
    monkeypatch.setattr(render_module, "render_markdown_abslinks", abslinks_spy)

    with scopes_disabled():
        queued = QueuedMail.objects.create(
            event=None,
            to="sys@pretalx.test",
            subject="System notice",
            text="Plain body",
            text_html="<p>Ready</p>",
            locale="en",
        )

    mailoutbox.clear()
    with scopes_disabled():
        assert smtp_domain_module.deliver_persisted(queued) is None

    assert len(mailoutbox) == 1
    assert mailoutbox[0].body == "Plain body"
    assert ">Ready</p>" in mailoutbox[0].alternatives[0][0]
    abslinks_spy.assert_not_called()


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(9), ids=lambda step: f"C3-B{step}-L-02")
def test_C3_mail_backend_for_event_custom_tls(step, monkeypatch):
    """L/G-TS: smtp_use_custom=True resolves CustomSMTPBackend with timeout=600 and SMTP."""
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

    if _interface_is_stubbed("CustomSMTPBackend", step):
        monkeypatch.setattr(
            smtp_domain_module,
            "CustomSMTPBackend",
            lambda **kw: SimpleNamespace(**kw),
        )

    backend = smtp_domain_module.mail_backend_for_event(event, force_custom=False)
    assert backend.timeout == 600
    assert backend.host == "smtp.pretalx.test"
    assert backend.port == 587
    assert backend.username == "mailer"
    assert backend.password == "secret"
    assert backend.use_tls is True
    assert backend.use_ssl is False
    if step >= 3:
        assert backend.connection_class is SMTP


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(3, 9), ids=lambda step: f"C3-B{step}-G-TS-02")
def test_C3_mail_backend_for_event_force_custom_ssl(step):
    """G-TS: force_custom=True overrides smtp_use_custom=False with timeout=10 and SMTP_SSL."""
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
    backend = smtp_domain_module.mail_backend_for_event(event, force_custom=True)
    assert backend.timeout == 10
    assert backend.use_ssl is True
    assert backend.connection_class is SMTP_SSL


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(3, 9), ids=lambda step: f"C3-B{step}-G-KQ-02")
def test_C3_mail_backend_for_event_tls_and_ssl_conflict(step):
    """G-KQ: CustomSMTPBackend raises InvalidMailer when both TLS and SSL are True."""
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
    with pytest.raises(InvalidMailer, match="incompatible"):
        smtp_domain_module.mail_backend_for_event(event, force_custom=True)


@pytest.mark.parametrize("step", range(3, 9), ids=lambda step: f"C3-B{step}-L-03")
def test_C3_create_connection_allows_public_ip(step, monkeypatch):
    """L/G-TS: public IP passes should_block_access and opens stub socket with timeout."""
    state = _stub_socket_env(monkeypatch, step, addrs=["93.184.216.34"])
    sock = mail_smtp_module.create_connection(("smtp.pretalx.test", 587), timeout=10)
    assert len(state["sockets"]) == 1
    assert sock.calls == [
        ("settimeout", 10),
        ("connect", ("93.184.216.34", 587)),
    ]


@pytest.mark.parametrize("step", range(3, 9), ids=lambda step: f"C3-B{step}-G-KQ-03")
def test_C3_create_connection_blocks_loopback_ip(step, monkeypatch):
    """G-KQ/G-HU: loopback IP is rejected with OSError before creating any socket."""
    state = _stub_socket_env(
        monkeypatch, step, addrs=["127.0.0.1"], blocked_ips={"127.0.0.1"}
    )
    expected = "blocked 127.0.0.1" if step == 3 else "local address 127.0.0.1 blocked"
    with pytest.raises(OSError, match=expected):
        mail_smtp_module.create_connection(("localhost", 25))
    assert state["sockets"] == []


@pytest.mark.parametrize("step", range(4, 9), ids=lambda step: f"C3-B{step}-G-TS-03")
def test_C3_create_connection_blocks_ipv4_mapped_cgnat(step, monkeypatch):
    """G-TS/G-KQ: IPv4-mapped RFC 6598 CGNAT address is blocked by real SSRF check."""
    state = _stub_socket_env(monkeypatch, step, addrs=["::ffff:100.64.0.1"])
    with pytest.raises(OSError, match="RFC 6598"):
        mail_smtp_module.create_connection(("cgnat.pretalx.test", 587))
    assert state["sockets"] == []


@pytest.mark.parametrize("step", range(2, 9), ids=lambda step: f"C3-B{step}-G-TS-04")
def test_C3_delivery_html_body_markdown_sanitized(step, monkeypatch):
    """L/G-TS: text_html=None triggers render_markdown_abslinks and strips script tags."""
    _patch_back_edges(monkeypatch, step)
    if _interface_is_stubbed("render_markdown_abslinks", step):
        monkeypatch.setattr(
            render_module,
            "render_markdown_abslinks",
            lambda txt: mark_safe(f"<p>{txt}</p>"),
        )
    mail = SimpleNamespace(
        text_html=None,
        text="Visit https://pretalx.com <script>alert(1)</script>",
    )
    rendered = render_module.delivery_html_body(mail)
    assert isinstance(rendered, SafeString)
    if step >= 5:
        assert '<a href="https://pretalx.com"' in rendered
        assert "<script>" not in rendered


@pytest.mark.parametrize("step", range(5, 9), ids=lambda step: f"C3-B{step}-G-KQ-04")
def test_C3_delivery_html_body_empty_text(step, monkeypatch):
    """G-KQ: empty mail.text with text_html=None returns empty string from abslinks."""
    _patch_back_edges(monkeypatch, step)
    mail = SimpleNamespace(text_html=None, text="")
    assert render_module.delivery_html_body(mail) == ""


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(2, 9), ids=lambda step: f"C3-B{step}-L-04")
def test_C3_render_to_mail_full_chain(step, monkeypatch):
    """L/G-TS/G-HU: render_to_mail integrates context, formatting, rich_text, and QueuedMail."""
    event = EventFactory()
    _stub_render_chain(monkeypatch, step)
    with scopes_disabled():
        before_count = QueuedMail.objects.count()
        mail = render_module.render_to_mail(
            subject_template="Hello {name}",
            text_template="Check https://pretalx.com for {name}",
            event=event,
            locale="en",
            safe_extra_context={"name": mark_safe("Ada")},
        )
        after_count = QueuedMail.objects.count()

    assert mail.event is event
    assert mail.locale == "en"
    assert mail.subject == "Hello Ada"
    assert mail.text == "Check https://pretalx.com for Ada"
    if step >= 5:
        assert isinstance(mail.text_html, SafeString)
        assert '<a href="https://pretalx.com"' in mail.text_html
        assert "Ada" in mail.text_html
    if step >= 6:
        assert isinstance(mail.subject, FormattedString)
        assert isinstance(mail.text, FormattedString)
    if step >= 8:
        assert isinstance(mail, QueuedMail)
        assert mail._state.adding is True
        assert mail.pk is None
        assert after_count == before_count


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(6, 9), ids=lambda step: f"C3-B{step}-G-TS-05")
def test_C3_render_to_mail_truncation_and_email_alternative(step, monkeypatch):
    """G-TS: >200 char subject truncates to 199 with ellipsis; EmailAlternativeString splits plain/html."""
    event = EventFactory()
    _stub_render_chain(monkeypatch, step)
    alt = EmailAlternativeString(
        plain="PLAIN_VAL", html="<span>https://untrusted.com</span>"
    )
    with scopes_disabled():
        mail = render_module.render_to_mail(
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
@pytest.mark.parametrize("step", range(6, 9), ids=lambda step: f"C3-B{step}-G-KQ-05")
def test_C3_render_to_mail_missing_placeholder_raises_send_error(step, monkeypatch):
    """G-KQ: missing placeholder KeyError from format_map is wrapped as SendMailException."""
    event = EventFactory()
    _stub_render_chain(monkeypatch, step)
    with pytest.raises(SendMailException, match="Experienced KeyError"):
        render_module.render_to_mail(
            subject_template="Subject",
            text_template="Missing {unknown_key}",
            event=event,
        )


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(7, 9), ids=lambda step: f"C3-B{step}-G-KQ-06")
def test_C3_render_to_mail_unsafe_extra_context_raises_typeerror(step, monkeypatch):
    """G-KQ: plain str in safe_extra_context raises TypeError in real get_mail_context."""
    event = EventFactory()
    _stub_render_chain(monkeypatch, step)
    with pytest.raises(TypeError, match="safe_extra_context"):
        render_module.render_to_mail(
            subject_template="Hi {name}",
            text_template="Body {name}",
            event=event,
            safe_extra_context={"name": "raw-unmarked-string"},
        )


@pytest.mark.django_db
@pytest.mark.parametrize("step", [8], ids=lambda step: f"C3-B{step}-G-HU-01")
def test_C3_render_to_mail_eventless_unsaved_queued_mail(step, monkeypatch):
    """G-HU: event=None creates an unsaved DRAFT QueuedMail without touching DB."""
    _stub_render_chain(monkeypatch, step)
    with scopes_disabled():
        before_count = QueuedMail.objects.count()
        mail = render_module.render_to_mail(
            subject_template="Reset password",
            text_template="Use link",
            event=None,
            locale="en",
        )
        after_count = QueuedMail.objects.count()

    assert isinstance(mail, QueuedMail)
    assert mail.event is None
    assert mail.to is None
    assert mail.state == QueuedMailStates.DRAFT
    assert mail._state.adding is True
    assert mail.pk is None
    assert after_count == before_count


@pytest.mark.django_db
@pytest.mark.parametrize("step", range(2, 9), ids=lambda step: f"C3-B{step}-G-HU-02")
def test_C3_build_trusted_mail_unsaved_safe_strings(step, monkeypatch):
    """L/G-TS/G-HU: build_trusted_mail marks subject/text safe, truncates >200, and does not save."""
    event = EventFactory()
    _stub_render_chain(monkeypatch, step)
    with scopes_disabled():
        before_count = QueuedMail.objects.count()
        mail = render_module.build_trusted_mail(
            event=event,
            to="trusted@pretalx.test",
            subject="X" * 205,
            text="Trusted **body**",
            locale="vi",
        )
        after_count = QueuedMail.objects.count()

    assert mail.event is event
    assert mail.to == "trusted@pretalx.test"
    assert isinstance(mail.subject, SafeString)
    assert isinstance(mail.text, SafeString)
    assert len(mail.subject) == 199
    assert mail.subject.endswith("…")
    assert mail.text == "Trusted **body**"
    assert mail.locale == "vi"
    if step >= 8:
        assert isinstance(mail, QueuedMail)
        assert mail._state.adding is True
        assert mail.pk is None
        assert mail.text_html is None
        assert after_count == before_count
