"""Print the stable URLs and state needed by US-04 browser checks."""

import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "kiemthu_tests")]
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "System_v2.st_settings")
os.environ.setdefault("PRETALX_DATA_DIR", str(ROOT / ".wb_cache" / "system_data"))

import django

django.setup()

from django_scopes import scopes_disabled
from pretalx.event.models import Event
from pretalx.submission.models import Submission

with scopes_disabled():
    event = Event.objects.get(slug="stconf")
    p7 = Submission.objects.get(event=event, title__startswith="P7")
    p8 = Submission.objects.get(event=event, title__startswith="P8")
    p7_wip = event.wip_schedule.talks.filter(submission=p7).first()
    p8_current = (
        event.current_schedule.talks.filter(submission=p8).first()
        if event.current_schedule else None
    )
    print(json.dumps({
        "date_from": event.date_from.isoformat(),
        "has_current_schedule": event.current_schedule is not None,
        "p7_wip_room": str(p7_wip.room.name) if p7_wip and p7_wip.room else None,
        "p7_wip_start": p7_wip.start.isoformat() if p7_wip and p7_wip.start else None,
        "p7_state": p7.state,
        "p7_edit_url": p7.orga_urls.edit,
        "p7_public_url": p7.urls.public,
        "p8_state": p8.state,
        "p8_current_room": str(p8_current.room.name) if p8_current and p8_current.room else None,
        "p8_current_start": p8_current.start.isoformat() if p8_current and p8_current.start else None,
    }))
