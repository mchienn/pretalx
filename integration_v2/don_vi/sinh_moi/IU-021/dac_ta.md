### IU-021 `create_connection`
`mail/smtp.py:19-68` · hàm · V(G) 10

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `address` | tham số | tuple `(host, port)` | |
| `timeout` | tham số | số hoặc sentinel `socket._GLOBAL_DEFAULT_TIMEOUT` | |
| `source_address` | tham số | tuple hoặc `None` | |
| `all_errors` | tham số keyword | bool | mặc định `False` |
| kết quả `socket.getaddrinfo(host, port, 0, SOCK_STREAM)` | thư viện (stub) | danh sách 0..n bộ `(af, socktype, proto, canonname, sa)` | |
| kết quả `should_block_access(sa)` | hàm phụ thuộc (stub) | `(bool, msg)` | |
| `socket.socket(...)` và `sock.connect(sa)` | thư viện (stub) | | `connect` có thể ném `OSError` |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Địa chỉ phân giải được bị chặn (`should_block_access` trả `True`) | Ném `OSError(msg)` ngay, không tạo socket cho địa chỉ đó |
| Kết nối thành công tới một địa chỉ | Trả socket đó |
| `timeout` khác sentinel | Gọi `sock.settimeout(timeout)` |
| `source_address` khác rỗng | Gọi `sock.bind(source_address)` |
| Kết nối một địa chỉ thất bại | Đóng socket, thử địa chỉ kế tiếp |
| Mọi địa chỉ thất bại, `all_errors=False` | Ném lại `OSError` của lần thử cuối |
| Mọi địa chỉ thất bại, `all_errors=True` | Ném `ExceptionGroup("create_connection failed", [tất cả lỗi])` |
| `getaddrinfo` trả danh sách rỗng | Ném `OSError("getaddrinfo returns an empty list")` |
