"""Kiểm thử hệ thống tự động bằng Playwright cho US-03 — Ban tổ chức quyết định và thông báo kết quả.

Mã ca và mã bước khớp 1-1 với ``system_v2/bo_test_he_thong.csv``.
"""

from __future__ import annotations

import re

from playwright.sync_api import Browser, Page, expect

from System_v2.st_helpers import apply_precondition, buoc, login_orga, login_speaker


def _mo_menu_trang_thai_va_doi(page: Page, nhan_trang_thai: str) -> None:
    """Mở dropdown trạng thái trên trang chi tiết đề xuất, chọn trạng thái mới và bấm Do it."""
    page.locator("details.submission-state-dropdown > summary").click()
    page.get_by_role("menuitem", name=re.compile(rf"^{re.escape(nhan_trang_thai)}$", re.I)).click()
    do_it = page.get_by_role("button", name="Do it")
    expect(do_it).to_be_visible()
    with page.expect_navigation():
        do_it.click()
    page.wait_for_load_state("domcontentloaded")


def test_US03_TC01_chap_nhan_va_gui_thu(browser: Browser, base_url: str) -> None:
    """US03-TC01 (US-03 S1): Ban tổ chức chấp nhận P1, gửi thư trong Outbox, diễn giả thấy thư."""
    ctx_orga = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    ctx_speaker = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    try:
        orga_page = ctx_orga.new_page()
        speaker_page = ctx_speaker.new_page()

        with buoc(orga_page, "00", "trang-thai-xuat-phat"):
            login_orga(orga_page, base_url, "orga@st.test")
            orga_page.goto(f"{base_url}/orga/event/stconf/submissions/P1/", wait_until="domcontentloaded")
            expect(orga_page.get_by_text("P1 Web Architecture Overview").first).to_be_visible()
            expect(orga_page.locator("details.submission-state-dropdown > summary")).to_contain_text("submitted")

        with buoc(orga_page, "01", "chap-nhan-de-xuat"):
            _mo_menu_trang_thai_va_doi(orga_page, "accepted")
            orga_page.goto(f"{base_url}/orga/event/stconf/submissions/P1/", wait_until="domcontentloaded")
            expect(orga_page.locator("details.submission-state-dropdown > summary")).to_contain_text("accepted")

        with buoc(orga_page, "02", "kiem-tra-outbox-nhap"):
            orga_page.goto(f"{base_url}/orga/event/stconf/mails/outbox/", wait_until="domcontentloaded")
            expect(orga_page.get_by_text("Your proposal: P1 Web Architecture Overview")).to_be_visible()
            expect(orga_page.get_by_text("ST Speaker")).to_be_visible()

        with buoc(orga_page, "03", "gui-thu-outbox"):
            orga_page.get_by_role("link", name="Send all").click()
            send_btn = orga_page.get_by_role("button", name="Send")
            expect(send_btn).to_be_visible()
            with orga_page.expect_navigation():
                send_btn.click()
            orga_page.wait_for_load_state("domcontentloaded")
            expect(orga_page.get_by_text("1 emails have been processed.")).to_be_visible()
            orga_page.goto(f"{base_url}/orga/event/stconf/mails/outbox/", wait_until="domcontentloaded")
            expect(orga_page.get_by_text("Your proposal: P1 Web Architecture Overview")).to_have_count(0)

        with buoc(speaker_page, "04", "dien-gia-thay-thu"):
            login_speaker(speaker_page, base_url, "speaker@st.test")
            speaker_page.goto(f"{base_url}/stconf/me/mails/", wait_until="domcontentloaded")
            expect(speaker_page.get_by_role("heading", name="Your Emails")).to_be_visible()
            expect(speaker_page.get_by_text("Your proposal: P1 Web Architecture Overview")).to_be_visible()
    finally:
        ctx_orga.close()
        ctx_speaker.close()


def test_US03_TC02_tu_choi_de_xuat(page: Page, base_url: str) -> None:
    """US03-TC02 (US-03 S2): Ban tổ chức từ chối P2 tạo thư từ chối dạng nháp trong Outbox."""
    with buoc(page, "00", "trang-thai-xuat-phat"):
        login_orga(page, base_url, "orga@st.test")
        page.goto(f"{base_url}/orga/event/stconf/submissions/P2/", wait_until="domcontentloaded")
        expect(page.get_by_text("P2 Assigned Web Patterns").first).to_be_visible()
        expect(page.locator("details.submission-state-dropdown > summary")).to_contain_text("submitted")

    with buoc(page, "01", "tu-choi-de-xuat"):
        _mo_menu_trang_thai_va_doi(page, "not accepted")
        page.goto(f"{base_url}/orga/event/stconf/submissions/P2/", wait_until="domcontentloaded")
        expect(page.locator("details.submission-state-dropdown > summary")).to_contain_text("not accepted")

    with buoc(page, "02", "kiem-tra-outbox-tu-choi"):
        page.goto(f"{base_url}/orga/event/stconf/mails/outbox/", wait_until="domcontentloaded")
        expect(page.get_by_text("Your proposal: P2 Assigned Web Patterns")).to_be_visible()
        expect(page.get_by_text("ST Other Speaker")).to_be_visible()


def test_US03_TC03_dien_gia_xac_nhan_tham_gia(page: Page, base_url: str) -> None:
    """US03-TC03 (US-03 S3): Diễn giả xác nhận tham gia đề xuất P8 (accepted -> confirmed)."""
    with buoc(page, "00", "trang-thai-xuat-phat"):
        login_speaker(page, base_url, "speaker@st.test")
        page.goto(f"{base_url}/stconf/me/submissions/", wait_until="domcontentloaded")
        expect(page.get_by_text("P8 Accepted Unconfirmed Talk")).to_be_visible()
        expect(page.locator("a[href$='/P8/confirm']")).to_be_visible()

    with buoc(page, "01", "mo-trang-xac-nhan"):
        page.locator("a[href$='/P8/confirm']").click()
        page.wait_for_load_state("domcontentloaded")
        expect(page.get_by_role("button", name="Confirm")).to_be_visible()

    with buoc(page, "02", "xac-nhan-tham-gia"):
        with page.expect_navigation():
            page.get_by_role("button", name="Confirm").click()
        page.wait_for_load_state("domcontentloaded")
        expect(
            page.get_by_text("Your session has been confirmed – we’re looking forward to seeing you!")
        ).to_be_visible()
        row = page.locator("tr", has_text="P8 Accepted Unconfirmed Talk")
        expect(row).to_contain_text("confirmed")


def test_US03_TC04_thu_nhap_chua_hien_voi_dien_gia(browser: Browser, base_url: str) -> None:
    """US03-TC04 (US-03 S4): Thư quyết định còn dạng nháp trong Outbox chưa hiển thị ở Your Emails."""
    apply_precondition("p1_da_chap_nhan_chua_gui_thu")

    ctx_orga = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    ctx_speaker = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    try:
        orga_page = ctx_orga.new_page()
        speaker_page = ctx_speaker.new_page()

        with buoc(orga_page, "00", "trang-thai-xuat-phat"):
            login_orga(orga_page, base_url, "orga@st.test")
            orga_page.goto(f"{base_url}/orga/event/stconf/mails/outbox/", wait_until="domcontentloaded")
            expect(orga_page.get_by_text("Your proposal: P1 Web Architecture Overview")).to_be_visible()

        with buoc(speaker_page, "01", "dien-gia-chua-thay-thu"):
            login_speaker(speaker_page, base_url, "speaker@st.test")
            speaker_page.goto(f"{base_url}/stconf/me/mails/", wait_until="domcontentloaded")
            expect(speaker_page.get_by_role("heading", name="Your Emails")).to_be_visible()
            expect(speaker_page.get_by_text("Your proposal: P1 Web Architecture Overview")).to_have_count(0)
    finally:
        ctx_orga.close()
        ctx_speaker.close()


def test_US03_TC05_phan_bien_khong_doi_duoc_trang_thai(page: Page, base_url: str) -> None:
    """US03-TC05 (US-03 S5): reviewer@st.test trong pha Review (dữ liệu gốc) không đổi được trạng thái."""
    with buoc(page, "00", "trang-thai-xuat-phat"):
        login_orga(page, base_url, "reviewer@st.test")
        page.goto(f"{base_url}/orga/event/stconf/submissions/P1/", wait_until="domcontentloaded")
        expect(page.get_by_text("P1 Web Architecture Overview").first).to_be_visible()
        expect(page.locator("a[href*='/P1/accept']")).to_have_count(0)
        expect(page.locator("a[href*='/P1/reject']")).to_have_count(0)

    with buoc(page, "01", "kiem-tra-bang-phan-bien"):
        page.goto(f"{base_url}/orga/event/stconf/reviews/", wait_until="domcontentloaded")
        expect(page.locator("a[href*='/P1/accept']")).to_have_count(0)
        expect(page.locator("a[href*='/P1/reject']")).to_have_count(0)

    with buoc(page, "02", "truy-cap-truc-tiep-accept"):
        response = page.goto(
            f"{base_url}/orga/event/stconf/submissions/P1/accept",
            wait_until="domcontentloaded",
        )
        assert response is not None and response.status == 404
        page.goto(f"{base_url}/orga/event/stconf/submissions/P1/", wait_until="domcontentloaded")
        expect(page.get_by_text("submitted").first).to_be_visible()
