"""Generated cluster stub map for C2. Do not edit by hand.
Source: tools/integration_v2/build_cluster_dossiers.py + I1/I2 CSVs.
"""

CLUSTER_MODULES = (
    "cfp.views.auth",
    "common.views.redirect",
    "person.domain.user",
    "common.domain.queries.log",
    "common.exceptions",
    "common.views.helpers",
    "mail.domain.send",
    "person.signals",
)

INSTALL_ORDER = CLUSTER_MODULES

INTERFACE_STUBS = {
    0: {
        "pretalx.cfp.views.auth.build_login_redirect_url": "pretalx.common.views.redirect",
    },
    1: {
        "pretalx.cfp.views.auth.change_password_after_reset": "pretalx.person.domain.user",
    },
    2: {
        "pretalx.person.domain.user.actions_by": "pretalx.common.domain.queries.log",
    },
    3: {
        "pretalx.person.domain.user.UserDeletionError": "pretalx.common.exceptions",
    },
    4: {
        "pretalx.common.views.redirect.get_htmx_current_url": "pretalx.common.views.helpers",
        "pretalx.common.views.redirect.htmx_redirect": "pretalx.common.views.helpers",
        "pretalx.common.views.redirect.is_htmx": "pretalx.common.views.helpers",
    },
    5: {
        "pretalx.person.domain.user.send_system_mail": "pretalx.mail.domain.send",
    },
    6: {
        "pretalx.person.domain.user.delete_user_signal": "pretalx.person.signals",
    },
}

BACK_EDGE_STUBS = {
    3: {
        "pretalx.common.domain.queries.log.ActivityLog": "pretalx.common.models",
    },
    6: {
        "pretalx.mail.domain.send.assert_rendered": "pretalx.mail.domain.render",
        "pretalx.mail.domain.send.delivery_html": "pretalx.mail.domain.render",
        "pretalx.mail.domain.send.delivery_text": "pretalx.mail.domain.render",
        "pretalx.mail.domain.send.mail_tasks": "pretalx.mail.tasks",
        "pretalx.mail.domain.send.queuedmail_post_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.queuedmail_pre_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.render_to_mail": "pretalx.mail.domain.render",
        "pretalx.mail.domain.send.request_pre_send": "pretalx.mail.signals",
        "pretalx.mail.domain.send.task_send_draft": "pretalx.mail.tasks",
        "pretalx.mail.domain.send.to_recipients": "pretalx.mail.domain.smtp",
    },
}

EXTERNAL_STUBS = (
    "pretalx.common.models.ActivityLog",
    "pretalx.mail.domain.render.assert_rendered",
    "pretalx.mail.domain.render.delivery_html",
    "pretalx.mail.domain.render.delivery_text",
    "pretalx.mail.domain.render.render_to_mail",
    "pretalx.mail.domain.smtp.to_recipients",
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
    """C2 modules still stubbed after this zero-based step."""
    real = set(real_modules(step))
    return tuple(module for module in CLUSTER_MODULES if module not in real)
