# Bộ ca kiểm thử hệ thống — US-02

Phạm vi hiện tại: **US-02 — Người phản biện chấm điểm đề xuất** (`S1`–`S9`, 9 ca `US02-TC01`..`US02-TC09`).
Mỗi ca là một đơn vị độc lập: trước mỗi ca khôi phục CSDL sạch từ `seed.sqlite3` (`khoi_phuc.py`), sau đó chạy hàm precondition (nếu có) trong `tien_dieu_kien.py`.
Tất cả ca đang ở trạng thái `Chưa chạy` chờ bước S5 (thủ công) và S6 (tự động Playwright).

---

## 1. Bảng quyết định quyền chấm điểm (US-02)

Điều kiện được xét theo đúng thứ tự trong `can_be_reviewed` (`C1`–`C2`), `has_reviewer_access` (`C3`–`C5`) và `is_speaker` (`C6`):

| Điều kiện / Quy tắc | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|---|
| **C1:** Pha hoạt động bật `Can review` | T | F | T | T | T | T | T |
| **C2:** `P` ở trạng thái `submitted` | T | – | F | T | T | T | T |
| **C3:** `Proposal visibility` của pha = `Assigned only` | F | – | – | F | F | T | T |
| **C4:** `P` được phân công cho người phản biện | – | – | – | – | – | F | T |
| **C5:** Đội có quyền với track của `P` (không giới hạn track, hoặc `P` thuộc track được giới hạn) | T | – | – | F | T | – | – |
| **C6:** Người phản biện là diễn giả của `P` | F | – | – | – | T | – | F |
| **Kết quả** | Có trong danh sách, chấm được | Xem được, không lưu được | Xem được, không lưu được | Không có trong danh sách, mở URL bị từ chối | Không có trong danh sách, mở URL thì chỉ đọc | Không có trong danh sách, mở URL bị từ chối | Có trong danh sách, chấm được |
| **Ca kiểm thử** | `US02-TC01`..`04` (`S1`–`S4`) | `US02-TC06` (`S6`) | `US02-TC08` (`S8`) | `US02-TC07` (`S7`) | `US02-TC05` (`S5`) | `US02-TC09` bước 03 (`S9`) | `US02-TC09` bước 04–05 (`S9`) |

---

## 2. Bảng bước chi tiết các ca kiểm thử (US-02)

### US02-TC01 — [S1 / R1] `reviewer@st.test` chấm điểm và nhận xét `P1`, lưu bằng `Save`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Mở trang đăng nhập tổ chức và đăng nhập | Email `reviewer@st.test`, mật khẩu seed | Chuyển vào trang sự kiện `/orga/event/stconf/` | Đạt | `minh_chung/US02-TC01/01_login-reviewer.png` |
| 02 | G3 (`reviewer@st.test`) | Mở bảng điều khiển `Reviews` | URL `/orga/event/stconf/reviews/` | Hiển thị bảng phản biện của `stconf`, có đề xuất `P1` | Đạt | `minh_chung/US02-TC01/02_open-review-dashboard.png` |
| 03 | G3 (`reviewer@st.test`) | Mở trang chấm đề xuất `P1` | URL `/orga/event/stconf/submissions/P1/reviews/` | Hiển thị thông tin `P1`, form `#own-review` với hạng mục `"Content"` (0–3) và nút `Save`, `Save and next` | Đạt | `minh_chung/US02-TC01/03_open-p1-review-form.png` |
| 04 | G3 (`reviewer@st.test`) | Chọn điểm `3` ở `"Content"` và nhập nhận xét | Score `3`, Text `"Strong technical depth for P1."` | Điểm `3` được chọn và ô nhận xét hiển thị đúng nội dung | Đạt | `minh_chung/US02-TC01/04_fill-p1-score-and-text.png` |
| 05 | G3 (`reviewer@st.test`) | Bấm nút `Save` | `review_submit=save` | Ở lại trang `P1`; bảng bài chấm hiển thị điểm `3` và nhận xét vừa lưu | Đạt | `minh_chung/US02-TC01/05_p1-review-saved.png` |
| 06 | G3 (`reviewer@st.test`) | Mở lại bảng tổng hợp `Reviews` | URL `/orga/event/stconf/reviews/` | Dòng `P1` hiển thị điểm `3` của `reviewer@st.test` | Đạt | `minh_chung/US02-TC01/06_dashboard-shows-p1-score.png` |

### US02-TC02 — [S2 / R1] Chấm `P2` bằng `Save and next` → mở form chấm `P3`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P2` và `P3` được phân công cho `reviewer@st.test`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở trang chấm `P2` | `reviewer@st.test`, `/orga/event/stconf/submissions/P2/reviews/` | Hiển thị form chấm cho `P2` | Đạt | `minh_chung/US02-TC02/01_open-p2-review-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chọn điểm `"Content"` và nhập nhận xét cho `P2` | Score `2`, Text `"Good Web talk P2."` | Form nhận đủ điểm `2` và nhận xét | Đạt | `minh_chung/US02-TC02/02_fill-p2-review.png` |
| 03 | G3 (`reviewer@st.test`) | Bấm nút `Save and next` | `review_submit=save_and_next` | Bài chấm `P2` được lưu; trình duyệt chuyển thẳng sang `/orga/event/stconf/submissions/P3/reviews/` (đề xuất được phân công chưa chấm còn lại duy nhất) | Đạt | `minh_chung/US02-TC02/03_redirected-to-p3.png` |
| 04 | G3 (`reviewer@st.test`) | Mở lại bảng `Reviews` kiểm tra | URL `/orga/event/stconf/reviews/` | `P2` hiển thị điểm `2`; `P3` vẫn chưa có điểm của `reviewer@st.test` | Đạt | `minh_chung/US02-TC02/04_dashboard-shows-p2-score.png` |

### US02-TC03 — [S3 / R1] Sửa bài chấm `P1` đã lưu

**Precondition:** `p1_da_cham(reviewer, 2)` — khôi phục `seed.sqlite3` rồi tạo bài chấm `P1` điểm `2` cho `reviewer@st.test`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py p1_da_cham` rồi mở `P1` | `P1` có sẵn điểm `2` của `reviewer@st.test` | Trang `P1` hiển thị bảng bài chấm hiện tại với điểm `2` | Đạt | `minh_chung/US02-TC03/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở phần chỉnh sửa bài chấm của mình trên `P1` | Bấm `Edit` (mở `#own-review`) | Form sửa hiện sẵn điểm `2` và nhận xét cũ | Đạt | `minh_chung/US02-TC03/01_open-edit-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chọn điểm mới `3`, sửa nhận xét và bấm `Save` | Score `3`, Text `"Updated review score to 3."` | Bảng bài chấm trên `P1` hiển thị điểm mới `3` và nhận xét mới thay thế bản cũ (vẫn chỉ 1 bài chấm của mình) | Đạt | `minh_chung/US02-TC03/02_updated-review-saved.png` |

### US02-TC04 — [S4 / R1] Bỏ trống hạng mục điểm bắt buộc `"Content"`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở trang chấm `P1` | `reviewer@st.test`, `/orga/event/stconf/submissions/P1/reviews/` | Hiển thị form chấm `#own-review` với hạng mục bắt buộc `"Content"` chưa chọn | Đạt | `minh_chung/US02-TC04/01_open-p1-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chỉ nhập nhận xét, bỏ trống `"Content"` và bấm `Save` | Score `(trống)`, Text `"Comment without score"` | Giữ nguyên URL `P1`; hiển thị lỗi trường bắt buộc (`This field is required.`) | Đạt | `minh_chung/US02-TC04/02_required-score-error.png` |
| 03 | G3 (`reviewer@st.test`) | Mở bảng `Reviews` kiểm tra | URL `/orga/event/stconf/reviews/` | `P1` vẫn chưa có bài chấm/điểm của `reviewer@st.test` | Đạt | `minh_chung/US02-TC04/03_p1-still-unreviewed.png` |

### US02-TC05 — [S5 / R5] `reviewer.speaker@st.test` mở đề xuất của chính mình (`P5`)

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P5` có diễn giả là `reviewer.speaker@st.test`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer.speaker@st.test`) | Đăng nhập và mở bảng phản biện `Reviews` | `reviewer.speaker@st.test`, `/orga/event/stconf/reviews/` | Bảng phản biện hiển thị `P1`..`P4`, **không** có đề xuất `P5` | Đạt | `minh_chung/US02-TC05/01_dashboard-excludes-p5.png` |
| 02 | G3 (`reviewer.speaker@st.test`) | Mở thẳng URL trang chấm của `P5` | URL `/orga/event/stconf/submissions/P5/reviews/` | Hiển thị cảnh báo `"You’re not allowed to review or see reviews for your own proposals."`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC05/02_p5-own-proposal-blocked.png` |

### US02-TC06 — [S6 / R2] Pha `Selection` đang hoạt động (`Can review = tắt`)

**Precondition:** `pha_selection_hoat_dong()` — khôi phục `seed.sqlite3` rồi đặt pha `"Selection"` làm pha hoạt động trên `stconf`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py pha_selection_hoat_dong` rồi đăng nhập `reviewer@st.test` | Pha hoạt động là `Selection` (`Can review = tắt`) | Mở được `/orga/event/stconf/reviews/` thấy `P1` | Đạt | `minh_chung/US02-TC06/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở trang chấm của `P1` (`submitted`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Trang hiển thị chỉ đọc: thấy thông tin `P1`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC06/01_selection-phase-readonly.png` |

### US02-TC07 — [S7 / R4] Giới hạn theo track (`reviewer.track@st.test` chỉ track `"Security"`)

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`reviewer.track@st.test` thuộc `"ST Track Reviewers"` giới hạn track `"Security"`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer.track@st.test`) | Đăng nhập và mở bảng phản biện `Reviews` | `reviewer.track@st.test`, `/orga/event/stconf/reviews/` | Bảng chỉ hiển thị `P4` (track `Security`); không thấy `P1`, `P2`, `P3`, `P5` (track `Web`) | Đạt | `minh_chung/US02-TC07/01_dashboard-only-security.png` |
| 02 | G3 (`reviewer.track@st.test`) | Mở thẳng URL chấm của `P1` (track `Web`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Hệ thống từ chối truy cập (HTTP 403/404, không hiển thị form chấm) | Đạt | `minh_chung/US02-TC07/02_p1-track-denied.png` |

### US02-TC08 — [S8 / R3] Đề xuất đã `accepted` (`P6`) trong pha `"Review"`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P6` ở trạng thái `accepted`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở URL trang chấm của `P6` (`accepted`) | `reviewer@st.test`, `/orga/event/stconf/submissions/P6/reviews/` | Trang hiển thị chỉ đọc: thấy thông tin `P6`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC08/01_p6-accepted-readonly.png` |

### US02-TC09 — [S9 / R6, R7] Pha đặt `Proposal visibility = Assigned only`

**Precondition:** `pha_chi_phan_cong()` — khôi phục `seed.sqlite3` rồi đặt `proposal_visibility="assigned"` cho pha `"Review"` của `stconf`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py pha_chi_phan_cong` rồi đăng nhập `reviewer@st.test` | `Proposal visibility = Assigned only` | Vào được `/orga/event/stconf/` | Đạt | `minh_chung/US02-TC09/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở bảng phản biện `Reviews` | URL `/orga/event/stconf/reviews/` | Chỉ hiển thị `P2` và `P3` (được phân công); không thấy `P1`, `P4`, `P5` | Đạt | `minh_chung/US02-TC09/01_dashboard-only-assigned.png` |
| 02 | G3 (`reviewer@st.test`) | Mở thẳng URL chấm của `P1` (không được phân công — quy tắc `R6`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Hệ thống từ chối truy cập (HTTP 403/404, không hiển thị form chấm) | Đạt | `minh_chung/US02-TC09/02_p1-unassigned-denied.png` |
| 03 | G3 (`reviewer@st.test`) | Mở trang chấm `P2` (được phân công — quy tắc `R7`), chọn điểm `3` và bấm `Save` | `/orga/event/stconf/submissions/P2/reviews/`, Score `3` | Lưu bài chấm `P2` thành công và hiển thị điểm `3` | Đạt | `minh_chung/US02-TC09/03_p2-assigned-reviewed.png` |
