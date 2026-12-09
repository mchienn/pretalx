### IU-002 `actions_by`
`common/domain/queries/log.py:48-53` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `person` | tham số | `User` hoặc `None` | người dùng cần lấy nhật ký hành động |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả QuerySet `ActivityLog.objects.filter(person=person).select_related("event").prefetch_related("person__profile_picture", generic_event_prefetch())`; không truy vấn CSDL khi chỉ dựng QuerySet |
