### IU-020 `CustomSMTPBackend.__init__`
`mail/smtp.py:94-97` · hàm khởi tạo (__init__) · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `**kwargs` | tham số keyword | các tham số của `EmailBackend` | `host`, `port`, `username`, `password`, `use_tls`, `use_ssl`, `timeout`, … |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Gọi `EmailBackend.__init__(alias="event", **kwargs)`: đối tượng có `alias == "event"` và các thuộc tính `host`, `port`, `username`, `password`, `use_tls`, `use_ssl`, `timeout` đúng như truyền vào; chưa mở kết nối |
| Truyền đồng thời `use_tls=True` và `use_ssl=True` | Ném `InvalidMailer` (lớp con của `ImproperlyConfigured`; ràng buộc của `EmailBackend` lớp cha trong Django 6.1) |
