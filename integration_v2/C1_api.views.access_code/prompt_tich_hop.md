# Prompt chuẩn bị bảng test tích hợp cho C1

Bạn là kỹ sư kiểm thử tích hợp. Chỉ dùng đặc tả, test đơn vị, cây và thứ tự lắp
trong hồ sơ C1. Không sửa mã pretalx.

## Đầu vào cần đọc

- Kế hoạch: `integration_v2/KE_HOACH_KIEM_THU_TICH_HOP.md`, mục 6–7.
- Cây và thứ tự: `cay.txt`, `thu_tu_lap.md`, `stubs_C1.py`.
- Đặc tả giao diện ở `dac_ta_giao_dien.md` khi đã có.
- Hồ sơ các unit ở `integration_v2/don_vi/` và test đơn vị tại
  `kiemthu_tests/Integration_v2/don_vi/`.

## Yêu cầu

1. Tạo ca cho từng lời gọi C1 trong `cay.txt`; phân loại L, G-TS, G-KQ, G-HU.
2. Driver gọi hàm public chứa lời gọi đang kiểm tra. Không giả định mọi lời gọi
   trong cây đều đi tới được từ `perform_destroy`: `redeem_access_code` và
   `send_access_code` cần driver riêng.
3. Ở mỗi bước chỉ gỡ stub của module vừa được lắp. Stub alias trong module gọi,
   theo `stubs_C1.py`; giữ module ngoài C1 là stub và module nền dùng thật.
4. Từ bước 1 trở đi, ghi rõ các ca của bước trước sẽ chạy lại.
5. EO lấy từ đặc tả. RO/Result để “Chưa chạy” cho tới khi chạy được; không bịa
   kết quả Pass/Fail.
6. Mỗi ca phải có ID `C1-B<step>-<group>-<nn>` và các cột:
   Cụm / Bước / Chỗ nối (tên hàm và dòng) / Nhóm / Precondition / Input / EO /
   RO / Result.
7. Với mỗi bước, gắn ảnh `cum_C1_buoc_<step>.svg` làm bằng chứng trạng thái lắp.

## Chỗ nối cần phủ

- `perform_destroy → can_delete_access_code` (L52)
- `redeem_access_code → SubmissionError` (L32)
- `send_access_code → speaker_by_email` (L63)
- `send_access_code → build_trusted_mail` (L64)
- `send_access_code → save_draft` (L71)
- `send_access_code → send_draft` (L72)

Mỗi chỗ nối cần ít nhất một ca G; mỗi loại kết quả thực tế có thể nhận phải được
kiểm tra. Ghi lý do nếu một loại kết quả không thể xảy ra.
