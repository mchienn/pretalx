# Thứ tự tích hợp từ trên xuống — C2

Gốc: `cfp.views.auth`. Theo chiều rộng; sau mỗi bước chạy lại các ca của những bước trước.

| Bước | Module chuyển thành thật | Module Cx còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |
|---:|---|---|---|---|
| 0 | `cfp.views.auth` | `common.views.redirect`, `person.domain.user`, `common.domain.queries.log`, `common.exceptions`, `common.views.helpers`, `mail.domain.send`, `person.signals` | Không — kiểm tra root với stub | Driver theo interface |
| 1 | `common.views.redirect` | `person.domain.user`, `common.domain.queries.log`, `common.exceptions`, `common.views.helpers`, `mail.domain.send`, `person.signals` | VerifyView.get_success_url → build_login_redirect_url (L51) | V2-227 VerifyView.get_success_url |
| 2 | `person.domain.user` | `common.domain.queries.log`, `common.exceptions`, `common.views.helpers`, `mail.domain.send`, `person.signals` | RecoverView.form_valid → change_password_after_reset (L127) | IU-001 RecoverView.form_valid |
| 3 | `common.domain.queries.log` | `common.exceptions`, `common.views.helpers`, `mail.domain.send`, `person.signals` | shred_user → actions_by (L123) | IU-027 shred_user |
| 4 | `common.exceptions` | `common.views.helpers`, `mail.domain.send`, `person.signals` | shred_user → UserDeletionError (L119) | IU-027 shred_user |
| 5 | `common.views.helpers` | `mail.domain.send`, `person.signals` | get_login_redirect → is_htmx (L99); get_login_redirect → get_htmx_current_url (L100); get_login_redirect → htmx_redirect (L112) | IU-009 get_login_redirect |
| 6 | `mail.domain.send` | `person.signals` | reset_password → send_system_mail (L161); change_password → send_system_mail (L186) | IU-026 reset_password, IU-023 change_password |
| 7 | `person.signals` | Không còn | deactivate_user → delete_user.send (L101); shred_user → delete_user.send (L130) | IU-025 deactivate_user, IU-027 shred_user |

## Stub config

Các alias nội bộ và cạnh ngược được sinh trong [`stubs_C2.py`](./stubs_C2.py) từ cây/call-site I1.
Module nền dùng thật; module ngoài cụm không nền được stub tại alias mà ca I6 đi qua.

## Driver và hồi quy

Driver gọi hàm public chứa từng chỗ nối. Từ bước kế tiếp, chạy lại các ca đã có rồi mới đánh giá ca mới.
Ảnh trạng thái lắp từng bước: `cum_C2_buoc_<k>.svg`.

## Nguồn sinh

Sinh bởi `tools/integration_v2/build_cluster_dossiers.py` từ `cum_tich_hop.csv`, `loi_goi_cho_noi.csv`, `summary.json` và `danh_sach_don_vi.csv`.
