"""System tests for US-01: Speakers submit and manage proposals."""

# Preserve naming conventions used by the system-test tree and traceability matrix.
# ruff: noqa: INP001, N802, N999

from __future__ import annotations

import re
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Page, expect
from System_v2.conftest import apply_precondition, buoc
from System_v2.st_helpers import DEFAULT_PASSWORD

ROOT = Path(__file__).resolve().parents[2]
MAIL_LOG = ROOT / ".wb_cache" / "system_data" / "logs" / "st_server.log"


def _continue(page: Page) -> None:
    page.get_by_role("button", name=re.compile(r"^Continue")).click()


def _start_submission(
    page: Page, base_url: str, event_slug: str = "stconf", access_code: str | None = None
) -> None:
    url = f"{base_url}/{event_slug}/submit/"
    if access_code:
        url += f"?access_code={access_code}"
    page.goto(url, wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(rf"/{re.escape(event_slug)}/submit/.*/info/"))


def _fill_info(
    page: Page,
    title: str,
    abstract: str = "US-01 system test proposal abstract.",
    track: str = "Web",
) -> None:
    page.locator('input[name="title"]').fill(title)
    page.locator('textarea[name="abstract"]').fill(abstract)
    track_field = page.locator('select[name="track"]')
    if track_field.count():
        track_field.select_option(label=track)


def _answer_experience(page: Page, level: str = "Intermediate") -> None:
    page.get_by_label(level, exact=True).check()


def _login_speaker(page: Page, base_url: str, email: str = "speaker@st.test") -> None:
    page.goto(f"{base_url}/stconf/login/", wait_until="domcontentloaded")
    page.locator('input[name="login_email"]').fill(email)
    page.locator('input[name="login_password"]').fill(DEFAULT_PASSWORD)
    page.get_by_role("button", name="Log in", exact=True).click()
    expect(page).to_have_url(re.compile(r"/stconf/me/submissions/?$"))


def _register_speaker(
    page: Page, email: str = "speaker.new@st.test", name: str = "US01 New Speaker"
) -> None:
    page.locator('input[name="register_name"]').fill(name)
    page.locator('input[name="register_email"]').fill(email)
    page.locator('input[name="register_password"]').fill(DEFAULT_PASSWORD)
    page.locator('input[name="register_password_repeat"]').fill(DEFAULT_PASSWORD)
    _continue(page)


def _mail_log_offset() -> int:
    return MAIL_LOG.stat().st_size if MAIL_LOG.exists() else 0


def _verification_path(offset: int, event_slug: str = "stconf") -> str:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if MAIL_LOG.exists():
            with MAIL_LOG.open("r", encoding="utf-8", errors="replace") as log:
                log.seek(offset)
                new_output = log.read()
            new_output = re.sub(r"=\r?\n[ \t]*", "", new_output)
            urls = re.findall(r"https?://[^\s<>\"']+", new_output)
            for url in reversed(urls):
                path = urlsplit(url.rstrip(".,);")).path
                if path.startswith(f"/{event_slug}/verify/"):
                    return path
        time.sleep(0.1)
    raise AssertionError(
        f"No {event_slug} email-verification URL was written to {MAIL_LOG}"
    )


def _submit_profile(page: Page, name: str = "US01 New Speaker") -> None:
    page.locator('textarea[name="biography"]').fill(
        "Speaker biography for the US-01 system test."
    )
    page.locator('input[name="name"]').fill(name)
    page.get_by_role("button", name=re.compile(r"^Submit proposal")).click()


def _proposal_row(page: Page, title: str):
    return page.get_by_role("row").filter(has_text=title)


def test_US01_TC01_guest_register_verify_submit(page: Page, base_url: str) -> None:
    """[S1 / R1] A guest registers, verifies email, and submits a proposal."""
    verification_offset = _mail_log_offset()

    with buoc(page, "01", "open-cfp"):
        _start_submission(page, base_url)
        expect(page.get_by_role("heading", name=re.compile(r"Hey, nice to meet you"))).to_be_visible()

    with buoc(page, "02", "fill-proposal-info"):
        _fill_info(page, "US01 Guest Proposal", "A proposal submitted by a new speaker.")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/questions/"))

    with buoc(page, "03", "answer-required-question"):
        _answer_experience(page)
        _continue(page)
        expect(page).to_have_url(re.compile(r"/user/"))

    with buoc(page, "04", "register-account"):
        _register_speaker(page)
        expect(page).to_have_url(re.compile(r"/profile/"))

    with buoc(page, "05", "complete-profile-submit"):
        _submit_profile(page)

    with buoc(page, "06", "verify-email"):
        page.goto(
            f"{base_url}{_verification_path(verification_offset)}",
            wait_until="domcontentloaded",
        )
        page.get_by_role("button", name="Confirm email address").click()
        expect(page).to_have_url(re.compile(r"/stconf/me/submissions/?$"))

    with buoc(page, "07", "proposal-submitted"):
        expect(_proposal_row(page, "US01 Guest Proposal")).to_contain_text("submitted")


def test_US01_TC02_logged_in_submit(page: Page, base_url: str) -> None:
    """[S2 / R2] An authenticated speaker submits without an account step."""
    with buoc(page, "01", "login-speaker"):
        _login_speaker(page, base_url)

    with buoc(page, "02", "start-submission"):
        _start_submission(page, base_url)
        expect(page.get_by_role("heading", name=re.compile(r"Hey, nice to meet you"))).to_be_visible()

    with buoc(page, "03", "fill-proposal-info"):
        _fill_info(page, "US01 Existing Speaker Proposal", "Submitted by an existing account.")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/questions/"))

    with buoc(page, "04", "submit-proposal"):
        _answer_experience(page, "Advanced")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/profile/"))
        _submit_profile(page, "ST Speaker")

    with buoc(page, "05", "check-submission-and-mail"):
        expect(_proposal_row(page, "US01 Existing Speaker Proposal")).to_contain_text("submitted")
        page.goto(f"{base_url}/stconf/me/mails/", wait_until="domcontentloaded")
        page.get_by_role(
            "button",
            name=re.compile(r"Your proposal: US01 Existing Speaker Proposal"),
        ).click()
        expect(page.get_by_text("US01 Existing Speaker Proposal", exact=True)).to_be_visible()


def test_US01_TC03_save_draft_resume(page: Page, base_url: str) -> None:
    """[S3 / R3] Save a draft, reopen it, and submit it."""
    with buoc(page, "01", "start-submission"):
        _login_speaker(page, base_url)
        _start_submission(page, base_url)

    with buoc(page, "02", "save-draft"):
        _fill_info(page, "US01 Draft Proposal", "Draft to be completed later.")
        page.locator('button[name="action"][value="draft"]').click()
        expect(page).to_have_url(re.compile(r"/stconf/me/submissions/?$"))

    with buoc(page, "03", "draft-listed"):
        expect(page.get_by_role("heading", name="Your drafts")).to_be_visible()
        expect(page.get_by_role("link", name="US01 Draft Proposal")).to_be_visible()

    with buoc(page, "04", "submit-draft"):
        page.get_by_role("link", name="US01 Draft Proposal").click()
        _answer_experience(page, "Beginner")
        page.get_by_role("button", name="Submit proposal", exact=True).click()
        expect(page).to_have_url(re.compile(r"/submit/.*/info/"))
        _continue(page)
        expect(page).to_have_url(re.compile(r"/questions/"))
        _answer_experience(page, "Beginner")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/profile/"))
        _submit_profile(page, "ST Speaker")
        expect(page).to_have_url(re.compile(r"/stconf/me/submissions/?$"))

    with buoc(page, "05", "check-submitted"):
        expect(page.get_by_role("heading", name="Your drafts")).to_have_count(0)
        expect(_proposal_row(page, "US01 Draft Proposal")).to_contain_text("submitted")


def test_US01_TC04_missing_title(page: Page, base_url: str) -> None:
    """[S4 / R4] A missing required title blocks progression."""
    with buoc(page, "01", "open-info-form"):
        _login_speaker(page, base_url)
        _start_submission(page, base_url)
        page.locator('textarea[name="abstract"]').fill("Required title validation.")
        track_field = page.locator('select[name="track"]')
        if track_field.count():
            track_field.select_option(label="Web")

    with buoc(page, "02", "title-required-error"):
        title = page.locator('input[name="title"]')
        _continue(page)
        expect(page).to_have_url(re.compile(r"/info/"))
        if not title.evaluate("(element) => element.validity.valueMissing"):
            raise AssertionError("The required title field is not marked missing.")


def test_US01_TC05_missing_required_answer(page: Page, base_url: str) -> None:
    """[S4 / R5] The required Experience level answer blocks progression."""
    with buoc(page, "01", "open-required-question"):
        _login_speaker(page, base_url)
        _start_submission(page, base_url)
        _fill_info(page, "US01 Missing Answer", "Required answer check.")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/questions/"))

    with buoc(page, "02", "required-answer-error"):
        radios = page.get_by_role("radio")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/questions/"))
        if not radios.first.evaluate("(element) => element.validity.valueMissing"):
            raise AssertionError("The required Experience level answer is not missing.")


def test_US01_TC06_title_at_configured_max(page: Page, base_url: str) -> None:
    """[S4 / R6] A title exactly at the configured maximum is accepted."""
    with buoc(page, "00", "precondition"):
        apply_precondition("title_max_80")

    with buoc(page, "01", "fill-max-title"):
        _login_speaker(page, base_url)
        _start_submission(page, base_url)
        _fill_info(page, "T" * 80, "Title boundary at the configured maximum.")
        expect(page.locator('input[name="title"]')).to_have_value("T" * 80)
        _continue(page)

    with buoc(page, "02", "submit-max-title"):
        _answer_experience(page)
        _continue(page)
        _submit_profile(page, "ST Speaker")
        expect(_proposal_row(page, "T" * 80)).to_contain_text("submitted")


def test_US01_TC07_title_over_configured_max(page: Page, base_url: str) -> None:
    """[S4 / R7] A title one character above the configured maximum is rejected."""
    with buoc(page, "00", "precondition"):
        apply_precondition("title_max_80")

    with buoc(page, "01", "title-too-long-error"):
        _login_speaker(page, base_url)
        _start_submission(page, base_url)
        _fill_info(page, "T" * 81, "Title one character above the configured maximum.")
        _continue(page)
        expect(page).to_have_url(re.compile(r"/info/"))
        expect(
            page.get_by_text(
                "Please write at most 80 characters. You wrote 81 characters.",
                exact=True,
            )
        ).to_be_visible()


def test_US01_TC08_closed_cfp_without_code(page: Page, base_url: str) -> None:
    """[S5 / R8] A closed CfP rejects a visitor without an access code."""
    with buoc(page, "01", "closed-cfp-blocked"):
        page.goto(f"{base_url}/stclosed/submit/", wait_until="domcontentloaded")
        expect(page).to_have_url(re.compile(r"/stclosed/cfp/?$"))
        expect(page.get_by_text("Proposals are closed", exact=True).first).to_be_visible()


def test_US01_TC09_closed_cfp_access_code(page: Page, base_url: str) -> None:
    """[S5 / R9] A valid access code permits a guest to submit after the deadline."""
    verification_offset = _mail_log_offset()

    with buoc(page, "01", "open-with-access-code"):
        _start_submission(page, base_url, event_slug="stclosed", access_code="STACCESS")

    with buoc(page, "02", "fill-proposal-info"):
        _fill_info(
            page,
            "US01 Access Code Proposal",
            "Submitted with a valid access code.",
        )
        _continue(page)
        expect(page).to_have_url(re.compile(r"/user/"))

    with buoc(page, "03", "register-and-profile"):
        _register_speaker(page)
        expect(page).to_have_url(re.compile(r"/profile/"))
        page.locator('input[name="name"]').fill("US01 New Speaker")
        page.locator('textarea[name="biography"]').fill(
            "Speaker biography for the US-01 access-code test."
        )

    with buoc(page, "04", "submit-with-code"):
        page.get_by_role("button", name=re.compile(r"^Submit proposal")).click()
        verification_path = _verification_path(verification_offset, "stclosed")
        page.goto(f"{base_url}{verification_path}", wait_until="domcontentloaded")
        page.get_by_role("button", name="Confirm email address").click()
        expect(_proposal_row(page, "US01 Access Code Proposal")).to_contain_text("in review")


def test_US01_TC10_edit_submitted_proposal(page: Page, base_url: str) -> None:
    """[S6 / R10] A speaker can edit a submitted proposal while the CfP is open."""
    with buoc(page, "01", "open-proposals"):
        _login_speaker(page, base_url)
        expect(_proposal_row(page, "P1 Web Architecture Overview")).to_be_visible()

    with buoc(page, "02", "edit-title"):
        page.get_by_role("link", name="P1 Web Architecture Overview").click()
        page.locator('input[name="title"]').fill("P1 Edited by Speaker")
        experience = page.get_by_label("Intermediate", exact=True)
        if experience.count():
            experience.check()
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.locator('input[name="title"]')).to_have_value("P1 Edited by Speaker")

    with buoc(page, "03", "verify-edited-proposal"):
        page.goto(f"{base_url}/stconf/me/submissions/", wait_until="domcontentloaded")
        row = _proposal_row(page, "P1 Edited by Speaker")
        expect(row).to_be_visible()
        expect(row).to_contain_text("submitted")


def test_US01_TC11_withdraw_submitted_proposal(page: Page, base_url: str) -> None:
    """[S7 / R11] A speaker can withdraw an editable submitted proposal."""
    with buoc(page, "01", "open-submission"):
        _login_speaker(page, base_url)
        page.get_by_role("link", name="P1 Web Architecture Overview").click()
        expect(page.get_by_role("link", name="Withdraw", exact=True)).to_be_visible()

    with buoc(page, "02", "confirm-withdraw"):
        page.get_by_role("link", name="Withdraw", exact=True).click()
        expect(page.get_by_text("Do you really want to withdraw your proposal?")).to_be_visible()
        page.get_by_role("button", name="Withdraw", exact=True).click()
        expect(page).to_have_url(re.compile(r"/stconf/me/submissions/?$"))

    with buoc(page, "03", "verify-withdrawn"):
        row = _proposal_row(page, "P1 Web Architecture Overview")
        expect(row).to_be_visible()
        expect(row).to_contain_text("withdrawn")
        expect(page.get_by_role("link", name="Withdraw", exact=True)).to_have_count(0)
