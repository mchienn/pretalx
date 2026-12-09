### IU-009 `get_login_redirect`
`common/views/redirect.py:92-113` · hàm · V(G) 3

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `request.GET` | tham số `request` | QueryDict | có thể chứa `next` và các tham số khác |
| `request.path` | tham số `request` | str | bắt đầu bằng `/orga` hoặc không |
| `request.event` | tham số `request` | `Event` hoặc không có thuộc tính | |
| kết quả `is_htmx(request)` | hàm phụ thuộc (stub) | bool | |
| kết quả `get_htmx_current_url(request)` | hàm phụ thuộc (stub) | str hoặc `None` | |
| kết quả `build_login_redirect_url(...)` | hàm phụ thuộc (stub) | str | URL đăng nhập |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Không phải htmx | Trả `redirect(login_url)` (HTTP 302 tới URL đăng nhập) |
| Là htmx | Trả `htmx_redirect(login_url)` (HTTP 286, header `HX-Redirect`) |
| `next` có trong GET và khác rỗng | `next_url` = giá trị `next`; ngược lại `request.path` |
| Các tham số GET còn lại | Truyền vào `extra_params` (đã `urlencode`) |
| Là htmx và có URL hiện tại hợp lệ | `next_url` = URL hiện tại, `extra_params = ""` |
| Luôn | `build_login_redirect_url(event, next_url, orga=path.startswith("/orga"), absolute=True, extra_params=…)` |
