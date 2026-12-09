### IU-032 `count_missing_answers`
`submission/domain/queries/question.py:185-208` · hàm · V(G) 4

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `question.answers.all()` | tham số `question` | QuerySet | số câu trả lời 0..n |
| `question.target` | tham số `question` | `QuestionTarget` | `SUBMISSION`, `SPEAKER`, `REVIEWER` |
| `question.event` | tham số `question` | `Event` | |
| `filter_speakers` | tham số keyword | QuerySet hoặc `None` | |
| `filter_talks` | tham số keyword | QuerySet hoặc `None` | |
| `submitters_for_event` | hàm phụ thuộc (stub) | QuerySet | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Có `filter_speakers` hoặc `filter_talks` khác rỗng | Chỉ đếm câu trả lời của speaker/đề xuất trong bộ lọc |
| `target == SUBMISSION` | `max(số đề xuất - số câu trả lời, 0)`; số đề xuất lấy từ `filter_talks`, nếu rỗng thì toàn bộ đề xuất của sự kiện |
| `target == SPEAKER` | `max(số speaker - số câu trả lời, 0)`; số speaker lấy từ `filter_speakers`, nếu rỗng thì `submitters_for_event(event, include_bare=True)` |
| `target` khác (REVIEWER) | `0` |
| Số câu trả lời lớn hơn số đối tượng | `0` (không âm) |
