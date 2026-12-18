"""C4 bottom-up integration tests using real production modules and Django DB."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django_scopes import scope

from pretalx.event.domain.queries.team import user_reviewer_teams_in_event
from pretalx.orga.rules import can_view_speaker_names
from pretalx.person.domain.queries.profile import speaker_by_email, submitters_for_event
from pretalx.person.enums import SpeakerProfileOrigin
from pretalx.person.rules import is_reviewer
from pretalx.submission.domain.queries.question import (
    count_missing_answers,
    question_scope_speakers,
    questions_for_user,
)
from pretalx.submission.enums import QuestionTarget, SubmissionStates
from pretalx.submission.models import SpeakerRole
from tests.factories import (
    AnswerFactory,
    EventFactory,
    QuestionFactory,
    SpeakerFactory,
    SubmissionFactory,
    TeamFactory,
    UserFactory,
)

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def _reviewer(event, *, force_hide_speaker_names=False):
    user = UserFactory()
    team = TeamFactory(
        organiser=event.organiser,
        all_events=True,
        can_change_submissions=False,
        is_reviewer=True,
        force_hide_speaker_names=force_hide_speaker_names,
    )
    team.members.add(user)
    return user, team


def test_C4_B1_reviewer_team_query_returns_only_teams_for_event():
    event = EventFactory()
    other_event = EventFactory(organiser=event.organiser)
    user = UserFactory()
    all_events_team = TeamFactory(
        organiser=event.organiser,
        all_events=True,
        can_change_submissions=False,
        is_reviewer=True,
    )
    event_limited_team = TeamFactory(
        organiser=event.organiser,
        all_events=False,
        can_change_submissions=False,
        is_reviewer=True,
    )
    non_reviewer_team = TeamFactory(
        organiser=event.organiser, all_events=True, is_reviewer=False
    )
    other_event_team = TeamFactory(
        organiser=event.organiser,
        all_events=False,
        can_change_submissions=False,
        is_reviewer=True,
    )
    event_limited_team.limit_events.add(event)
    other_event_team.limit_events.add(other_event)
    all_events_team.members.add(user)
    event_limited_team.members.add(user)
    non_reviewer_team.members.add(user)
    other_event_team.members.add(user)

    assert set(user_reviewer_teams_in_event(user, event)) == {
        all_events_team,
        event_limited_team,
    }


def test_C4_B1_speaker_role_query_finds_real_submission_relationship():
    event = EventFactory()
    speaker = SpeakerFactory(event=event)
    submission = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submission.speakers.add(speaker)

    with scope(event=event):
        role = SpeakerRole.objects.get(speaker=speaker, submission=submission)

    assert role.speaker_id == speaker.pk
    assert role.submission_id == submission.pk


def test_C4_B2_can_view_speaker_names_obeys_active_phase():
    event = EventFactory()
    user, _ = _reviewer(event)
    with scope(event=event):
        event.review_phases.filter(is_active=True).update(can_see_speaker_names=True)

        assert can_view_speaker_names(user, event) is True


def test_C4_B2_reviewer_team_can_force_anonymised_names():
    event = EventFactory()
    user, _ = _reviewer(event, force_hide_speaker_names=True)
    with scope(event=event):
        event.review_phases.filter(is_active=True).update(can_see_speaker_names=True)

        assert can_view_speaker_names(user, event) is False


def test_C4_B3_is_reviewer_uses_real_event_team_membership():
    event = EventFactory()
    reviewer, _ = _reviewer(event)
    non_reviewer = UserFactory()

    assert is_reviewer(reviewer, event) is True
    assert is_reviewer(non_reviewer, event) is False
    assert is_reviewer(AnonymousUser(), event) is False


def test_C4_B4_submitters_query_includes_only_eligible_profiles():
    event = EventFactory()
    submitted_speaker = SpeakerFactory(event=event)
    submitted = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submitted.speakers.add(submitted_speaker)

    draft_only_speaker = SpeakerFactory(event=event)
    draft = SubmissionFactory(event=event, state=SubmissionStates.DRAFT)
    draft.speakers.add(draft_only_speaker)

    bare_orga = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.ORGA)
    bare_import = SpeakerFactory(
        event=event, user=None, origin=SpeakerProfileOrigin.IMPORT
    )
    bare_cfp = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.CFP)

    with scope(event=event):
        actual = set(submitters_for_event(event, include_bare=True))

    assert actual == {submitted_speaker, bare_orga, bare_import}
    assert draft_only_speaker not in actual
    assert bare_cfp not in actual


def test_C4_B4_speaker_by_email_prefers_profile_with_real_speaker_role():
    event = EventFactory()
    email = "shared-c4@example.net"
    bare_profile = SpeakerFactory(
        event=event, user=None, email=email, origin=SpeakerProfileOrigin.ORGA
    )
    submitted_profile = SpeakerFactory(
        event=event, user=None, email=email, origin=SpeakerProfileOrigin.ORGA
    )
    submission = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submission.speakers.add(submitted_profile)

    with scope(event=event):
        result = speaker_by_email(event, email)
        role_exists = SpeakerRole.objects.filter(
            speaker=submitted_profile, submission=submission
        ).exists()

    assert role_exists
    assert result == submitted_profile
    assert result != bare_profile


def test_C4_B4_speaker_by_email_returns_none_when_no_submitter_matches():
    event = EventFactory()
    SpeakerFactory(
        event=event,
        user=None,
        email="draft-only-c4@example.net",
        origin=SpeakerProfileOrigin.CFP,
    )

    with scope(event=event):
        result = speaker_by_email(event, "draft-only-c4@example.net")

    assert result is None


def test_C4_B5_reviewer_questions_follow_real_visibility_rules():
    event = EventFactory()
    reviewer, _ = _reviewer(event)
    with scope(event=event):
        event.review_phases.filter(is_active=True).update(can_see_speaker_names=True)
        reviewer_visible = QuestionFactory(event=event, is_visible_to_reviewers=True)
        reviewer_target = QuestionFactory(event=event, target=QuestionTarget.REVIEWER)
        public = QuestionFactory(event=event, is_public=True)
        hidden = QuestionFactory(
            event=event, is_visible_to_reviewers=False, is_public=False
        )

        actual = set(questions_for_user(event, reviewer))

    assert actual == {reviewer_visible, reviewer_target, public}
    assert hidden not in actual


def test_C4_B5_anonymised_reviewer_sees_only_public_questions():
    event = EventFactory()
    reviewer, _ = _reviewer(event, force_hide_speaker_names=True)
    with scope(event=event):
        event.review_phases.filter(is_active=True).update(can_see_speaker_names=True)
        public = QuestionFactory(event=event, is_public=True)
        private_reviewer_visible = QuestionFactory(
            event=event, is_visible_to_reviewers=True
        )
        reviewer_target = QuestionFactory(event=event, target=QuestionTarget.REVIEWER)

        actual = set(questions_for_user(event, reviewer))

    assert actual == {public}
    assert private_reviewer_visible not in actual
    assert reviewer_target not in actual


def test_C4_B5_non_reviewer_question_list_is_limited_to_public_questions():
    event = EventFactory()
    user = UserFactory()
    public = QuestionFactory(event=event, is_public=True)
    QuestionFactory(event=event, is_public=False)

    with scope(event=event):
        actual = set(questions_for_user(event, user))

    assert actual == {public}


def test_C4_B5_question_scope_without_submission_filter_includes_eligible_bare():
    event = EventFactory()
    linked_speaker = SpeakerFactory(event=event)
    submission = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submission.speakers.add(linked_speaker)
    bare_orga = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.ORGA)
    bare_import = SpeakerFactory(
        event=event, user=None, origin=SpeakerProfileOrigin.IMPORT
    )
    bare_cfp = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.CFP)

    with scope(event=event):
        actual = set(question_scope_speakers(event))

    assert actual == {linked_speaker, bare_orga, bare_import}
    assert bare_cfp not in actual


def test_C4_B5_question_scope_filters_to_selected_submissions_and_is_distinct():
    event = EventFactory()
    selected_speaker = SpeakerFactory(event=event)
    other_speaker = SpeakerFactory(event=event)
    selected = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    other = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    selected.speakers.add(selected_speaker)
    other.speakers.add(other_speaker)
    selected_submissions = event.submissions.filter(pk=selected.pk)

    with scope(event=event):
        actual = list(question_scope_speakers(event, selected_submissions))

    assert actual == [selected_speaker]


def test_C4_B5_question_scope_with_empty_submission_queryset_is_empty():
    event = EventFactory()
    speaker = SpeakerFactory(event=event)
    SubmissionFactory(event=event).speakers.add(speaker)

    with scope(event=event):
        actual = list(question_scope_speakers(event, event.submissions.none()))

    assert actual == []


def test_C4_B5_missing_speaker_answers_use_real_submitter_scope():
    event = EventFactory()
    question = QuestionFactory(event=event, target=QuestionTarget.SPEAKER)
    answered_speaker = SpeakerFactory(event=event)
    submitted = SubmissionFactory(event=event, state=SubmissionStates.SUBMITTED)
    submitted.speakers.add(answered_speaker)
    bare_orga = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.ORGA)
    bare_import = SpeakerFactory(
        event=event, user=None, origin=SpeakerProfileOrigin.IMPORT
    )
    bare_cfp = SpeakerFactory(event=event, user=None, origin=SpeakerProfileOrigin.CFP)
    draft_only = SpeakerFactory(event=event)
    draft = SubmissionFactory(event=event, state=SubmissionStates.DRAFT)
    draft.speakers.add(draft_only)
    AnswerFactory(
        question=question,
        speaker=answered_speaker,
        submission=None,
        answer="Intermediate",
    )

    with scope(event=event):
        missing = count_missing_answers(question)
        scoped_speakers = set(question_scope_speakers(event))

    assert missing == 2
    assert bare_orga in scoped_speakers
    assert bare_import in scoped_speakers
    assert bare_cfp not in scoped_speakers
    assert draft_only not in scoped_speakers
