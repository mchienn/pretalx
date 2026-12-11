"""Pytest + Playwright configuration for standalone System Testing v2 (plan v4)."""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools" / "system_v2"
DATA_DIR = ROOT / ".wb_cache" / "system_data"
CHROME_PATH = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

for _p in (str(ROOT / "src"), str(ROOT / "kiemthu_tests"), str(TOOLS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import khoi_phuc  # noqa: E402
from System_v2.st_helpers import (  # noqa: E402
    CURRENT_TEST,
    apply_precondition,
    buoc,
    extract_tc_id,
    login_orga,
    set_current_test,
)

__all__ = ["buoc", "apply_precondition", "login_orga"]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(url: str, proc: subprocess.Popen[str], timeout: float = 40.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"runserver exited early with code {proc.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                if resp.status < 500:
                    return
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(0.25)
    raise TimeoutError(f"Pretalx test server did not become ready at {url} within {timeout}s")


@pytest.fixture(scope="session")
def live_server_url() -> str:
    """Start `src/manage.py runserver --noreload` against the seeded SQLite DB."""
    khoi_phuc.restore()
    port = _free_port()
    base = f"http://127.0.0.1:{port}"

    env = os.environ.copy()
    env["PRETALX_DATA_DIR"] = str(DATA_DIR)
    env["DJANGO_SETTINGS_MODULE"] = "System_v2.st_settings"
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), str(ROOT / "kiemthu_tests")])

    log_dir = DATA_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = (log_dir / "st_server.log").open("w", encoding="utf-8")

    proc = subprocess.Popen(
        [
            sys.executable,
            str(ROOT / "src" / "manage.py"),
            "runserver",
            f"127.0.0.1:{port}",
            "--noreload",
        ],
        cwd=str(ROOT),
        env=env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        _wait_for_server(f"{base}/orga/login/", proc)
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        log_file.close()


@pytest.fixture(scope="session")
def base_url(live_server_url: str) -> str:
    """Provide `base_url` expected by pytest-playwright."""
    return live_server_url


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, playwright) -> dict:
    """Use Playwright Chromium if installed, otherwise fall back to local Chrome/Edge."""
    args = dict(browser_type_launch_args)
    exec_path = Path(playwright.chromium.executable_path)
    if not exec_path.exists() and "channel" not in args and "executable_path" not in args:
        if CHROME_PATH.exists():
            args["channel"] = "chrome"
        elif shutil.which("msedge"):
            args["channel"] = "msedge"
    return args


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    """Fix viewport and locale for deterministic English screenshots."""
    args = dict(browser_context_args)
    args["viewport"] = {"width": 1280, "height": 900}
    args["locale"] = "en-US"
    return args


@pytest.fixture(autouse=True)
def _reset_system_test(request: pytest.FixtureRequest) -> None:
    """Restore clean SQLite snapshot and reset evidence directory before each test case."""
    tc_id = extract_tc_id(request.node.name)
    set_current_test(tc_id)
    khoi_phuc.restore()
    yield
    CURRENT_TEST["tc_id"] = None
    CURRENT_TEST["dir"] = None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture fallback `zz_loi.png` only when a test fails outside a `buoc()` block."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when != "call" or not rep.failed:
        return
    if CURRENT_TEST.get("step_failed"):
        return
    tc_dir = CURRENT_TEST.get("dir")
    page = item.funcargs.get("page")
    if page is None or tc_dir is None:
        return
    try:
        page.screenshot(path=str(tc_dir / "zz_loi.png"), full_page=True)
    except Exception:
        pass
