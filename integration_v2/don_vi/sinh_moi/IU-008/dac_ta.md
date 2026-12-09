### IU-008 `build_login_redirect_url`
`common/views/redirect.py:76-89` · hàm · V(G) 4

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `event` | tham số | `Event` hoặc `None` | có `urls.login` / `orga_urls.login` (UrlString có `.full()`) |
| `return_path` | tham số | str | đường dẫn cần quay lại sau khi đăng nhập |
| `fragment` | tham số keyword | str hoặc `None` | phần `#fragment`; rỗng/None → không thêm |
| `orga` | tham số keyword | bool | `True` → dùng trang đăng nhập orga của sự kiện |
| `absolute` | tham số keyword | bool | `True` → URL đăng nhập tuyệt đối (`url.full()`) |
| `extra_params` | tham số keyword | str | chuỗi query đã mã hoá; rỗng → không thêm |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `event is None` | URL đăng nhập là `reverse("orga:login")` (`/orga/login/`) |
| `event` có, `orga=False` | Dùng `event.urls.login` |
| `event` có, `orga=True` | Dùng `event.orga_urls.login` |
| `event` có, `absolute=True` | Dùng `url.full()`; ngược lại `str(url)` |
| `fragment` khác rỗng | `return_path` thành `"{return_path}#{fragment}"` trước khi mã hoá |
| Luôn | Kết quả `"{login_url}?next={quote(return_path)}"` |
| `extra_params` khác rỗng | Nối thêm `"&{extra_params}"` |
