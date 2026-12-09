# Response thiết kế test tích hợp — C4 (I6)

## Sản phẩm

- Driver: `kiemthu_tests/Integration_v2/test_C4_submission_domain_queries_question.py`.
- Ma trận ca: `bo_test_tich_hop.md` và `bo_test_tich_hop.csv`.
- Candidate L từ I3 được liệt kê trong `reaching_cases.csv`; ca L kế thừa hành vi/đầu ra của V2-041, IU-033, IU-032 và IU-022, rồi chạy với các module đích thật theo đúng bước lắp.
- Sáu bước lắp được parameterize; các ca từ bước trước chạy lại ở mỗi bước tiếp theo.
- Tổng cộng 31 lượt chạy: 12 ca reviewer, 6 ca non-reviewer, 4 ca cho mỗi nhánh scope, 4 ca đếm câu trả lời thiếu và 1 ca truy vấn email.

## Phạm vi giao diện

- `questions_for_user`: nhánh reviewer, nhánh buộc ẩn tên và user không thuộc reviewer team.
- `question_scope_speakers`: scope mặc định có speaker ORGA độc lập, và scope giới hạn theo submission được chọn.
- `count_missing_answers`: số speaker trong scope chưa trả lời câu hỏi.
- `speaker_by_email`: ưu tiên profile gắn với submission khi email trùng.
- Team rules và truy vấn `SpeakerRole` được chạy thật từ bước lắp module tương ứng; không gọi dịch vụ ngoài.

Chi tiết điều kiện, input và EO từng nhóm ca nằm trong `bo_test_tich_hop.md`; RO/Result được điền từ kết quả I7.
