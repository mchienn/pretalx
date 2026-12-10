# Thứ tự tích hợp từ trên xuống — C3

Gốc: `mail.domain.smtp`. Theo chiều rộng; sau mỗi bước chạy lại các ca của những bước trước.

| Bước | Module chuyển thành thật | Module Cx còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |
|---:|---|---|---|---|
| 0 | `mail.domain.smtp` | `common.exceptions`, `mail.domain.render`, `mail.smtp`, `common.ssrf`, `common.templatetags.rich_text`, `common.text.formatting`, `mail.domain.context`, `mail.models` | Không — kiểm tra root với stub | Driver theo interface |
| 1 | `common.exceptions` | `mail.domain.render`, `mail.smtp`, `common.ssrf`, `common.templatetags.rich_text`, `common.text.formatting`, `mail.domain.context`, `mail.models` | deliver_persisted → SendMailException (L260) | IU-018 deliver_persisted |
| 2 | `mail.domain.render` | `mail.smtp`, `common.ssrf`, `common.templatetags.rich_text`, `common.text.formatting`, `mail.domain.context`, `mail.models` | deliver_persisted → delivery_text (L268); deliver_persisted → delivery_html (L269) | IU-018 deliver_persisted |
| 3 | `mail.smtp` | `common.ssrf`, `common.templatetags.rich_text`, `common.text.formatting`, `mail.domain.context`, `mail.models` | mail_backend_for_event → CustomSMTPBackend (L47) | IU-019 mail_backend_for_event |
| 4 | `common.ssrf` | `common.templatetags.rich_text`, `common.text.formatting`, `mail.domain.context`, `mail.models` | create_connection → should_block_access (L36) | IU-021 create_connection |
| 5 | `common.templatetags.rich_text` | `common.text.formatting`, `mail.domain.context`, `mail.models` | render_to_mail → render_mail_body (L90); delivery_html_body → render_markdown_abslinks (L172) | IU-016 render_to_mail, IU-015 delivery_html_body |
| 6 | `common.text.formatting` | `mail.domain.context`, `mail.models` | render_to_mail → format_map (L88); render_to_mail → format_map (L89); render_to_mail → format_map (L91); render_to_mail → FormattedString (L98) | IU-016 render_to_mail |
| 7 | `mail.domain.context` | `mail.models` | render_to_mail → get_mail_context (L84) | IU-016 render_to_mail |
| 8 | `mail.models` | Không còn | render_to_mail → QueuedMail (L100); build_trusted_mail → QueuedMail (L110) | IU-016 render_to_mail, IU-013 build_trusted_mail |

## Stub config

Các alias nội bộ và cạnh ngược được sinh trong [`stubs_C3.py`](./stubs_C3.py) từ cây/call-site I1.
Module nền dùng thật; module ngoài cụm không nền được stub tại alias mà ca I6 đi qua.

## Driver và hồi quy

Driver gọi hàm public chứa từng chỗ nối. Từ bước kế tiếp, chạy lại các ca đã có rồi mới đánh giá ca mới.
Ảnh trạng thái lắp từng bước: `cum_C3_buoc_<k>.svg`.

## Nguồn sinh

Sinh bởi `tools/integration_v2/build_cluster_dossiers.py` từ `cum_tich_hop.csv`, `loi_goi_cho_noi.csv`, `summary.json` và `danh_sach_don_vi.csv`.
