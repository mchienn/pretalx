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
