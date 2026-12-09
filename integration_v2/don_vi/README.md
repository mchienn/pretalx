# Bước I3 — Chứng minh các đơn vị trên chỗ nối đã được kiểm thử đơn vị

Kế hoạch mục 5: mọi hàm nằm hai đầu một chỗ nối của 4 cụm phải có đủ bộ test đơn vị (đặc tả → hộp đen → C2). Không dùng bộ test có sẵn của pretalx.

## Tổ chức thư mục

| Đường dẫn | Nội dung |
|---|---|
| `danh_sach_don_vi.csv` | 42 đơn vị trên chỗ nối, cụm, vai trò (gọi / được gọi), lời gọi qua chỗ nối, nơi đặt hồ sơ và test |
| `khong_phai_don_vi.csv` | Các lời gọi qua chỗ nối mà đầu được gọi không phải hàm của pretalx (lớp không tự định nghĩa `__init__`, tín hiệu, ORM), kèm lý do |
| `sao_chep_tu_v2/V2-xxx/` | 9 đơn vị đã có trong 400 unit v2: chép nguyên hồ sơ (trừ `c2_html/`); `sao_chep.json` ghi nguồn, commit và SHA-256 từng tệp |
| `sinh_moi/IU-xxx/` | 33 đơn vị chưa có trong v2: hồ sơ mới theo đúng quy trình v2 |
| `minh_chung/` | junit và log của lần chạy (bước I3c) |
| `chung_minh_don_vi.csv` | Bảng tổng hợp kết quả của 42 đơn vị |
| `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/`, `bo_test_c2/` | Mã test. Tệp `test_V2_xxx_*` là bản chép từ v2, tệp `test_IU_xxx_*` là bản sinh mới |

Hồ sơ `sinh_moi/IU-xxx/` gồm: `source.py`, `cfg.txt`, `context.json`, `prompt_dac_ta.md` → `dac_ta.md` → `prompt_hop_den.md` (điền từ đặc tả) → test hộp đen; `prompt_hop_trang.md` + `cfg.txt` → test C2; `bo_test_hop_den.md/.csv`, `bo_test_c2.md/.csv` và `ket_qua.json` do script sinh từ mã test và kết quả chạy.

## Các bước và công cụ

| Bước | Công cụ | Sản phẩm |
|---|---|---|
| I3a | `tools/integration_v2/list_interface_units.py` | `danh_sach_don_vi.csv`, `khong_phai_don_vi.csv` |
| I3b | `tools/integration_v2/build_don_vi_dossiers.py` | `sao_chep_tu_v2/`; ở `sinh_moi/`: `source.py`, `cfg.txt`, `context.json`, 3 prompt |
| (AI) | Claude, theo 3 prompt mẫu của v2 | `dac_ta.md`; tệp `test_IU_xxx_*.py` của hai bộ |
| I3c | `tools/integration_v2/run_don_vi_tests.py` | `minh_chung/junit_*.xml`, log; dữ liệu coverage trong `.wb_cache/` |
| I3d | `tools/integration_v2/build_don_vi_reports.py` | `bo_test_*.md/.csv` của `sinh_moi/`, `ket_qua.json`, `chung_minh_don_vi.csv`, tệp này |

```powershell
.venv\Scripts\python.exe tools\integration_v2\list_interface_units.py
.venv\Scripts\python.exe tools\integration_v2\build_don_vi_dossiers.py
.venv\Scripts\python.exe tools\integration_v2\run_don_vi_tests.py
.venv\Scripts\python.exe tools\integration_v2\build_don_vi_reports.py
```

## Kết quả

- Hộp đen: 232 ca chạy, 232 Pass, 0 Fail.
- C2: 152/152 nhánh được phủ (15 đơn vị không có nhánh nào coverage.py đo được; với các đơn vị này ghi phủ câu lệnh).

| Đơn vị | Nguồn | Cụm | Vai trò | Hàm | Hộp đen (Pass/Tổng) | C2 (nhánh phủ/tổng) | Câu lệnh | Hồ sơ |
|---|---|---|---|---|---:|---:|---:|---|
| V2-033 | chép từ v2 | C1 | duoc_goi | `send_draft` | 6/6 | 12/12 | 22/25 | [sao_chep_tu_v2/V2-033/](sao_chep_tu_v2/V2-033/) |
| V2-041 | chép từ v2 | C4 | goi | `questions_for_user` | 6/6 | 12/12 | 16/16 | [sao_chep_tu_v2/V2-041/](sao_chep_tu_v2/V2-041/) |
| V2-076 | chép từ v2 | C3 | duoc_goi | `should_block_access` | 15/15 | 8/8 | 11/11 | [sao_chep_tu_v2/V2-076/](sao_chep_tu_v2/V2-076/) |
| V2-171 | chép từ v2 | C3 | duoc_goi | `delivery_text` | 10/10 | 4/4 | 7/7 | [sao_chep_tu_v2/V2-171/](sao_chep_tu_v2/V2-171/) |
| V2-215 | chép từ v2 | C1 | goi | `SubmitterAccessCodeViewSet.perform_destroy` | 2/2 | 2/2 | 3/3 | [sao_chep_tu_v2/V2-215/](sao_chep_tu_v2/V2-215/) |
| V2-227 | chép từ v2 | C2 | goi | `VerifyView.get_success_url` | 3/3 | 2/2 | 4/4 | [sao_chep_tu_v2/V2-227/](sao_chep_tu_v2/V2-227/) |
| V2-281 | chép từ v2 | C2 | duoc_goi | `get_htmx_current_url` | 5/5 | 2/2 | 5/5 | [sao_chep_tu_v2/V2-281/](sao_chep_tu_v2/V2-281/) |
| V2-311 | chép từ v2 | C4 | ca_hai | `can_view_speaker_names` | 6/6 | 2/2 | 5/5 | [sao_chep_tu_v2/V2-311/](sao_chep_tu_v2/V2-311/) |
| V2-359 | chép từ v2 | C4 | duoc_goi | `submitters_for_event` | 3/3 | 2/2 | 4/4 | [sao_chep_tu_v2/V2-359/](sao_chep_tu_v2/V2-359/) |
| IU-001 | sinh mới | C2 | goi | `RecoverView.form_valid` | 4/4 | không có nhánh | 3/3 | [sinh_moi/IU-001/](sinh_moi/IU-001/) |
| IU-002 | sinh mới | C2 | duoc_goi | `actions_by` | 2/2 | không có nhánh | 1/1 | [sinh_moi/IU-002/](sinh_moi/IU-002/) |
| IU-003 | sinh mới | C3 | duoc_goi | `render_mail_body` | 4/4 | không có nhánh | 1/1 | [sinh_moi/IU-003/](sinh_moi/IU-003/) |
| IU-004 | sinh mới | C3 | duoc_goi | `render_markdown_abslinks` | 5/5 | không có nhánh | 1/1 | [sinh_moi/IU-004/](sinh_moi/IU-004/) |
| IU-005 | sinh mới | C3 | duoc_goi | `format_map` | 9/9 | 8/8 | 10/10 | [sinh_moi/IU-005/](sinh_moi/IU-005/) |
| IU-006 | sinh mới | C2 | duoc_goi | `htmx_redirect` | 3/3 | không có nhánh | 3/3 | [sinh_moi/IU-006/](sinh_moi/IU-006/) |
| IU-007 | sinh mới | C2 | duoc_goi | `is_htmx` | 4/4 | không có nhánh | 1/1 | [sinh_moi/IU-007/](sinh_moi/IU-007/) |
| IU-008 | sinh mới | C2 | duoc_goi | `build_login_redirect_url` | 10/10 | 6/6 | 10/10 | [sinh_moi/IU-008/](sinh_moi/IU-008/) |
| IU-009 | sinh mới | C2 | goi | `get_login_redirect` | 8/8 | 4/4 | 10/10 | [sinh_moi/IU-009/](sinh_moi/IU-009/) |
| IU-010 | sinh mới | C4 | duoc_goi | `user_reviewer_teams_in_event` | 7/7 | không có nhánh | 1/1 | [sinh_moi/IU-010/](sinh_moi/IU-010/) |
| IU-011 | sinh mới | C3 | duoc_goi | `get_mail_context` | 12/12 | 14/14 | 21/21 | [sinh_moi/IU-011/](sinh_moi/IU-011/) |
| IU-012 | sinh mới | C1 | duoc_goi | `save_draft` | 8/8 | 16/16 | 19/19 | [sinh_moi/IU-012/](sinh_moi/IU-012/) |
| IU-013 | sinh mới | C1, C3 | ca_hai | `build_trusted_mail` | 5/5 | không có nhánh | 0/0 | [sinh_moi/IU-013/](sinh_moi/IU-013/) |
| IU-014 | sinh mới | C3 | duoc_goi | `delivery_html` | 5/5 | 4/4 | 8/8 | [sinh_moi/IU-014/](sinh_moi/IU-014/) |
| IU-015 | sinh mới | C3 | goi | `delivery_html_body` | 4/4 | không có nhánh | 2/2 | [sinh_moi/IU-015/](sinh_moi/IU-015/) |
| IU-016 | sinh mới | C3 | goi | `render_to_mail` | 7/7 | không có nhánh | 11/11 | [sinh_moi/IU-016/](sinh_moi/IU-016/) |
| IU-017 | sinh mới | C2 | duoc_goi | `send_system_mail` | 3/3 | không có nhánh | 3/3 | [sinh_moi/IU-017/](sinh_moi/IU-017/) |
| IU-018 | sinh mới | C3 | goi | `deliver_persisted` | 6/6 | 6/6 | 8/8 | [sinh_moi/IU-018/](sinh_moi/IU-018/) |
| IU-019 | sinh mới | C3 | goi | `mail_backend_for_event` | 4/4 | 2/2 | 3/3 | [sinh_moi/IU-019/](sinh_moi/IU-019/) |
| IU-020 | sinh mới | C3 | duoc_goi | `CustomSMTPBackend.__init__` | 3/3 | không có nhánh | 1/1 | [sinh_moi/IU-020/](sinh_moi/IU-020/) |
| IU-021 | sinh mới | C3 | goi | `create_connection` | 7/7 | 16/16 | 30/30 | [sinh_moi/IU-021/](sinh_moi/IU-021/) |
| IU-022 | sinh mới | C1, C4 | ca_hai | `speaker_by_email` | 3/3 | 2/2 | 5/5 | [sinh_moi/IU-022/](sinh_moi/IU-022/) |
| IU-023 | sinh mới | C2 | goi | `change_password` | 2/2 | không có nhánh | 6/6 | [sinh_moi/IU-023/](sinh_moi/IU-023/) |
| IU-024 | sinh mới | C2 | duoc_goi | `change_password_after_reset` | 5/5 | 4/4 | 7/7 | [sinh_moi/IU-024/](sinh_moi/IU-024/) |
| IU-025 | sinh mới | C2 | goi | `deactivate_user` | 5/5 | 6/6 | 25/25 | [sinh_moi/IU-025/](sinh_moi/IU-025/) |
| IU-026 | sinh mới | C2 | goi | `reset_password` | 5/5 | không có nhánh | 5/5 | [sinh_moi/IU-026/](sinh_moi/IU-026/) |
| IU-027 | sinh mới | C2 | goi | `shred_user` | 7/7 | 4/4 | 11/11 | [sinh_moi/IU-027/](sinh_moi/IU-027/) |
| IU-028 | sinh mới | C4 | ca_hai | `is_reviewer` | 8/8 | 2/2 | 4/4 | [sinh_moi/IU-028/](sinh_moi/IU-028/) |
| IU-029 | sinh mới | C1 | duoc_goi | `can_delete_access_code` | 2/2 | không có nhánh | 1/1 | [sinh_moi/IU-029/](sinh_moi/IU-029/) |
| IU-030 | sinh mới | C1 | goi | `redeem_access_code` | 3/3 | 2/2 | 5/5 | [sinh_moi/IU-030/](sinh_moi/IU-030/) |
| IU-031 | sinh mới | C1 | goi | `send_access_code` | 4/4 | 2/2 | 9/9 | [sinh_moi/IU-031/](sinh_moi/IU-031/) |
| IU-032 | sinh mới | C4 | goi | `count_missing_answers` | 8/8 | 6/6 | 13/13 | [sinh_moi/IU-032/](sinh_moi/IU-032/) |
| IU-033 | sinh mới | C4 | goi | `question_scope_speakers` | 4/4 | 2/2 | 3/3 | [sinh_moi/IU-033/](sinh_moi/IU-033/) |
