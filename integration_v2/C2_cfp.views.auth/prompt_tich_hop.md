# Prompt thiết kế test tích hợp — C2

Chỉ sử dụng kế hoạch mục 6–7, đặc tả giao diện, hồ sơ unit, cây và stub config trong thư mục cụm.
Với mỗi call-site trong `cay.txt`, tạo nhóm L/G-TS/G-KQ/G-HU phù hợp; driver gọi đúng hàm public chứa lời gọi.
Ở bước k, gỡ stub chỉ khi target đã lắp thật. Từ bước 1, ghi các ca hồi quy được chạy lại.
EO lấy từ đặc tả; không ghi RO/Result trước khi pytest thực thi. Mỗi ca gồm ID, cụm, bước, call-site/dòng, nhóm, precondition, input, EO, RO, Result, Phân tích.
Mỗi call-site cần ít nhất một ca G và coverage context ở bước target đã lắp thật.
Không sửa mã pretalx; ghi lỗi giao diện theo đúng hành vi thực tế.
