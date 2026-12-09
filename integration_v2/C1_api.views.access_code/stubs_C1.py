"""Generated cluster stub map for C1. Do not edit by hand.
Source: tools/integration_v2/build_cluster_dossiers.py + I1/I2 CSVs.
"""

CLUSTER_MODULES = (
    "api.views.access_code",
    "submission.domain.access_code",
    "common.exceptions",
    "mail.domain.queue",
    "mail.domain.render",
    "mail.domain.send",
    "person.domain.queries.profile",
)

INSTALL_ORDER = CLUSTER_MODULES

INTERFACE_STUBS = {
    0: {
        "pretalx.api.views.access_code.can_delete_access_code": "pretalx.submission.domain.access_code",
    },
    1: {
        "pretalx.submission.domain.access_code.SubmissionError": "pretalx.common.exceptions",
    },
    2: {
        "pretalx.submission.domain.access_code.save_draft": "pretalx.mail.domain.queue",
    },
    3: {
        "pretalx.submission.domain.access_code.build_trusted_mail": "pretalx.mail.domain.render",
    },
    4: {
        "pretalx.submission.domain.access_code.send_draft": "pretalx.mail.domain.send",
    },
    5: {
        "pretalx.submission.domain.access_code.speaker_by_email": "pretalx.person.domain.queries.profile",
    },
}

BACK_EDGE_STUBS = {
    3: {
        "pretalx.mail.domain.queue.QueuedMail": "pretalx.mail.models",
        "pretalx.mail.domain.queue.Recipient": "pretalx.mail.domain.recipient",
        "pretalx.mail.domain.queue.render_template_to_mail": "pretalx.mail.domain.render",
        "pretalx.mail.domain.queue.send_draft": "pretalx.mail.domain.send",
    },
    4: {
        "pretalx.mail.domain.render.FormattedString": "pretalx.common.text.formatting",
        "pretalx.mail.domain.render.QueuedMail": "pretalx.mail.models",
        "pretalx.mail.domain.render.format_map": "pretalx.common.text.formatting",
        "pretalx.mail.domain.render.get_mail_context": "pretalx.mail.domain.context",
        "pretalx.mail.domain.render.render_mail_body": "pretalx.common.templatetags.rich_text",
        "pretalx.mail.domain.render.render_markdown_abslinks": "pretalx.common.templatetags.rich_text",
    },
    5: {
        "pretalx.mail.domain.send.mail_tasks": "pretalx.mail.tasks",
        "pretalx.mail.domain.send.queuedmail_post_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.queuedmail_pre_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.request_pre_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.task_send_draft": "pretalx.mail.tasks",
        "pretalx.mail.domain.send.to_recipients": "pretalx.mail.domain.smtp",
    },
}

EXTERNAL_STUBS = (
    "pretalx.common.templatetags.rich_text.render_mail_body",
    "pretalx.common.templatetags.rich_text.render_markdown_abslinks",
    "pretalx.common.text.formatting.FormattedString",
    "pretalx.common.text.formatting.format_map",
    "pretalx.mail.domain.context.get_mail_context",
    "pretalx.mail.domain.recipient.Recipient",
    "pretalx.mail.domain.smtp.to_recipients",
    "pretalx.mail.models.QueuedMail",
    "pretalx.mail.signals.queuedmail_post_send",
    "pretalx.mail.signals.queuedmail_pre_send",
    "pretalx.mail.signals.request_pre_send",
    "pretalx.mail.tasks.task_send_draft",
    "pretalx.mail.tasks.tasks",
)

def real_modules(step: int) -> tuple[str, ...]:
    """Modules installed as real after this zero-based step."""
    if step < 0 or step >= len(INSTALL_ORDER):
        raise ValueError(f"step must be in 0..{len(INSTALL_ORDER) - 1}")
    return INSTALL_ORDER[: step + 1]

def stubbed_modules(step: int) -> tuple[str, ...]:
    """C1 modules still stubbed after this zero-based step."""
    real = set(real_modules(step))
    return tuple(module for module in CLUSTER_MODULES if module not in real)
