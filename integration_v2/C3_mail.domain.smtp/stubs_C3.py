"""Generated cluster stub map for C3. Do not edit by hand.
Source: tools/integration_v2/build_cluster_dossiers.py + I1/I2 CSVs.
"""

CLUSTER_MODULES = (
    "mail.domain.smtp",
    "common.exceptions",
    "mail.domain.render",
    "mail.smtp",
    "common.ssrf",
    "common.templatetags.rich_text",
    "common.text.formatting",
    "mail.domain.context",
    "mail.models",
)

INSTALL_ORDER = CLUSTER_MODULES

INTERFACE_STUBS = {
    0: {
        "pretalx.mail.domain.smtp.SendMailException": "pretalx.common.exceptions",
    },
    1: {
        "pretalx.mail.domain.smtp.delivery_html": "pretalx.mail.domain.render",
        "pretalx.mail.domain.smtp.delivery_text": "pretalx.mail.domain.render",
    },
    2: {
        "pretalx.mail.domain.smtp.CustomSMTPBackend": "pretalx.mail.smtp",
    },
    3: {
        "pretalx.mail.smtp.should_block_access": "pretalx.common.ssrf",
    },
    4: {
        "pretalx.mail.domain.render.render_mail_body": "pretalx.common.templatetags.rich_text",
        "pretalx.mail.domain.render.render_markdown_abslinks": "pretalx.common.templatetags.rich_text",
    },
    5: {
        "pretalx.mail.domain.render.FormattedString": "pretalx.common.text.formatting",
        "pretalx.mail.domain.render.format_map": "pretalx.common.text.formatting",
    },
    6: {
        "pretalx.mail.domain.render.get_mail_context": "pretalx.mail.domain.context",
    },
    7: {
        "pretalx.mail.domain.render.QueuedMail": "pretalx.mail.models",
    },
}

BACK_EDGE_STUBS = {
    5: {
        "pretalx.common.templatetags.rich_text.sl": "pretalx.common.views.redirect",
    },
    7: {
        "pretalx.mail.domain.context.LinkMailTextPlaceholder": "pretalx.mail.domain.placeholders",
        "pretalx.mail.domain.context.Recipient": "pretalx.mail.domain.recipient",
        "pretalx.mail.domain.context.TrustedPlainMailTextPlaceholder": "pretalx.mail.domain.placeholders",
        "pretalx.mail.domain.context.UntrustedMarkdownMailTextPlaceholder": "pretalx.mail.domain.placeholders",
        "pretalx.mail.domain.context.UntrustedPlainMailTextPlaceholder": "pretalx.mail.domain.placeholders",
        "pretalx.mail.domain.context.UntrustedSpeakerNameMailTextPlaceholder": "pretalx.mail.domain.placeholders",
        "pretalx.mail.domain.context.get_current_notifications": "pretalx.schedule.domain.notifications",
        "pretalx.mail.domain.context.get_full_notifications": "pretalx.schedule.domain.notifications",
        "pretalx.mail.domain.context.get_notification_date_format": "pretalx.schedule.domain.notifications",
        "pretalx.mail.domain.context.recipient_account": "pretalx.mail.domain.recipient",
        "pretalx.mail.domain.context.recipient_speaker": "pretalx.mail.domain.recipient",
        "pretalx.mail.domain.context.register_mail_placeholders": "pretalx.mail.signals",
        "pretalx.mail.domain.context.render_notifications": "pretalx.schedule.domain.notifications",
    },
}

EXTERNAL_STUBS = (
    "pretalx.common.views.redirect.safelink",
    "pretalx.mail.domain.placeholders.LinkMailTextPlaceholder",
    "pretalx.mail.domain.placeholders.TrustedPlainMailTextPlaceholder",
    "pretalx.mail.domain.placeholders.UntrustedMarkdownMailTextPlaceholder",
    "pretalx.mail.domain.placeholders.UntrustedPlainMailTextPlaceholder",
    "pretalx.mail.domain.placeholders.UntrustedSpeakerNameMailTextPlaceholder",
    "pretalx.mail.domain.recipient.Recipient",
    "pretalx.mail.domain.recipient.recipient_account",
    "pretalx.mail.domain.recipient.recipient_speaker",
    "pretalx.mail.signals.register_mail_placeholders",
    "pretalx.schedule.domain.notifications.get_current_notifications",
    "pretalx.schedule.domain.notifications.get_full_notifications",
    "pretalx.schedule.domain.notifications.get_notification_date_format",
    "pretalx.schedule.domain.notifications.render_notifications",
)

def real_modules(step: int) -> tuple[str, ...]:
    """Modules installed as real after this zero-based step."""
    if step < 0 or step >= len(INSTALL_ORDER):
        raise ValueError(f"step must be in 0..{len(INSTALL_ORDER) - 1}")
    return INSTALL_ORDER[: step + 1]

def stubbed_modules(step: int) -> tuple[str, ...]:
    """C3 modules still stubbed after this zero-based step."""
    real = set(real_modules(step))
    return tuple(module for module in CLUSTER_MODULES if module not in real)
