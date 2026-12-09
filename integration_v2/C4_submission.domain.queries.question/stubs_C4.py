"""Generated cluster stub map for C4. Do not edit by hand.
Source: tools/integration_v2/build_cluster_dossiers.py + I1/I2 CSVs.
"""

CLUSTER_MODULES = (
    "submission.domain.queries.question",
    "orga.rules",
    "person.domain.queries.profile",
    "person.rules",
    "event.domain.queries.team",
    "submission.models.submission",
)

INSTALL_ORDER = CLUSTER_MODULES

INTERFACE_STUBS = {
    0: {
        "pretalx.submission.domain.queries.question.can_view_speaker_names": "pretalx.orga.rules",
    },
    1: {
        "pretalx.submission.domain.queries.question.submitters_for_event": "pretalx.person.domain.queries.profile",
    },
    2: {
        "pretalx.submission.domain.queries.question.is_reviewer": "pretalx.person.rules",
    },
    3: {
        "pretalx.orga.rules.user_reviewer_teams_in_event": "pretalx.event.domain.queries.team",
        "pretalx.person.rules.user_reviewer_teams_in_event": "pretalx.event.domain.queries.team",
    },
    4: {
        "pretalx.person.domain.queries.profile.SpeakerRole": "pretalx.submission.models.submission",
    },
}

BACK_EDGE_STUBS = {
    5: {
        "pretalx.submission.models.submission.MarkdownField": "pretalx.common.models.fields",
        "pretalx.submission.models.submission.ScopedManager": "pretalx.common.models.managers",
        "pretalx.submission.models.submission.agenda_rules": "pretalx.agenda.rules",
        "pretalx.submission.models.submission.get_language_tag": "pretalx.common.language",
        "pretalx.submission.models.submission.hashed_path": "pretalx.common.text.path",
        "pretalx.submission.models.submission.humanize_duration": "pretalx.common.text.serialize",
        "pretalx.submission.models.submission.serialize_duration": "pretalx.common.text.serialize",
        "pretalx.submission.models.submission.set_submission_state": "pretalx.submission.domain.submission",
        "pretalx.submission.models.submission.validate_signup_required": "pretalx.submission.validators.submission",
    },
}

EXTERNAL_STUBS = (
    "pretalx.agenda.rules.rules",
    "pretalx.common.language.get_language_tag",
    "pretalx.common.models.fields.MarkdownField",
    "pretalx.common.models.managers.ScopedManager",
    "pretalx.common.text.path.hashed_path",
    "pretalx.common.text.serialize.humanize_duration",
    "pretalx.common.text.serialize.serialize_duration",
    "pretalx.submission.domain.submission.set_submission_state",
    "pretalx.submission.validators.submission.validate_signup_required",
)

def real_modules(step: int) -> tuple[str, ...]:
    """Modules installed as real after this zero-based step."""
    if step < 0 or step >= len(INSTALL_ORDER):
        raise ValueError(f"step must be in 0..{len(INSTALL_ORDER) - 1}")
    return INSTALL_ORDER[: step + 1]

def stubbed_modules(step: int) -> tuple[str, ...]:
    """C4 modules still stubbed after this zero-based step."""
    real = set(real_modules(step))
    return tuple(module for module in CLUSTER_MODULES if module not in real)
