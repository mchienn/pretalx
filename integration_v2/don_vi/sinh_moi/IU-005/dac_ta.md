### IU-005 `format_map`
`common/text/formatting.py:155-172` · hàm · V(G) 5

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `template` | tham số | `str`, `FormattedString` hoặc đối tượng bất kỳ | chuỗi mẫu có `{placeholder}`; đối tượng không phải str được ép `str()`; `FormattedString` bị từ chối |
| `context` | tham số | mapping (dict) hoặc `SafeFormatter` | giá trị thay cho placeholder |
| `raise_on_missing` | tham số | bool | mặc định `True` |
| `mode` | tham số | int | `MODE_PLAIN` (mặc định) hoặc `MODE_HTML` |
| `formatter` | tham số | lớp formatter | mặc định `SafeFormatter` |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `template` là `FormattedString` | Ném `SuspiciousOperation("A FormattedString cannot be formatted a second time.")` |
| `context` là `SafeFormatter` và `formatter` khác `SafeFormatter` | Ném `TypeError("Incorrect formatter. …")` |
| `context` là `SafeFormatter`, `formatter` mặc định | Trả `FormattedString(context.for_output(raise_on_missing=…, mode=…).format(template))` |
| `context` là mapping | Trả `FormattedString(formatter(context, raise_on_missing, mode=mode).format(template))` |
| `template` không phải str (vd số `5`) | Được ép `str(template)` trước khi format |
| Placeholder thiếu trong context, `raise_on_missing=True` | Ném `KeyError` (do formatter) |
