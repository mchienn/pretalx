# Prompt thiết kế ca kiểm thử hệ thống (S2)

Bạn là kỹ sư kiểm thử hệ thống. Hãy đọc:
- `system_v2/KE_HOACH_KIEM_THU_HE_THONG.md` (mục 2, 2.1, 3, 4, 5, 6, 7);
- Đặc tả từng user story đã duyệt baseline ở S1b trong `system_v2/user_stories/US-0x.md`;
- Cấu hình dữ liệu gốc trong mục 4 và 6.2 (`stconf`, `stclosed`, các tài khoản `orga@st.test`, `reviewer@st.test`, `reviewer.speaker@st.test`, `reviewer.track@st.test`, `speaker@st.test`, đề xuất `P1`–`P8`).

## Yêu cầu đầu ra

1. Lập **bảng quyết định** (mục 5.4 giáo trình) cho các tổ hợp điều kiện nghiệp vụ của story; mỗi cột quy tắc ánh xạ tới một mã ca kiểm thử hoặc ghi rõ lý do không tạo ca vào `system_v2/bang_quyet_dinh.csv`.
2. Với mỗi kịch bản (`S1`–`S9` của US-02…), sinh ca kiểm thử độc lập theo đúng bảng 7 cột:
   `Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh`
   - Mã ca: `US0x-TCyy` (ví dụ `US02-TC01`).
   - Tên ảnh mỗi bước `k`: `minh_chung/US0x-TCyy/kk_<mo-ta>.png`.
   - Nếu ca cần trạng thái khác dữ liệu gốc, ghi rõ tên hàm precondition (`tien_dieu_kien.py`) ở bước `00` kèm ảnh `00_precondition.png`.
   - Giao diện pretalx chạy tiếng Anh mặc định, nên EO ghi đúng thông điệp/nhãn tiếng Anh quan sát được.
   - Không điền `RO`/`Result` trước khi chạy; để `Chưa chạy`.
3. Tạo/cập nhật:
   - `system_v2/bo_test_he_thong.md`
   - `system_v2/bo_test_he_thong.csv`
   - `system_v2/bang_quyet_dinh.csv`
   - `system_v2/ma_tran_truy_vet.csv` (ánh xạ `AC/BR → kịch bản → ca → hàm test` bảo đảm đủ tiêu chí T1–T4, T6).

---

# Prompt thiết kế ca hệ thống — US-04

## Phạm vi hiện tại

Chỉ thiết kế US-04 theo [user story đã duyệt](./user_stories/US-04.md) và phạm vi
trong [kế hoạch](./KE_HOACH_KIEM_THU_HE_THONG.md). Các US khác chưa có baseline,
không tự thêm ca cho chúng.

## Yêu cầu thiết kế

1. Mỗi ca chỉ kiểm một kịch bản và có mã `US04-TCxx`.
2. Dùng AC/BR đã duyệt; không đổi expected outcome để khớp code. Hành vi chỉ quan
   sát trên instance cần giữ nhãn `[từ mã/quan sát]` cho tới khi baseline chốt.
3. Trước mỗi ca, khôi phục seed; dùng precondition có tên nếu cần trạng thái khác.
   Không phụ thuộc thứ tự chạy ca.
4. Mỗi bước ghi vai trò, thao tác, dữ liệu vào, EO quan sát được và ảnh. Đánh dấu
   bước setup là `00`; không đưa thao tác ORM/precondition thành thao tác người dùng.
5. Bao phủ R1–R5 trong `bang_quyet_dinh.csv`, mọi AC/BR trong
   `ma_tran_truy_vet.csv`, và các kịch bản S1–S5 của US-04.
6. Kiểm tra WIP, release v1/v2, changelog, trạng thái confirmed/accepted, slot,
   công khai sự kiện và công tắc Show schedule publicly.
7. Tách các biến thể URL của S5 thành ca riêng để mỗi lần chạy có một URL và một
   kết quả quan sát được.
8. Sinh bảng CSV ở bước, không điền RO/Result/Phân tích trước khi chạy. Mã case
   CSV phải trùng với pytest/JUnit và mã ảnh.
9. Không dùng CSS selector nội bộ; ưu tiên nhãn/role hiển thị. Giao diện sử dụng
   tiếng Anh theo cấu hình chạy.

## Hiện trạng S2

Đã thiết kế 7 ca / 21 bước trong `bo_test_he_thong.csv`. Đây là phần US-04 của
bảng tổng; các story còn lại và hành trình HT-01 sẽ được bổ sung khi có baseline.
