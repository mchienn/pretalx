"""US-04-only browser helpers, layered on the shared system-test harness."""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from System_v2.st_helpers import apply_precondition as _apply_precondition
from System_v2.st_helpers import login_orga as _login_orga
from System_v2.st_helpers import set_current_test

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "system_v2" / "minh_chung"
sys.path.insert(0, str(ROOT / "tools" / "system_v2"))
import khoi_phuc  # noqa: E402


@pytest.fixture
def prepare_case():
    def prepare(case_id, precondition=None):
        khoi_phuc.restore()
        if precondition:
            _apply_precondition(precondition)
        case_dir = set_current_test(case_id)
        return case_dir

    return prepare


@pytest.fixture
def login_orga_us04(page, base_url):
    def login():
        _login_orga(page, base_url, "orga@st.test")

    return login


@contextmanager
def buoc_us04(page, case_id, step_id, description, case_dir):
    status, error = "Pass", ""
    try:
        yield
    except Exception as exc:
        status, error = "Fail", f"{type(exc).__name__}: {exc}"
        raise
    finally:
        image = case_dir / f"{int(step_id):02d}_{description.lower().replace(' ', '_')}.png"
        page.screenshot(path=str(image), full_page=True)
        record = {
            "case_id": case_id,
            "step_id": f"{int(step_id):02d}",
            "description": description,
            "result": status,
            "error": error,
            "image": str(image.relative_to(ROOT)).replace("\\", "/"),
            "captured_at": datetime.now(timezone.utc).isoformat(),
        }
        with (case_dir / "buoc.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def get_case_data():
    env = os.environ.copy()
    env["DJANGO_SETTINGS_MODULE"] = "System_v2.st_settings"
    env["PRETALX_DATA_DIR"] = str(ROOT / ".wb_cache" / "system_data")
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), str(ROOT / "kiemthu_tests")])
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "system_v2" / "case_info.py")],
        cwd=ROOT, env=env, text=True, capture_output=True, check=True,
    )
    data = json.loads(result.stdout)
    from types import SimpleNamespace

    event = SimpleNamespace(
        date_from=data["date_from"],
        current_schedule=object() if data["has_current_schedule"] else None,
    )
    p7 = SimpleNamespace(
        state=data["p7_state"],
        orga_urls=SimpleNamespace(edit=data["p7_edit_url"]),
        urls=SimpleNamespace(public=data["p7_public_url"]),
        wip_room=data["p7_wip_room"],
        wip_start=data["p7_wip_start"],
    )
    p8 = SimpleNamespace(
        state=data["p8_state"],
        current_room=data["p8_current_room"],
        current_start=data["p8_current_start"],
    )
    return event, p7, p8


def schedule_text(page, base_url):
    page.goto(f"{base_url}/stconf/schedule/nojs")
    page.wait_for_load_state("domcontentloaded")
    return page.locator("body").inner_text()
