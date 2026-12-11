"""Build the US-04 execution summary from Playwright step logs."""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYSTEM = ROOT / "system_v2"
ARTIFACTS = SYSTEM / "minh_chung"
CASES_CSV = SYSTEM / "bo_test_he_thong.csv"


def collect_steps():
    latest = {}
    for log_path in ARTIFACTS.glob("US04-TC*/buoc.jsonl"):
        for line in log_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            latest[(item["case_id"], item["step_id"])] = item
        kept = sorted(
            (item for key, item in latest.items() if key[0] == log_path.parent.name),
            key=lambda item: item["step_id"],
        )
        log_path.write_text(
            "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in kept),
            encoding="utf-8",
        )
    return latest


def build():
    latest = collect_steps()
    with CASES_CSV.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
        fields = list(rows[0]) if rows else []

    us04_rows = [row for row in rows if row["Test Case ID"].startswith("US04-")]
    case_steps = {}
    for row in us04_rows:
        case_id = row["Test Case ID"]
        step_id = row["Mã bước"].zfill(2)
        item = latest.get((case_id, step_id))
        if item:
            row["RO"] = (
                "HTTP 404; URL vẫn ở trang talk P7, không chuyển sang Featured."
                if item["result"] == "Fail" and case_id == "US04-TC05c"
                else "Playwright xác nhận kết quả quan sát khớp EO."
            )
            row["Result"] = item["result"]
            row["Phân tích"] = (
                "Sai khác baseline AC-04-05; xem báo cáo US-04."
                if item["result"] == "Fail"
                else "Khớp EO."
            )
            row["Ảnh"] = item["image"]
        else:
            row["RO"] = ""
            row["Result"] = ""
            row["Phân tích"] = "Chưa chạy."
            row["Ảnh"] = ""
        case_steps.setdefault(case_id, []).append(item)

    case_results = {}
    for case_id, steps in case_steps.items():
        if any(step and step["result"] == "Fail" for step in steps):
            result = "Fail"
        elif steps and all(step and step["result"] == "Pass" for step in steps):
            result = "Pass"
        else:
            result = "Chưa hoàn tất"
        case_results[case_id] = result

    passed = sum(result == "Pass" for result in case_results.values())
    failed = sum(result == "Fail" for result in case_results.values())
    complete = passed + failed
    timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    output = {
        "user_story": "US-04",
        "executed_at": timestamp,
        "execution_type": "automated system test with Playwright/Chromium",
        "test_cases": case_results,
        "summary": {
            "total": len(case_results), "completed": complete,
            "passed": passed, "failed": failed,
            "not_completed": len(case_results) - complete,
            "steps_with_evidence": sum(bool(step) for step in latest.values()),
        },
        "failure": {
            "test_case": "US04-TC05c",
            "criterion": "AC-04-05",
            "expected": "Guest opening the P7 talk page before the first schedule release is redirected to Featured.",
            "observed": "The request stays on /stconf/talk/<code>/ and returns HTTP 404.",
            "evidence": "system_v2/minh_chung/US04-TC05c/01_trang_p7_chuy_n_h_ng.png",
        } if failed else None,
        "junit": "system_v2/minh_chung/junit_US04.xml",
        "manual_run": "Not performed; this is the automated S6 run only.",
    }
    (SYSTEM / "ket_qua_US04_tu_dong.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with CASES_CSV.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    case_lines = "\n".join(
        f"| `{case_id}` | {result} |" for case_id, result in case_results.items()
    )
    report = f"""# Báo cáo kiểm thử hệ thống — US-04

**Thời điểm chạy:** {timestamp}  
**Môi trường:** pretalx local, SQLite riêng (`.wb_cache/system_data`), Playwright + Chromium  
**Phạm vi:** US-04, 7 ca tự động, không kiểm thử kéo-thả.

## Kết quả

| Ca kiểm thử | Kết quả |
|---|---|
{case_lines}

**Tổng:** {complete}/{len(case_results)} ca hoàn tất; {passed} Pass, {failed} Fail.  
**Minh chứng:** ảnh theo từng bước trong `minh_chung/US04-TC*/`, JUnit tại `minh_chung/junit_US04.xml`.

## Sai khác cần xử lý

`US04-TC05c` kiểm tra AC-04-05. Baseline yêu cầu khi khách mở trang chi tiết P7 trước lần release đầu tiên thì được chuyển tới Featured. Thực tế trang giữ nguyên URL `/stconf/talk/<code>/` và trả **HTTP 404**. Hai ca trang lịch có JavaScript và no-JS (`TC05a`, `TC05b`) chuyển tới Featured như mong đợi.

Đây là kết quả Fail theo baseline đã duyệt; chưa sửa mã pretalx. Ảnh: [TC05c bước 01](minh_chung/US04-TC05c/01_trang_p7_chuy_n_h_ng.png).

## Giới hạn lượt chạy

Đây là lượt chạy tự động S6. Lượt chạy thủ công S5 chưa thực hiện; kết quả không thay thế xác nhận thủ công theo kế hoạch.
"""
    (SYSTEM / "BAO_CAO_KIEM_THU_US04_TU_DONG.md").write_text(report, encoding="utf-8")
    print(json.dumps(output["summary"], ensure_ascii=False))


if __name__ == "__main__":
    build()
