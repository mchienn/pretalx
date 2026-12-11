# Chạy kiểm thử hệ thống US-04

Từ thư mục gốc repo trên Windows PowerShell:

```powershell
uv sync --extra dev
.\.venv\Scripts\python.exe -m playwright install chromium
```

Harness pytest tự khôi phục seed và khởi chạy server riêng. Chạy các ca US-04:

```powershell
Push-Location kiemthu_tests
try {
    ..\.venv\Scripts\python.exe -m pytest -c pytest.ini `
        System_v2\test_US04_lich.py --ds=System_v2.st_settings -q `
        --junitxml=..\system_v2\minh_chung\junit_US04.xml
} finally {
    Pop-Location
}
```

Sau lượt chạy, tổng hợp ảnh và kết quả vào báo cáo:

```powershell
.\.venv\Scripts\python.exe tools\system_v2\build_report_US04.py
```

Seed dùng chung cho US-02 và US-04; mỗi ca tự khôi phục `seed.sqlite3`, các ca có trạng thái riêng áp dụng hàm tiền điều kiện trước khi mở trình duyệt. Dữ liệu runtime nằm trong `.wb_cache/system_data/` và không được commit. Kết quả chạy ngày 2026-12-10 nằm ở [báo cáo US-04](BAO_CAO_KIEM_THU_US04.md).
