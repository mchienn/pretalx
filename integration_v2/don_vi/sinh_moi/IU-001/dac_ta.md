### IU-001 `RecoverView.form_valid`
`cfp/views/auth.py:126-134` · phương thức · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `form.cleaned_data["password"]` | tham số `form` | str | mật khẩu mới đã qua kiểm tra của form |
| `self.kwargs["token"]` | thuộc tính view (URL) | str hoặc không có | token khôi phục; có thể thiếu → `None` |
| `self.request.event.slug` | thuộc tính view | str | slug sự kiện, dùng dựng URL đăng nhập |
| kết quả `change_password_after_reset(token, password)` | hàm phụ thuộc (stub) | bool | `True` (đổi được) / `False` (token sai/hết hạn) |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `change_password_after_reset` trả `True` | Thêm thông báo thành công `phrases.cfp.auth_reset_success` vào `messages`; trả `HttpResponseRedirect` tới `reverse("cfp:event.login", kwargs={"event": slug})` |
| `change_password_after_reset` trả `False` | Trả kết quả của `self.token_invalid()`; không thêm thông báo thành công |
| Luôn | Gọi `change_password_after_reset` đúng 1 lần với `(self.kwargs.get("token"), form.cleaned_data["password"])` |
