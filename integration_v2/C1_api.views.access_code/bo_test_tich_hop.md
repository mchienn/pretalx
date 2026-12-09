# Bộ ca kiểm thử tích hợp — C1 (I6)

**Trạng thái:** I6 thiết kế xong; I7 chạy 43 ca, trong đó 41 pass và 2 fail; phủ đủ 6/6 chỗ nối.
RO/Result từng ca thực tế nằm trong `bo_test_tich_hop.csv`.
**Driver:** `kiemthu_tests/Integration_v2/test_C1_api_views_access_code.py`.

## Quy tắc thực thi

- Tham số `step` lặp ca ở từng trạng thái lắp. Ca đã có ở bước k chạy lại ở mọi
  bước sau, nên kiểm tra hồi quy từ bước 0 đến bước 6.
- Các alias nội bộ chưa lắp được stub tại module gọi theo
  `stubs_C1.py`. Từ bước 3, 4, 5, 6 lần lượt gọi thật `save_draft`,
  `build_trusted_mail`, `send_draft`, `speaker_by_email`.
- Hai driver `redeem_access_code` và `send_access_code` gọi trực tiếp hàm public;
  không giả định chúng đi qua API root.
- API delete và redeem dùng database test cùng model thật. Mail model và Celery
  task nằm ngoài C1 nên được thay bằng đối tượng giả; task dispatch được stub để
  không gửi thư hoặc truy cập broker thật.
- Mọi ca gắn với bước có ảnh `cum_C1_buoc_<k>.svg` theo thứ tự lắp. Ảnh áp dụng
  cho toàn bộ ca của bước đó, không lặp lại trong từng dòng bảng.

## Ma trận ca

| ID mẫu | Bước chạy | Chỗ nối | Nhóm | Precondition / Input | EO | RO / Result |
|---|---|---|---|---|---|---|
| `C1-Bk-L-01` | 0–6 | `perform_destroy → can_delete_access_code` | L, G-TS | Access code chưa có submission | Hàm kiểm tra cho phép; gọi `super().perform_destroy(instance)` | Pass; xem CSV |
| `C1-Bk-G-KQ-01` | 0–6 | `perform_destroy → can_delete_access_code` | G-KQ | Access code đã được gắn với submission | Ném DRF `ValidationError`; không gọi xóa | Pass; xem CSV |
| `C1-Bk-G-HU-01` | 2–6 | `redeem_access_code → SubmissionError` | L, G-HU | Access code còn lượt | Trả `None`; CSDL tăng `redeemed` đúng 1 | Pass; xem CSV |
| `C1-Bk-G-KQ-02` | 2–6 | `redeem_access_code → SubmissionError` | G-KQ | Bản ghi access code đã bị xóa trước khi redeem | Ném `SubmissionError`; không tăng `redeemed` | Pass; xem CSV |
| `C1-Bk-G-KQ-03` | 2–6 | `redeem_access_code → SubmissionError` | G-KQ | `maximum_uses=1`, `redeemed=1` | Ném `SubmissionError`; giữ `redeemed=1` | Pass; xem CSV |
| `C1-Bk-G-TS-01` | 3–6 | `send_access_code → speaker_by_email` | L, G-TS | Không có speaker khớp; email người nhận bình thường | Truyền email vào mail; lưu draft; gửi; ghi log; trả `True` | Pass; xem CSV |
| `C1-Bk-G-TS-02` | 3–6 | `send_access_code → speaker_by_email` | L, G-TS | Có speaker khớp email | Mail có `to=None`; gắn speaker; tiếp tục gửi | Pass; xem CSV |
| `C1-Bk-G-KQ-04` | 3–4 | `send_access_code → send_draft` | G-KQ | Stub kết quả gửi giữ mail ở DRAFT | Trả `False`; không ghi log access-code-send | Pass; xem CSV |
| `C1-Bk-G-KQ-05` | 5–6 | `send_access_code → send_draft` | G-KQ | Dispatch task ném `OSError` | Mail trở về DRAFT/được đánh dấu lỗi; caller trả `False`; không ghi log gửi thành công | Pass; xem CSV |
| `C1-Bk-G-KQ-06` | 5–6 | `save_draft → send_draft` | G-KQ | Không có speaker, `recipient=""`; queue không lưu mail | `send_access_code` trả `False`, không crash | Fail ở bước 5 và 6: `send_draft` ném `RuntimeError` vì caller vẫn gửi mail chưa lưu; xem cột Phân tích trong CSV |

## Test đơn vị làm nền cho nhóm L

- `V2-215`: `test_V2_215_SubmitterAccessCodeViewSet_perform_destroy.py` — hai
  phân hoạch cho phép/xuất lỗi khi xóa access code.
- `IU-030`: `test_IU_030_redeem_access_code.py` — redeem hợp lệ; không tìm thấy
  bản ghi; hết lượt sử dụng.
- `IU-031`: `test_IU_031_send_access_code.py` — không có profile, có profile,
  kết quả mail DRAFT và SENDING.

Driver C1 giữ lại các hợp đồng quan sát đó, đồng thời thay stub bằng từng module
thật theo thứ tự lắp. Các ca G bổ sung kiểm tra trạng thái CSDL, mail và lỗi trả về.

Trong bảng trên `k` nhận mọi bước ở cột “Bước chạy”. Mã test thực tế tạo từng ID
theo bước bằng pytest parameter ID; ca lỗi/đầu ra chỉ được ghi theo kết quả chạy I7.

## Ghi chú về phạm vi

- `build_trusted_mail` được kiểm qua đường chạy `send_access_code`: event, địa chỉ
  nhận, subject/text, locale; từ bước 4 xác nhận kiểu `SafeString` và đối tượng
  `QueuedMail` giả chưa lưu trước khi queue nhận nó.
- `save_draft` được gọi thật từ bước 3, kiểm tra `save(force_insert=True)` và quan
  hệ speaker; trường hợp không có người nhận ở ca `G-KQ-06` làm rõ kết quả `None`.
- Từ bước 6, `speaker_by_email` cùng `submitters_for_event` chạy thật trên ORM với
  `Event`/`SpeakerProfile` trong database test; helper truy vấn không bị stub.
- Không kiểm thử email tới hộp thư thật. Tác vụ Celery chỉ được ghi nhận bằng stub.
