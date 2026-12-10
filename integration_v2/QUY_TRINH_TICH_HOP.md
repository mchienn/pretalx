# Quy trình và tổng hợp kiểm thử tích hợp

Tài liệu này tổng hợp phạm vi đã chạy; trạng thái không được suy rộng sang cụm chưa có minh chứng.

## Trạng thái cụm

| Cụm | Trạng thái | Test | Chỗ nối |
|---|---|---:|---:|
| C1 | FAIL | 41/43 pass | 6/6 |
| C2 | FAIL | 86/87 pass | 11/11 |
| C3 | PASS | 97/97 pass | 14/14 |
| C4 | PASS | 31/31 pass | 8/8 |

Cụm đã tổng hợp: C1, C2, C3, C4. Cụm còn lại: không có.

## Quy trình thực hiện

1. I1 dựng đồ thị import và lời gọi trong thân hàm; I2 vẽ đồ thị tổng thể và ảnh cụm.
2. I3 lập bằng chứng unit cho mọi hàm hai đầu chỗ nối; không dùng test có sẵn của pretalx làm bộ test dự án.
3. I4 xác định thứ tự lắp từ trên xuống, cấu hình stub theo bước và lưu sơ đồ từng bước.
4. I5 đặc tả tham số, kết quả, ngoại lệ và hiệu ứng phụ tại mỗi chỗ nối.
5. I6 thiết kế nhóm L/G-TS/G-KQ/G-HU; sau mỗi bước lắp, chạy lại ca hồi quy của bước trước.
6. I7 chạy pytest với coverage context theo test; lưu JUnit, log và đo từng dòng call-site.
7. I8 đối chiếu CSV với JUnit, kiểm tra call-site, ảnh bước lắp và trạng thái stub; tạo result.json và bảng tổng hợp.

## Kết quả và giới hạn

- C1: 41/43 ca pass, 2 ca fail; phủ 6/6 call-site.
- C1 có ca fail; xem cột Phân tích trong CSV và chi tiết JUnit. Trạng thái báo cáo phản ánh kết quả chạy, không sửa mã sản phẩm.
- C2: 86/87 ca pass, 1 ca fail; phủ 11/11 call-site.
- C2 có ca fail; xem cột Phân tích trong CSV và chi tiết JUnit. Trạng thái báo cáo phản ánh kết quả chạy, không sửa mã sản phẩm.
- C3: 97/97 ca pass, 0 ca fail; phủ 14/14 call-site.
- C4: 31/31 ca pass, 0 ca fail; phủ 8/8 call-site.
- Stub chỉ dùng cho module ngoài cụm và tác vụ có side effect; helper thuộc module đã lắp thật được chạy thật.
- Coverage dòng/nhánh của nhiều module không thay thế tiêu chí phủ call-site bằng coverage context.

Mỗi cụm có `result.json`, `phu_cho_noi.json`, bảng ca và minh chứng JUnit/log trong thư mục hồ sơ `integration_v2/Cx_*`; bảng CSV tổng hợp nằm tại `integration_v2/bao_cao_tong_hop.csv`.
