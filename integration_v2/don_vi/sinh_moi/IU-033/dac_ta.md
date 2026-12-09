### IU-033 `question_scope_speakers`
`submission/domain/queries/question.py:111-115` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `event` | tham số | `Event` | |
| `submissions` | tham số | QuerySet/iterable hoặc `None` | |
| `submitters_for_event` | hàm phụ thuộc (stub) | QuerySet | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `submissions is None` | Trả `submitters_for_event(event, include_bare=True)` |
| `submissions` khác `None` (kể cả rỗng) | Trả `submitters_for_event(event).filter(submissions__in=submissions).distinct()` |
