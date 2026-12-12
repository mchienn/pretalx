#!/usr/bin/env python3
"""Named precondition helpers for independent System Testing cases (S3, plan v4)."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
TESTS_ROOT = ROOT / "kiemthu_tests"
DATA_DIR = ROOT / ".wb_cache" / "system_data"


def _setup_django() -> None:
    os.environ.setdefault("PRETALX_DATA_DIR", str(DATA_DIR))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "System_v2.st_settings")
    if str(SRC) not in sys.path:
        sys.path.insert(0, str(SRC))
    if str(TESTS_ROOT) not in sys.path:
        sys.path.insert(0, str(TESTS_ROOT))
    import django

    django.setup()


def p1_da_cham(reviewer_email: str = "reviewer@st.test", score: int = 2) -> None:
    """US-02 S3: Seed an existing review by reviewer on P1 with given score."""
    from django_scopes import scopes_disabled
    from pretalx.person.models import User
    from pretalx.submission.models import Review, ReviewScore, Submission

    with scopes_disabled():
        sub = Submission.objects.get(event__slug="stconf", code="P1")
        user = User.objects.get(email=reviewer_email)
        score_obj = ReviewScore.objects.get(category__event=sub.event, value=score)
        review, _ = Review.objects.update_or_create(
            submission=sub,
            user=user,
            defaults={"text": "Initial review for S3.", "score": score},
        )
        review.scores.set([score_obj])


def pha_selection_hoat_dong() -> None:
    """US-02 S6: Activate the Selection review phase (can_review=False) on stconf."""
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event

    with scopes_disabled():
        event = Event.objects.get(slug="stconf")
        event.review_phases.update(is_active=False)
        sel = event.review_phases.filter(can_review=False).first()
        assert sel is not None, "Selection phase not found on stconf"
        sel.is_active = True
        sel.save()


def pha_chi_phan_cong() -> None:
    """US-02 S9: Set active Review phase proposal_visibility = 'assigned' on stconf."""
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event

    with scopes_disabled():
        event = Event.objects.get(slug="stconf")
        phase = event.active_review_phase
        assert phase is not None, "No active review phase on stconf"
        phase.proposal_visibility = "assigned"
        phase.save()


def title_max_80() -> None:
    """US-01 S4: Configure an 80-character title limit on stconf."""
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event
    from pretalx.submission.models.cfp import default_fields

    with scopes_disabled():
        cfp = Event.objects.get(slug="stconf").cfp
        fields = dict(cfp.fields)
        fields["title"] = {
            **default_fields()["title"],
            **fields.get("title", {}),
            "max_length": 80,
        }
        cfp.fields = fields
        cfp.save(update_fields=["fields"])


def p7_da_xep_gio() -> None:
    """US-04 S2: Assign Hall A and time slot to confirmed submission P7 in WIP schedule."""
    from django.utils.timezone import make_aware
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event
    from pretalx.schedule.models import Room, TalkSlot
    from pretalx.submission.models import Submission

    with scopes_disabled():
        event = Event.objects.get(slug="stconf")
        sub = Submission.objects.get(event=event, code="P7")
        room = Room.objects.get(event=event, name="Hall A")
        start = make_aware(dt.datetime.combine(event.date_from, dt.time(10, 0)))
        end = start + dt.timedelta(minutes=sub.duration or 30)
        slot, _ = TalkSlot.objects.get_or_create(
            submission=sub, schedule=event.wip_schedule
        )
        slot.room = room
        slot.start = start
        slot.end = end
        slot.is_visible = True
        slot.save()


def p8_accepted_da_xep_gio() -> None:
    """US-04 S3: Assign Hall B and time slot to accepted (unconfirmed) P8 and release v1."""
    from django.utils.timezone import make_aware
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event
    from pretalx.schedule.models import Room, TalkSlot
    from pretalx.submission.models import Submission

    with scopes_disabled():
        event = Event.objects.get(slug="stconf")
        sub = Submission.objects.get(event=event, code="P8")
        room = Room.objects.get(event=event, name="Hall B")
        start = make_aware(dt.datetime.combine(event.date_from, dt.time(11, 0)))
        end = start + dt.timedelta(minutes=sub.duration or 30)
        slot, _ = TalkSlot.objects.get_or_create(
            submission=sub, schedule=event.wip_schedule
        )
        slot.room = room
        slot.start = start
        slot.end = end
        slot.is_visible = True
        slot.save()
        event.wip_schedule.freeze(name="v1")


def p1_da_chap_nhan_chua_gui_thu() -> None:
    """US-03 S4: Accept P1 via domain so a draft decision email sits unsent in Outbox."""
    from django_scopes import scope
    from pretalx.event.models import Event
    from pretalx.person.models import User
    from pretalx.submission.domain.submission import set_submission_state
    from pretalx.submission.enums import SubmissionStates
    from pretalx.submission.models import Submission

    event = Event.objects.get(slug="stconf")
    orga = User.objects.get(email="orga@st.test")
    with scope(event=event):
        sub = Submission.objects.get(code="P1")
        set_submission_state(sub, SubmissionStates.ACCEPTED, person=orga, orga=True)


def da_release_v1() -> None:
    """US-04 S4: Assign P7 in Hall A and release schedule version v1."""
    from django_scopes import scopes_disabled
    from pretalx.event.models import Event

    p7_da_xep_gio()
    with scopes_disabled():
        event = Event.objects.get(slug="stconf")
        event.wip_schedule.freeze(name="v1")


FUNCTIONS = {
    "p1_da_cham": p1_da_cham,
    "pha_selection_hoat_dong": pha_selection_hoat_dong,
    "pha_chi_phan_cong": pha_chi_phan_cong,
    "title_max_80": title_max_80,
    "p7_da_xep_gio": p7_da_xep_gio,
    "p8_accepted_da_xep_gio": p8_accepted_da_xep_gio,
    "p1_da_chap_nhan_chua_gui_thu": p1_da_chap_nhan_chua_gui_thu,
    "da_release_v1": da_release_v1,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", nargs="?", choices=sorted(FUNCTIONS))
    parser.add_argument("args", nargs="*")
    parser.add_argument("--list", action="store_true")
    ns = parser.parse_args()
    if ns.list or not ns.name:
        for fn in sorted(FUNCTIONS):
            print(f"{fn}: {FUNCTIONS[fn].__doc__}")
        return
    _setup_django()
    parsed = [int(a) if a.isdigit() else a for a in ns.args]
    FUNCTIONS[ns.name](*parsed)
    print(f"Applied precondition: {ns.name}({', '.join(ns.args)})")


if __name__ == "__main__":
    main()
