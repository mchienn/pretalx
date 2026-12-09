### IU-027 `shred_user`
`person/domain/user.py:104-131` · hàm · V(G) 3

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user` | tham số | `User` | có `email`, `teams`, `logged_actions()`, `delete_files()`, `delete()` |
| tồn tại đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất của người dùng | CSDL (stub) | 4 giá trị bool | |
| `actions_by(user)` | hàm phụ thuộc (stub) | QuerySet | |
| câu trả lời review của người dùng | CSDL (stub) | 0..n | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Có ít nhất một trong: đề xuất, đội, câu trả lời speaker, câu trả lời đề xuất | Ném `UserDeletionError("Cannot delete user <email> …")`, không xoá gì |
| Không có cả bốn | Xoá nhật ký của người dùng; `actions_by(user).update(person=None)`; xoá tệp; xoá từng câu trả lời review (`skip_log=True`); xoá feedback; phát tín hiệu `delete_user(user=user, db_delete=True)`; `user.delete()` |
