"""C4 top-down integration drivers for submission question queries."""

import importlib.util
from pathlib import Path

import pytest
from django_scopes import scopes_disabled

from pretalx.event.domain.queries import team as team_queries
from pretalx.person.domain.queries import profile as profile_queries
from pretalx.person.enums import SpeakerProfileOrigin
from pretalx.submission.domain.queries import question as question_queries
from pretalx.submission.enums import QuestionTarget, SubmissionStates
from pretalx.submission.models import Submission
from tests.factories import (
    EventFactory,
    QuestionFactory,
    ReviewPhaseFactory,
    SpeakerFactory,
    SubmissionFactory,
    TeamFactory,
    UserFactory,
)

pytestmark = pytest.mark.integration
_STUBS_PATH = (
    Path(__file__).resolve().parents[2]
    / "integration_v2"
    / "C4_submission.domain.queries.question"
    / "stubs_C4.py"
)
_STUBS_SPEC = importlib.util.spec_from_file_location("c4_stubs_for_tests", _STUBS_PATH)
assert _STUBS_SPEC
assert _STUBS_SPEC.loader
STUB_CONFIG = importlib.util.module_from_spec(_STUBS_SPEC)
_STUBS_SPEC.loader.exec_module(STUB_CONFIG)


def _target_is_stubbed(alias, step):
    for mapping in STUB_CONFIG.INTERFACE_STUBS.values():
        for patch_target, target_module in mapping.items():
            if patch_target.endswith(f".{alias}"):
                return target_module.removeprefix("pretalx.") in (
                    STUB_CONFIG.stubbed_modules(step)
                )
    raise KeyError(f"No interface stub config for alias: {alias}")


def _install_rule_stubs(monkeypatch, step, reviewer_teams, *, can_see_names=True):
    if _target_is_stubbed("is_reviewer", step):
        monkeypatch.setattr(
            question_queries, "is_reviewer", lambda user, obj: bool(reviewer_teams)
        )
    if _target_is_stubbed("can_view_speaker_names", step):
        monkeypatch.setattr(
            question_queries, "can_view_speaker_names", lambda user, obj: can_see_names
        )
    if "event.domain.queries.team" in STUB_CONFIG.stubbed_modules(step):
        monkeypatch.setattr(
            team_queries,
            "user_reviewer_teams_in_event",
            lambda user, event: list(reviewer_teams),
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("step", "force_hide"),
    [
        pytest.param(step, False, id=f"C4-B{step}-L-G-TS-01")
        for step in range(len(STUB_CONFIG.INSTALL_ORDER))
    ]
    + [
        pytest.param(step, True, id=f"C4-B{step}-G-KQ-01")
        for step in range(len(STUB_CONFIG.INSTALL_ORDER))
    ],
)
def test_C4_reviewer_questions_follow_real_rules_regression(
    step, force_hide, monkeypatch
):
    event = EventFactory()
    user = UserFactory()
    with scopes_disabled():
        event.review_phases.all().delete()
        ReviewPhaseFactory(event=event, is_active=True, can_see_speaker_names=True)
        team = TeamFactory(
            organiser=event.organiser,
            all_events=True,
            is_reviewer=True,
            can_change_submissions=False,
            force_hide_speaker_names=force_hide,
        )
        team.members.add(user)
        reviewer_visible = QuestionFactory(event=event, is_visible_to_reviewers=True)
        reviewer_question = QuestionFactory(event=event, target=QuestionTarget.REVIEWER)
        public_question = QuestionFactory(event=event, is_public=True)
        QuestionFactory(event=event, is_visible_to_reviewers=False)

    _install_rule_stubs(monkeypatch, step, [team], can_see_names=not force_hide)
    with scopes_disabled():
        result = set(question_queries.questions_for_user(event, user))

    expected = (
        {public_question}
        if force_hide
        else {reviewer_visible, reviewer_question, public_question}
    )
    assert result == expected


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step",
    [
        pytest.param(step, id=f"C4-B{step}-L-G-KQ-02")
        for step in range(len(STUB_CONFIG.INSTALL_ORDER))
    ],
)
def test_C4_nonreviewer_questions_remain_hidden_regression(step, monkeypatch):
    event = EventFactory()
    user = UserFactory()
    public_question = QuestionFactory(event=event, is_public=True)
    _install_rule_stubs(monkeypatch, step, [])

    with scopes_disabled():
        assert set(question_queries.questions_for_user(event, user)) == {
            public_question
        }


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", [pytest.param(step, id=f"C4-B{step}-L-G-TS-02") for step in range(2, 6)]
)
def test_C4_scope_without_submissions_includes_eligible_bare_speakers_regression(step):
    event = EventFactory()
    bare_speaker = SpeakerFactory(
        event=event,
        user=None,
        email="bare@example.org",
        origin=SpeakerProfileOrigin.ORGA,
    )
    SpeakerFactory(
        event=event,
        user=None,
        email="draftless-cfp@example.org",
        origin=SpeakerProfileOrigin.CFP,
    )

    with scopes_disabled():
        result = set(question_queries.question_scope_speakers(event))

    assert result == {bare_speaker}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", [pytest.param(step, id=f"C4-B{step}-G-KQ-03") for step in range(2, 6)]
)
def test_C4_scope_filters_submitters_to_selected_submissions_regression(step):
    event = EventFactory()
    selected_speaker = SpeakerFactory(event=event)
    other_speaker = SpeakerFactory(event=event)
    selected_submission = SubmissionFactory(
        event=event, state=SubmissionStates.SUBMITTED
    )
    other_submission = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    selected_submission.speakers.add(selected_speaker)
    other_submission.speakers.add(other_speaker)
    selected_submissions = Submission.objects.filter(pk=selected_submission.pk)

    with scopes_disabled():
        result = set(
            question_queries.question_scope_speakers(event, selected_submissions)
        )

    assert result == {selected_speaker}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "step", [pytest.param(step, id=f"C4-B{step}-L-G-HU-01") for step in range(2, 6)]
)
def test_C4_missing_speaker_answers_use_integration_scope_regression(step):
    event = EventFactory()
    question = QuestionFactory(event=event, target=QuestionTarget.SPEAKER)
    SpeakerFactory(
        event=event,
        user=None,
        email="bare@example.org",
        origin=SpeakerProfileOrigin.ORGA,
    )

    with scopes_disabled():
        assert question_queries.count_missing_answers(question) == 1


@pytest.mark.django_db
@pytest.mark.parametrize("step", (pytest.param(5, id="C4-B5-L-G-TS-03"),))
def test_C4_speaker_email_query_prefers_profile_with_submission(step):
    event = EventFactory()
    email = "shared@example.org"
    bare_profile = SpeakerFactory(
        event=event, user=None, email=email, origin=SpeakerProfileOrigin.ORGA
    )
    submitted_profile = SpeakerFactory(
        event=event, user=None, email=email, origin=SpeakerProfileOrigin.ORGA
    )
    submission = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submission.speakers.add(submitted_profile)

    with scopes_disabled():
        result = profile_queries.speaker_by_email(event, email)

    assert result == submitted_profile
    assert result != bare_profile
