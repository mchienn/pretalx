### IU-019 `mail_backend_for_event`
`mail/domain/smtp.py:39-57` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `event.mail_settings` | tham số `event` | mapping | `smtp_use_custom` (bool), `smtp_host`, `smtp_port`, `smtp_username`, `smtp_password`, `smtp_use_tls`, `smtp_use_ssl` |
| `force_custom` | tham số | bool | mặc định `False` |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `smtp_use_custom` hoặc `force_custom` | Trả `CustomSMTPBackend(timeout=…, host, port, username, password, use_tls, use_ssl)` lấy từ `mail_settings` |
| `force_custom=True` | `timeout = 10` |
| `force_custom=False`, `smtp_use_custom=True` | `timeout = 600` |
| Cả hai đều sai | Trả backend toàn cục `mailers.default` |
