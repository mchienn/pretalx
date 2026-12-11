"""System tests for US-02: Reviewer scores proposals (S1-S9, plan v4)."""

from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from System_v2.conftest import apply_precondition, buoc, login_orga


def _select_score(page: Page, value_label: str) -> None:
    page.get_by_role("radio", name=re.compile(re.escape(value_label))).check()


def _review_row_for(page: Page, title_fragment: str):
    return page.get_by_role("row").filter(has_text=title_fragment)


def _review_text_box(page: Page):
    return page.get_by_role("textbox", name=re.compile(r"^Review\b"))


def test_US02_TC01_cham_diem_p1_save(page: Page, base_url: str) -> None:
    """[S1 / R1] Main flow: reviewer scores P1 with Save and checks dashboard."""
    with buoc(page, "01", "login-reviewer"):
        login_orga(page, base_url, "reviewer@st.test")

    with buoc(page, "02", "open-review-dashboard"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(_review_row_for(page, "P1 Web Architecture Overview")).to_be_visible()

    with buoc(page, "03", "open-p1-review-form"):
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        expect(page.get_by_role("radio", name=re.compile(r"3 - Excellent"))).to_be_visible()
        expect(page.get_by_role("button", name="Save", exact=True)).to_be_visible()
        expect(page.get_by_role("button", name="Save and next", exact=True)).to_be_visible()

    with buoc(page, "04", "fill-p1-score-and-text"):
        _select_score(page, "3 - Excellent")
        _review_text_box(page).fill("Strong technical depth for P1.")
        expect(page.get_by_role("radio", name=re.compile(r"3 - Excellent"))).to_be_checked()
        expect(_review_text_box(page)).to_have_value("Strong technical depth for P1.")

    with buoc(page, "05", "p1-review-saved"):
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page).to_have_url(re.compile(r"/orga/event/stconf/submissions/P1/reviews/?$"))
        expect(page.get_by_role("row").filter(has_text="Strong technical depth for P1.")).to_be_visible()
        expect(page.get_by_role("button", name="Edit")).to_be_visible()

    with buoc(page, "06", "dashboard-shows-p1-score"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        p1_row = _review_row_for(page, "P1 Web Architecture Overview")
        expect(p1_row).to_be_visible()
        expect(p1_row).to_contain_text("3.0")


def test_US02_TC02_save_and_next_p2_sang_p3(page: Page, base_url: str) -> None:
    """[S2 / R1] Alternative flow: Save and next on P2 transitions to P3."""
    with buoc(page, "01", "open-p2-review-form"):
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P2/reviews/",
            wait_until="domcontentloaded",
        )
        expect(page.get_by_role("heading", name=re.compile(r"P2 Assigned Web Patterns"))).to_be_visible()
        expect(page.get_by_role("button", name="Save and next", exact=True)).to_be_visible()

    with buoc(page, "02", "fill-p2-review"):
        _select_score(page, "2 - Good")
        _review_text_box(page).fill("Good Web talk P2.")
        expect(page.get_by_role("radio", name=re.compile(r"2 - Good"))).to_be_checked()

    with buoc(page, "03", "redirected-to-p3"):
        page.get_by_role("button", name="Save and next", exact=True).click()
        expect(page).to_have_url(re.compile(r"/orga/event/stconf/submissions/P3/reviews/?$"))
        expect(page.get_by_role("heading", name=re.compile(r"P3 Assigned Web Next Target"))).to_be_visible()

    with buoc(page, "04", "dashboard-shows-p2-score"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        p2_row = _review_row_for(page, "P2 Assigned Web Patterns")
        p3_row = _review_row_for(page, "P3 Assigned Web Next Target")
        expect(p2_row).to_contain_text("2.0")
        expect(p3_row).not_to_contain_text("2.0")
        expect(p3_row).not_to_contain_text("3.0")


def test_US02_TC03_sua_bai_cham_p1(page: Page, base_url: str) -> None:
    """[S3 / R1] Alternative flow: edit existing review on P1 from score 2 to 3."""
    with buoc(page, "00", "precondition"):
        apply_precondition("p1_da_cham", "reviewer@st.test", 2)
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        old_row = page.get_by_role("row").filter(has_text="Initial review for S3.")
        expect(old_row).to_be_visible()
        page.get_by_role("button", name="Save", exact=True).scroll_into_view_if_needed()

    with buoc(page, "01", "open-edit-form"):
        page.get_by_role("button", name="Edit").click()
        expect(page.get_by_role("radio", name=re.compile(r"2 - Good"))).to_be_checked()
        expect(_review_text_box(page)).to_have_value("Initial review for S3.")
        page.wait_for_timeout(450)
        page.get_by_role("button", name="Save", exact=True).scroll_into_view_if_needed()

    with buoc(page, "02", "updated-review-saved"):
        _select_score(page, "3 - Excellent")
        _review_text_box(page).fill("Updated review score to 3.")
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page).to_have_url(re.compile(r"/orga/event/stconf/submissions/P1/reviews/?$"))
        new_row = page.get_by_role("row").filter(has_text="Updated review score to 3.")
        expect(new_row).to_be_visible()
        expect(page.get_by_role("row").filter(has_text="Initial review for S3.")).to_have_count(0)
        page.get_by_role("button", name="Save", exact=True).scroll_into_view_if_needed()


def test_US02_TC04_thieu_diem_bat_buoc(page: Page, base_url: str) -> None:
    """[S4 / R1] Exception: submitting without required Content score fails validation."""
    with buoc(page, "01", "open-p1-form"):
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        expect(page.get_by_role("radio", name=re.compile(r"3 - Excellent"))).not_to_be_checked()

    with buoc(page, "02", "required-score-error"):
        _review_text_box(page).fill("Comment without score")
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page).to_have_url(re.compile(r"/orga/event/stconf/submissions/P1/reviews/?$"))
        expect(page.get_by_text("This field is required.", exact=True)).to_be_visible()

    with buoc(page, "03", "p1-still-unreviewed"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        p1_row = _review_row_for(page, "P1 Web Architecture Overview")
        expect(p1_row).to_be_visible()
        expect(p1_row).not_to_contain_text("3.0")
        expect(p1_row).not_to_contain_text("2.0")
        expect(p1_row).not_to_contain_text("1.0")
        expect(p1_row).not_to_contain_text("0.0")


def test_US02_TC05_tu_cham_de_xuat_p5(page: Page, base_url: str) -> None:
    """[S5 / R5] Exception: reviewer cannot review their own proposal P5."""
    with buoc(page, "01", "dashboard-excludes-p5"):
        login_orga(page, base_url, "reviewer.speaker@st.test")
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(_review_row_for(page, "P1 Web Architecture Overview")).to_be_visible()
        expect(_review_row_for(page, "P5 Reviewer Own Proposal")).to_have_count(0)

    with buoc(page, "02", "p5-own-proposal-blocked"):
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P5/reviews/",
            wait_until="domcontentloaded",
        )
        expect(
            page.get_by_text(
                "You’re not allowed to review or see reviews for your own proposals.",
                exact=False,
            )
        ).to_be_visible()
        expect(page.get_by_role("button", name="Save", exact=True)).to_have_count(0)


def test_US02_TC06_pha_selection_khong_luu(page: Page, base_url: str) -> None:
    """[S6 / R2] Exception: Selection phase (Can review = off) is read-only."""
    with buoc(page, "00", "precondition"):
        apply_precondition("pha_selection_hoat_dong")
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(_review_row_for(page, "P1 Web Architecture Overview")).to_be_visible()

    with buoc(page, "01", "selection-phase-readonly"):
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        expect(page.get_by_role("heading", name=re.compile(r"P1 Web Architecture Overview"))).to_be_visible()
        expect(page.get_by_role("button", name="Save", exact=True)).to_have_count(0)
        expect(page.get_by_role("button", name="Save and next", exact=True)).to_have_count(0)


def test_US02_TC07_gioi_han_track_security(page: Page, base_url: str) -> None:
    """[S7 / R4] Exception: track-limited reviewer only sees Security (P4) and is denied P1."""
    with buoc(page, "01", "dashboard-only-security"):
        login_orga(page, base_url, "reviewer.track@st.test")
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(_review_row_for(page, "P4 Security Hardening Guide")).to_be_visible()
        expect(_review_row_for(page, "P1 Web Architecture Overview")).to_have_count(0)
        expect(_review_row_for(page, "P2 Assigned Web Patterns")).to_have_count(0)

    with buoc(page, "02", "p1-track-denied"):
        response = page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        assert response is not None and response.status in (403, 404)
        expect(page.get_by_role("button", name="Save", exact=True)).to_have_count(0)


def test_US02_TC08_de_xuat_accepted_p6(page: Page, base_url: str) -> None:
    """[S8 / R3] Exception: already accepted submission P6 is read-only during Review phase."""
    with buoc(page, "01", "p6-accepted-readonly"):
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P6/reviews/",
            wait_until="domcontentloaded",
        )
        expect(page.get_by_role("heading", name=re.compile(r"P6 Accepted Proposal"))).to_be_visible()
        expect(page.get_by_role("button", name="Save", exact=True)).to_have_count(0)
        expect(page.get_by_role("button", name="Save and next", exact=True)).to_have_count(0)


def test_US02_TC09_assigned_only(page: Page, base_url: str) -> None:
    """[S9 / R6, R7] Alternative flow: Assigned only shows P2/P3, denies P1, allows P2."""
    with buoc(page, "00", "precondition"):
        apply_precondition("pha_chi_phan_cong")
        login_orga(page, base_url, "reviewer@st.test")

    with buoc(page, "01", "dashboard-only-assigned"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(_review_row_for(page, "P2 Assigned Web Patterns")).to_be_visible()
        expect(_review_row_for(page, "P3 Assigned Web Next Target")).to_be_visible()
        expect(_review_row_for(page, "P1 Web Architecture Overview")).to_have_count(0)
        expect(_review_row_for(page, "P4 Security Hardening Guide")).to_have_count(0)

    with buoc(page, "02", "p1-unassigned-denied"):
        response = page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/reviews/",
            wait_until="domcontentloaded",
        )
        assert response is not None and response.status in (403, 404)
        expect(page.get_by_role("button", name="Save", exact=True)).to_have_count(0)

    with buoc(page, "03", "p2-assigned-reviewed"):
        page.goto(
            f"{base_url}/orga/event/stconf/submissions/P2/reviews/",
            wait_until="domcontentloaded",
        )
        _select_score(page, "3 - Excellent")
        _review_text_box(page).fill("Assigned review for P2.")
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.get_by_role("row").filter(has_text="Assigned review for P2.")).to_be_visible()
