#!/usr/bin/env python3
"""Deterministic seed script for System Testing (S3, plan v4).

Builds clean SQLite data under .wb_cache/system_data/db.sqlite3 and saves
the clean snapshot at .wb_cache/system_data/seed.sqlite3.
"""

from __future__ import annotations

import datetime as dt
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
TESTS_ROOT = ROOT / "kiemthu_tests"
DATA_DIR = ROOT / ".wb_cache" / "system_data"

DEFAULT_PASSWORD = "st-pretalx-pass-2026"


def _setup_django() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("PRETALX_DATA_DIR", str(DATA_DIR))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "System_v2.st_settings")
    if str(SRC) not in sys.path:
        sys.path.insert(0, str(SRC))
    if str(TESTS_ROOT) not in sys.path:
        sys.path.insert(0, str(TESTS_ROOT))

    import django

    django.setup()


def seed_all() -> None:
    from django.core.management import call_command
    from django.utils.timezone import now
    from django_scopes import scopes_disabled

    from pretalx.event.domain.event import initialise_event
    from pretalx.event.models import Event, Organiser, Team
    from pretalx.person.enums import EmailVerificationState
    from pretalx.person.models import SpeakerProfile, User
    from pretalx.schedule.models import Room
    from pretalx.submission.enums import (
        QuestionRequired,
        QuestionTarget,
        QuestionVariant,
        SubmissionStates,
    )
    from pretalx.submission.models import (
        AnswerOption,
        Question,
        ReviewScore,
        ReviewScoreCategory,
        SpeakerRole,
        Submission,
        SubmissionType,
        SubmitterAccessCode,
        Track,
    )

    db_file = DATA_DIR / "db.sqlite3"
    seed_file = DATA_DIR / "seed.sqlite3"
    legacy_clean = DATA_DIR / "db.clean.sqlite3"
    for p in (db_file, seed_file, legacy_clean):
        if p.exists():
            p.unlink()

    call_command("migrate", verbosity=0)
    call_command("createcachetable", verbosity=0)

    today = now().date()
    current_dt = now()

    def make_user(email: str, name: str, *, is_admin: bool = False) -> User:
        return User.objects.create_user(
            email=email,
            password=DEFAULT_PASSWORD,
            name=name,
            locale="en",
            timezone="UTC",
            is_administrator=is_admin,
            email_verification_state=EmailVerificationState.VERIFIED,
        )

    with scopes_disabled():
        admin = make_user("admin@st.test", "ST Admin", is_admin=True)
        orga_user = make_user("orga@st.test", "ST Organiser")
        reviewer_user = make_user("reviewer@st.test", "ST Reviewer")
        rev_speaker_user = make_user("reviewer.speaker@st.test", "ST Reviewer Speaker")
        rev_track_user = make_user("reviewer.track@st.test", "ST Track Reviewer")
        speaker_user = make_user("speaker@st.test", "ST Speaker")
        other_speaker_user = make_user("speaker.other@st.test", "ST Other Speaker")

        organiser = Organiser.objects.create(name="ST Organiser Group", slug="storg")

        # 1. Main event: stconf (CfP open +30d, event +60d, never released)
        stconf = Event.objects.create(
            organiser=organiser,
            name="ST Conference",
            slug="stconf",
            email="orga@st.test",
            date_from=today + dt.timedelta(days=60),
            date_to=today + dt.timedelta(days=62),
            is_public=True,
            locale="en",
            locales=["en"],
        )
        initialise_event(stconf)
        stconf.feature_flags = {**stconf.feature_flags, "show_schedule": True}
        stconf.save(update_fields=["feature_flags"])
        stconf.cfp.deadline = current_dt + dt.timedelta(days=30)
        stconf.cfp.save()

        # 2. Closed CfP event: stclosed (access code STACCESS for US-01 S5)
        stclosed = Event.objects.create(
            organiser=organiser,
            name="ST Closed Conference",
            slug="stclosed",
            email="orga@st.test",
            date_from=today + dt.timedelta(days=45),
            date_to=today + dt.timedelta(days=46),
            is_public=True,
            locale="en",
            locales=["en"],
        )
        initialise_event(stclosed)
        stclosed.cfp.deadline = current_dt - dt.timedelta(days=5)
        stclosed.cfp.save()

        # Tracks & rooms on stconf (v4: Web, Security; Hall A, Hall B)
        track_web = Track.objects.create(event=stconf, name="Web", color="#2563eb")
        track_security = Track.objects.create(event=stconf, name="Security", color="#dc2626")

        Room.objects.create(event=stconf, name="Hall A", capacity=120)
        Room.objects.create(event=stconf, name="Hall B", capacity=60)

        # Required custom choice question: "Experience level" (Beginner / Intermediate / Advanced)
        q_exp = Question.objects.create(
            event=stconf,
            question="Experience level",
            variant=QuestionVariant.CHOICES,
            target=QuestionTarget.SUBMISSION,
            question_required=QuestionRequired.REQUIRED,
        )
        for pos, opt_text in enumerate(["Beginner", "Intermediate", "Advanced"], start=1):
            AnswerOption.objects.create(question=q_exp, answer=opt_text, position=pos)

        # Teams
        orga_team = Team.objects.create(
            organiser=organiser,
            name="ST Organisers",
            all_events=True,
            can_create_events=True,
            can_change_teams=True,
            can_change_organiser_settings=True,
            can_change_event_settings=True,
            can_change_submissions=True,
            is_reviewer=False,
        )
        orga_team.members.add(orga_user, admin)

        review_team = Team.objects.create(
            organiser=organiser,
            name="ST Reviewers",
            all_events=False,
            is_reviewer=True,
            can_change_event_settings=False,
            can_change_submissions=False,
        )
        review_team.limit_events.add(stconf)
        review_team.members.add(reviewer_user, rev_speaker_user)

        track_review_team = Team.objects.create(
            organiser=organiser,
            name="ST Track Reviewers",
            all_events=False,
            is_reviewer=True,
            can_change_event_settings=False,
            can_change_submissions=False,
        )
        track_review_team.limit_events.add(stconf)
        track_review_team.limit_tracks.add(track_security)
        track_review_team.members.add(rev_track_user)

        # Score category: "Content", values 0..3, required
        stconf.score_categories.all().delete()
        cat = ReviewScoreCategory.objects.create(
            event=stconf,
            name="Content",
            required=True,
            weight=1,
            active=True,
        )
        for val, label in [
            (0, "0 - Poor"),
            (1, "1 - Fair"),
            (2, "2 - Good"),
            (3, "3 - Excellent"),
        ]:
            ReviewScore.objects.create(category=cat, value=val, label=label)

        # Review phases on stconf per v4 table
        rev_phase = stconf.review_phases.filter(can_review=True).first()
        sel_phase = stconf.review_phases.filter(can_review=False).first()
        if rev_phase:
            rev_phase.name = "Review"
            rev_phase.is_active = True
            rev_phase.can_review = True
            rev_phase.proposal_visibility = "all"
            rev_phase.can_change_submissions = False
            rev_phase.can_see_speaker_names = True
            rev_phase.can_see_other_reviews = "after_review"
            rev_phase.save()
        if sel_phase:
            sel_phase.name = "Selection"
            sel_phase.is_active = False
            sel_phase.can_review = False
            sel_phase.can_change_submissions = True
            sel_phase.save()

        SubmitterAccessCode.objects.create(
            event=stclosed,
            code="STACCESS",
            valid_until=current_dt + dt.timedelta(days=10),
            maximum_uses=10,
        )

        stconf_type = stconf.cfp.default_type

        def add_submission(
            event: Event,
            code: str,
            title: str,
            author: User,
            state: str,
            sub_type: SubmissionType,
            track: Track | None = None,
        ) -> Submission:
            profile, _ = SpeakerProfile.objects.get_or_create(event=event, user=author)
            sub = Submission.objects.create(
                event=event,
                code=code,
                title=title,
                submission_type=sub_type,
                track=track,
                state=state,
                abstract=f"Abstract for {title}",
                description=f"Detailed description for {title}",
                content_locale="en",
            )
            SpeakerRole.objects.create(submission=sub, speaker=profile)
            return sub

        # P1..P8 in stconf matching plan v4
        add_submission(
            stconf, "P1", "P1 Web Architecture Overview", speaker_user,
            SubmissionStates.SUBMITTED, stconf_type, track_web,
        )
        p2 = add_submission(
            stconf, "P2", "P2 Assigned Web Patterns", other_speaker_user,
            SubmissionStates.SUBMITTED, stconf_type, track_web,
        )
        p3 = add_submission(
            stconf, "P3", "P3 Assigned Web Next Target", other_speaker_user,
            SubmissionStates.SUBMITTED, stconf_type, track_web,
        )
        p2.assigned_reviewers.add(reviewer_user)
        p3.assigned_reviewers.add(reviewer_user)

        add_submission(
            stconf, "P4", "P4 Security Hardening Guide", other_speaker_user,
            SubmissionStates.SUBMITTED, stconf_type, track_security,
        )
        add_submission(
            stconf, "P5", "P5 Reviewer Own Proposal", rev_speaker_user,
            SubmissionStates.SUBMITTED, stconf_type, track_web,
        )
        add_submission(
            stconf, "P6", "P6 Accepted Proposal", speaker_user,
            SubmissionStates.ACCEPTED, stconf_type, track_web,
        )
        add_submission(
            stconf, "P7", "P7 Confirmed Schedule Talk", other_speaker_user,
            SubmissionStates.CONFIRMED, stconf_type, track_web,
        )
        add_submission(
            stconf, "P8", "P8 Accepted Unconfirmed Talk", speaker_user,
            SubmissionStates.ACCEPTED, stconf_type, track_web,
        )

    shutil.copy2(db_file, seed_file)
    print(f"Seeded system test data -> {db_file}")
    print(f"Clean snapshot saved -> {seed_file}")


if __name__ == "__main__":
    _setup_django()
    seed_all()
