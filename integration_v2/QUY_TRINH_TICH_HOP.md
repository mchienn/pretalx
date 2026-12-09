# Quy trình và tổng hợp kiểm thử tích hợp

Tài liệu này tổng hợp phạm vi đã chạy; trạng thái không được suy rộng sang cụm chưa có minh chứng.

## Trạng thái cụm

| Cụm | Trạng thái | Test | Chỗ nối |
|---|---|---:|---:|
| C1 | PASS | 43/43 pass | 6/6 |
| C2 | Chưa có kết quả I4–I8 | — | — |
| C3 | Chưa có kết quả I4–I8 | — | — |
| C4 | Chưa có kết quả I4–I8 | — | — |

Cụm đã tổng hợp: C1. Cụm còn lại: C2, C3, C4.

## Quy trình thực hiện

1. I1 dựng đồ thị import và lời gọi trong thân hàm; I2 vẽ đồ thị tổng thể và ảnh cụm.
2. I3 lập bằng chứng unit cho mọi hàm hai đầu chỗ nối; không dùng test có sẵn của pretalx làm bộ test dự án.
3. I4 xác định thứ tự lắp từ trên xuống, cấu hình stub theo bước và lưu sơ đồ từng bước.
4. I5 đặc tả tham số, kết quả, ngoại lệ và hiệu ứng phụ tại mỗi chỗ nối.
5. I6 thiết kế nhóm L/G-TS/G-KQ/G-HU; sau mỗi bước lắp, chạy lại ca hồi quy của bước trước.
6. I7 chạy pytest với coverage context theo test; lưu JUnit, log và đo từng dòng call-site.
7. I8 đối chiếu CSV với JUnit, kiểm tra call-site, ảnh bước lắp và trạng thái stub; tạo result.json và bảng tổng hợp.

## C1 — kết quả và giới hạn

- C1 có 43/43 ca pass; sáu call-site đều có context ở bước module đích đã lắp thật.
- Ca `recipient=''` pass khi xác nhận `send_draft` ném RuntimeError do nhận mail chưa lưu. Đây là hành vi được ghi nhận, không sửa mã nguồn pretalx.
- `QueuedMail`, Celery task và helper truy vấn ngoài cụm được stub; không phát email hoặc truy cập broker thật.
- Coverage 41% là tổng theo toàn bộ bảy tệp module, không phải tiêu chí phủ giao diện. C1 đạt 6/6 call-site bằng coverage context.
- Không có lỗi tích hợp mới; ngoại lệ RuntimeError là EO của ca giao diện đã thiết kế và được ghi nhận.

Chi tiết có trong `integration_v2/C1_api.views.access_code/result.json`, `phu_cho_noi.json` và `bao_cao_tong_hop.csv`.
