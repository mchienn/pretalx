### IU-022 `speaker_by_email`
`person/domain/queries/profile.py:16-29` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `event` | tham số | `Event` | |
| `email` | tham số | str | so khớp không phân biệt hoa thường với `effective_email` |
| kết quả `submitters_for_event(event, include_bare=True)` | hàm phụ thuộc (stub) | QuerySet `SpeakerProfile` | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Có hồ sơ khớp email | Trả hồ sơ đầu tiên theo thứ tự `-has_submissions, pk` (ưu tiên hồ sơ có đề xuất); gán `profile.event = event` |
| Không có hồ sơ khớp | Trả `None` |
| Luôn | Lọc `effective_email__iexact=email`, chú thích `has_submissions = Exists(SpeakerRole …)` |
