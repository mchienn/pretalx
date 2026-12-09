### IU-010 `user_reviewer_teams_in_event`
`event/domain/queries/team.py:75-82` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user.cached_teams` | tham số `user` | danh sách `Team` | 0..n đội |
| mỗi `team.is_reviewer` | thuộc tính đội | bool | |
| mỗi `team.organiser_id` | thuộc tính đội | int | trùng hoặc khác `event.organiser_id` |
| mỗi `team.all_events` | thuộc tính đội | bool | |
| mỗi `team.limit_event_pks` | thuộc tính đội | tập/danh sách int | có hoặc không chứa `event.pk` |
| `event.organiser_id`, `event.pk` | tham số `event` | int | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Danh sách (giữ thứ tự) các đội thoả cả ba: `is_reviewer`, cùng `organiser_id` với sự kiện, và (`all_events` hoặc `event.pk in limit_event_pks`) |
| Không đội nào thoả / không có đội | `[]` |
