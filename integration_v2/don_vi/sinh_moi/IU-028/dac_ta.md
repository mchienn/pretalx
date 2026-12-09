### IU-028 `is_reviewer`
`person/rules.py:15-25` · hàm (predicate của `rules`) · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user` | tham số | `User`, `AnonymousUser` hoặc `None` | |
| `obj` | tham số | đối tượng có/không có thuộc tính `event`, hoặc `None` | |
| kết quả `user_reviewer_teams_in_event(user, event)` | hàm phụ thuộc (stub) | list | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `user` rỗng/`None`, hoặc ẩn danh, hoặc `obj` rỗng, hoặc `obj` không có `event` (hoặc `event` rỗng) | `False`, không gọi `user_reviewer_teams_in_event` |
| Ngược lại | `bool(user_reviewer_teams_in_event(user, obj.event))`: `True` khi có ít nhất 1 đội reviewer |
