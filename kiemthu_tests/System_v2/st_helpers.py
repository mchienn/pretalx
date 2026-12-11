"""Shared helpers and evidence recorder for System Testing v2 (plan v4)."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, expect

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_V2_DIR = ROOT / "system_v2"
MINH_CHUNG_DIR = SYSTEM_V2_DIR / "minh_chung"
TOOLS_DIR = ROOT / "tools" / "system_v2"
DATA_DIR = ROOT / ".wb_cache" / "system_data"
DEFAULT_PASSWORD = "st-pretalx-pass-2026"

TC_NAME_RE = re.compile(r"^test_(US\d+)_(TC\d+)_")

CURRENT_TEST: dict[str, Any] = {
    "tc_id": None,
    "dir": None,
    "step_failed": False,
}


def extract_tc_id(node_name: str) -> str:
    """Map pytest node name `test_US02_TC01_...` to `US02-TC01`."""
    match = TC_NAME_RE.match(node_name)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    return node_name


def set_current_test(tc_id: str) -> Path:
    """Initialize evidence folder for the active test case."""
    tc_dir = MINH_CHUNG_DIR / tc_id
    tc_dir.mkdir(parents=True, exist_ok=True)
    for old_file in tc_dir.iterdir():
        if old_file.is_file() and (
            old_file.suffix.lower() == ".png" or old_file.name == "buoc.jsonl"
        ):
            old_file.unlink()
    CURRENT_TEST["tc_id"] = tc_id
    CURRENT_TEST["dir"] = tc_dir
    CURRENT_TEST["step_failed"] = False
    return tc_dir


@contextmanager
def buoc(page: Page, ma_buoc: str, mo_ta: str):
    """Wrap one test step, always saving a full-page screenshot and buoc.jsonl entry."""
    tc_id = CURRENT_TEST["tc_id"] or "UNKNOWN"
    tc_dir = CURRENT_TEST["dir"]
    if tc_dir is None:
        tc_dir = MINH_CHUNG_DIR / tc_id
        tc_dir.mkdir(parents=True, exist_ok=True)

    status = "PASS"
    error_msg: str | None = None
    try:
        yield
    except BaseException as exc:
        status = "FAIL"
        error_msg = f"{type(exc).__name__}: {exc}"
        CURRENT_TEST["step_failed"] = True
        raise
    finally:
        suffix = "_FAIL" if status == "FAIL" else ""
        png_name = f"{ma_buoc}_{mo_ta}{suffix}.png"
        png_path = tc_dir / png_name
        try:
            page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass
        try:
            page.screenshot(path=str(png_path), full_page=True)
        except Exception as screenshot_exc:
            if error_msg is None:
                error_msg = f"Screenshot error: {screenshot_exc}"
        record = {
            "tc_id": tc_id,
            "ma_buoc": ma_buoc,
            "mo_ta": mo_ta,
            "status": status,
            "screenshot": f"minh_chung/{tc_id}/{png_name}",
            "error": error_msg,
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
        with (tc_dir / "buoc.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def apply_precondition(name: str, *args: object) -> None:
    """Apply a named precondition from `tools/system_v2/tien_dieu_kien.py`."""
    script = TOOLS_DIR / "tien_dieu_kien.py"
    cmd = [sys.executable, str(script), name, *[str(a) for a in args]]
    env = os.environ.copy()
    env["PRETALX_DATA_DIR"] = str(DATA_DIR)
    env["DJANGO_SETTINGS_MODULE"] = "System_v2.st_settings"
    subprocess.run(cmd, cwd=str(ROOT), env=env, check=True)


def login_orga(
    page: Page,
    base_url: str,
    email: str,
    password: str = DEFAULT_PASSWORD,
    event_slug: str = "stconf",
) -> None:
    """Log into the organizer backend for the target event using accessible locators."""
    page.goto(f"{base_url}/orga/event/{event_slug}/login/", wait_until="domcontentloaded")
    page.get_by_label(re.compile(r"^Email address\b")).fill(email)
    page.get_by_label(re.compile(r"^Password\b")).fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url(re.compile(rf"/orga/event/{re.escape(event_slug)}/?$"))


def login_speaker(
    page: Page,
    base_url: str,
    email: str,
    password: str = DEFAULT_PASSWORD,
    event_slug: str = "stconf",
) -> None:
    """Log into the speaker area for the target event using accessible locators."""
    page.goto(f"{base_url}/{event_slug}/login/", wait_until="domcontentloaded")
    form = page.locator("form").filter(has=page.get_by_role("button", name="Log in")).first
    form.get_by_role("textbox", name="Email").first.fill(email)
    form.get_by_role("textbox", name="Password").first.fill(password)
    with page.expect_navigation():
        form.get_by_role("button", name="Log in").click()
    page.wait_for_load_state("domcontentloaded")
