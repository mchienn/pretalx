# Tổng hợp và xác minh — C4 (I8)

- `result.json`: **PASS**, 31/31 ca pass, 8/8 call-site có coverage context.
- `verify.json`: **PASS**, 8/8 kiểm tra nhất quán.
- Đã đối chiếu ID và kết quả CSV với JUnit; xác nhận mọi interface có ca G, ID hồi quy liên tục theo bước, đủ ảnh đồ thị, đủ I3 evidence và cấu hình stub đúng thứ tự.
- Bảng tổng hợp và `QUY_TRINH_TICH_HOP.md` đã được cập nhật bằng `tools/integration_v2/build_reports.py`.

Trạng thái tổng hợp hiện tại: C1 **FAIL** (41/43, hai ca fail đã có trong hồ sơ C1), C2/C3 chưa có kết quả I4–I8, C4 **PASS**. Kết quả của C4 không thay đổi trạng thái các cụm khác.
