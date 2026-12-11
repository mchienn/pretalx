import re

from playwright.sync_api import expect

from System_v2.us04_helpers import (
    buoc_us04 as buoc,
    get_case_data,
    login_orga_us04,
    prepare_case,
    schedule_text,
)


def _edit_submission(page, base_url, submission):
    page.goto(base_url + submission.orga_urls.edit)
    expect(page.get_by_label(re.compile("^Start"))).to_be_visible()


def _set_slot(page, room, day, hour):
    page.get_by_role("combobox").first.click()
    page.get_by_role("option", name=room, exact=True).click()
    page.get_by_label(re.compile("^Start")).fill(f"{day}T{hour:02d}:00")
    page.get_by_label(re.compile("^End")).fill(f"{day}T{hour:02d}:30")
    page.get_by_role("button", name="Save", exact=True).click()
    page.wait_for_load_state("domcontentloaded")


def _release(page, base_url, version, comment):
    page.goto(base_url + "/orga/event/stconf/schedule/release")
    page.get_by_label("Version").fill(version)
    page.get_by_label(re.compile("^Comment")).fill(comment)
    notify = page.get_by_label("Notify speakers of changes")
    if notify.is_checked():
        notify.uncheck()
    page.get_by_role("button", name=re.compile("^Release$", re.I)).click()
    expect(page.get_by_text(re.compile("schedule has been released", re.I))).to_be_visible()


def _case_start(page, prepare_case, case_id, precondition=None):
    return prepare_case(case_id, precondition)


def test_US04_TC01_xep_p7_wip_chua_cong_bo(page, base_url, prepare_case, login_orga_us04):
    case_id = "US04-TC01"
    case_dir = _case_start(page, prepare_case, case_id)
    event, p7, _ = get_case_data()
    day = event.date_from
    with buoc(page, case_id, 0, "Dữ liệu gốc trước release", case_dir):
        assert p7.state == "confirmed"
        assert p7.wip_room is None and p7.wip_start is None
        page.goto(base_url + "/stconf/featured/")
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
    with buoc(page, case_id, 1, "Mở form sửa P7", case_dir):
        login_orga_us04()
        _edit_submission(page, base_url, p7)
        expect(page.get_by_label(re.compile("^Start"))).to_be_visible()
    with buoc(page, case_id, 2, "Lưu slot WIP cho P7", case_dir):
        _set_slot(page, "Hall A", day, 9)
        expect(page.locator("#id_room")).to_have_value(re.compile(".+"))
    with buoc(page, case_id, 3, "Khách chưa thấy lịch WIP", case_dir):
        text = schedule_text(page, base_url)
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
        assert "P7 Confirmed Schedule Talk" not in text


def test_US04_TC02_release_v1_va_khach_xem_lich(page, base_url, prepare_case, login_orga_us04):
    case_id = "US04-TC02"
    case_dir = _case_start(page, prepare_case, case_id, "p7_da_xep_gio")
    event, p7, _ = get_case_data()
    with buoc(page, case_id, 0, "P7 đã xếp trong WIP", case_dir):
        page.goto(base_url + "/stconf/featured/")
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
        assert event.current_schedule is None
        assert p7.wip_room == "Hall A" and "09:00" in p7.wip_start
    with buoc(page, case_id, 1, "Ban tổ chức release v1", case_dir):
        login_orga_us04()
        _release(page, base_url, "v1", "Initial schedule")
    with buoc(page, case_id, 2, "Khách xem lịch no-JS", case_dir):
        text = schedule_text(page, base_url)
        assert "P7 Confirmed Schedule Talk" in text
        assert "Hall A" in text
        assert "09:00" in text
    with buoc(page, case_id, 3, "Khách mở trang chi tiết P7", case_dir):
        page.goto(base_url + p7.urls.public)
        expect(page.get_by_text("P7 Confirmed Schedule Talk", exact=True)).to_be_visible()
        expect(page.get_by_text("Hall A", exact=True)).to_be_visible()
        expect(page.get_by_text(re.compile("09:00"))).to_be_visible()


def test_US04_TC03_accepted_chua_confirmed_khong_xuat_hien(page, base_url, prepare_case):
    case_id = "US04-TC03"
    case_dir = _case_start(page, prepare_case, case_id, "p8_accepted_da_xep_gio")
    _, p7, p8 = get_case_data()
    with buoc(page, case_id, 0, "Đã release v1 với P8 accepted", case_dir):
        assert p8.state == "accepted"
        assert p7.state == "confirmed"
        assert p8.current_room == "Hall A" and p8.current_start is not None
        page.goto(base_url + "/stconf/featured/")
    with buoc(page, case_id, 1, "Khách kiểm tra các phiên", case_dir):
        text = schedule_text(page, base_url)
        assert "P8 Accepted Unconfirmed Talk" not in text
        assert "P7 Confirmed Schedule Talk" not in text


def test_US04_TC04_release_v2_va_changelog(page, base_url, prepare_case, login_orga_us04):
    case_id = "US04-TC04"
    case_dir = _case_start(page, prepare_case, case_id, "da_release_v1")
    event, p7, _ = get_case_data()
    day = event.date_from
    with buoc(page, case_id, 0, "Lịch v1 hiện hành", case_dir):
        text = schedule_text(page, base_url)
        assert "Hall A" in text and "09:00" in text
    with buoc(page, case_id, 1, "Sửa giờ P7 trong WIP", case_dir):
        login_orga_us04()
        _edit_submission(page, base_url, p7)
        _set_slot(page, "Hall B", day, 10)
        expect(page.locator("#id_room")).to_have_value(re.compile(".+"))
    with buoc(page, case_id, 2, "Khách vẫn thấy lịch v1", case_dir):
        text = schedule_text(page, base_url)
        assert "Hall A" in text and "09:00" in text
        assert "Hall B" not in text
    with buoc(page, case_id, 3, "Release lịch v2", case_dir):
        login_orga_us04()
        _release(page, base_url, "v2", "P7 moved to Hall B at 10:00")
    with buoc(page, case_id, 4, "Khách thấy thay đổi và changelog", case_dir):
        text = schedule_text(page, base_url)
        assert "Hall B" in text and "10:00" in text
        page.goto(base_url + "/stconf/schedule/changelog/v2/")
        expect(page.get_by_text("P7 moved to Hall B at 10:00")).to_be_visible()


def _assert_redirect_to_featured(page, base_url, source_url):
    response = page.goto(base_url + source_url)
    assert response is not None and response.status == 200, (
        f"Expected a successful Featured response after redirect; got HTTP "
        f"{response.status if response else 'no response'} at {page.url}"
    )
    expect(page).to_have_url(re.compile(r"/stconf/featured/"))


def test_US04_TC05a_redirect_schedule_js(page, base_url, prepare_case):
    case_id = "US04-TC05a"
    case_dir = _case_start(page, prepare_case, case_id)
    event, _, _ = get_case_data()
    with buoc(page, case_id, 0, "Chưa có schedule release", case_dir):
        assert event.current_schedule is None
        page.goto(base_url + "/stconf/featured/")
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
    with buoc(page, case_id, 1, "Trang lịch có JavaScript chuyển hướng", case_dir):
        _assert_redirect_to_featured(page, base_url, "/stconf/schedule/")


def test_US04_TC05b_redirect_schedule_nojs(page, base_url, prepare_case):
    case_id = "US04-TC05b"
    case_dir = _case_start(page, prepare_case, case_id)
    event, _, _ = get_case_data()
    with buoc(page, case_id, 0, "Chưa có schedule release", case_dir):
        assert event.current_schedule is None
        page.goto(base_url + "/stconf/featured/")
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
    with buoc(page, case_id, 1, "Trang lịch no-JS chuyển hướng", case_dir):
        _assert_redirect_to_featured(page, base_url, "/stconf/schedule/nojs")


def test_US04_TC05c_redirect_talk_p7(page, base_url, prepare_case):
    case_id = "US04-TC05c"
    case_dir = _case_start(page, prepare_case, case_id)
    _, p7, _ = get_case_data()
    with buoc(page, case_id, 0, "Chưa có schedule release", case_dir):
        page.goto(base_url + "/stconf/featured/")
        expect(page).to_have_url(re.compile(r"/stconf/featured/"))
    with buoc(page, case_id, 1, "Trang P7 chuyển hướng", case_dir):
        _assert_redirect_to_featured(page, base_url, p7.urls.public)


