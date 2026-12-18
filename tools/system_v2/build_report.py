#!/usr/bin/env python3
"""Build system testing JSON + Markdown reports from JUnit XML and step evidence (S6, plan v4)."""

from __future__ import annotations

import csv
import datetime as dt
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_V2 = ROOT / "system_v2"
CASES_CSV = SYSTEM_V2 / "bo_test_he_thong.csv"
CASES_MD = SYSTEM_V2 / "bo_test_he_thong.md"
TRACE_CSV = SYSTEM_V2 / "ma_tran_truy_vet.csv"
DECISION_CSV = SYSTEM_V2 / "bang_quyet_dinh.csv"
MANUAL_CSV = SYSTEM_V2 / "chay_thu_cong.csv"
JUNIT_XML = SYSTEM_V2 / "junit_US02.xml"
MINH_CHUNG_DIR = SYSTEM_V2 / "minh_chung"
KET_QUA_JSON = SYSTEM_V2 / "ket_qua.json"
REPORT_MD = SYSTEM_V2 / "BAO_CAO_KIEM_THU_US02.md"

TC_FN_RE = re.compile(r"test_(US\d+)_(TC\d+)_")


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    import io

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8", newline="")


def _parse_junit(path: Path) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return results
    tree = ET.parse(path)
    root = tree.getroot()
    for tc in root.iter("testcase"):
        name = tc.attrib.get("name", "")
        match = TC_FN_RE.match(name)
        if not match:
            continue
        tc_id = f"{match.group(1)}-{match.group(2)}"
        duration = float(tc.attrib.get("time", "0") or 0)
        failure = tc.find("failure")
        error = tc.find("error")
        skipped = tc.find("skipped")
        if failure is not None:
            status = "Fail"
            detail = (failure.attrib.get("message") or failure.text or "").strip()
        elif error is not None:
            status = "Fail"
            detail = (error.attrib.get("message") or error.text or "").strip()
        elif skipped is not None:
            status = "Skip"
            detail = (skipped.attrib.get("message") or skipped.text or "").strip()
        else:
            status = "Pass"
            detail = ""
        results[tc_id] = {
            "test_fn": name,
            "status": status,
            "duration_s": round(duration, 3),
            "detail": detail,
        }
    return results


def _read_steps(tc_id: str) -> list[dict[str, Any]]:
    jsonl = MINH_CHUNG_DIR / tc_id / "buoc.jsonl"
    if not jsonl.exists():
        return []
    records: list[dict[str, Any]] = []
    with jsonl.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _format_ro(status: str, steps: list[dict[str, Any]], detail: str) -> str:
    if not status:
        return "Chưa chạy"
    passed = sum(1 for s in steps if s.get("status") == "PASS")
    failed = sum(1 for s in steps if s.get("status") == "FAIL")
    if status == "Pass":
        return f"Đạt toàn bộ {passed}/{len(steps)} bước Playwright; ảnh & EO khớp."
    first_err = next((s.get("error") for s in steps if s.get("error")), detail)
    short_err = (first_err or "Failed").splitlines()[0][:160]
    return f"Lỗi ({passed} đạt, {failed} lỗi): {short_err}"


def _update_markdown_ro(case_map: dict[str, dict[str, Any]]) -> None:
    if not CASES_MD.exists():
        return
    lines = CASES_MD.read_text(encoding="utf-8").splitlines()
    out_lines: list[str] = []
    current_tc: str | None = None
    tc_header_re = re.compile(r"^### (US\d+-TC\d+)\b")
    step_row_re = re.compile(r"^\|\s*(\d{2})\s*\|")

    for line in lines:
        hdr = tc_header_re.match(line)
        if hdr:
            current_tc = hdr.group(1)
            out_lines.append(line)
            continue
        row_m = step_row_re.match(line)
        if row_m and current_tc and current_tc in case_map:
            code = row_m.group(1)
            step_rec = next(
                (s for s in case_map[current_tc]["steps"] if s.get("ma_buoc") == code),
                None,
            )
            parts = line.split("|")
            # Table columns: | Bước | Người dùng | Thao tác | Dữ liệu | EO | RO | Ảnh |
            if len(parts) >= 9 and step_rec is not None:
                st = step_rec.get("status")
                ro_cell = "Đạt" if st == "PASS" else f"Lỗi ({st})"
                parts[6] = f" {ro_cell} "
                line = "|".join(parts)
        out_lines.append(line)
    CASES_MD.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def main() -> None:
    cases = _read_csv(CASES_CSV)
    fieldnames = list(cases[0].keys()) if cases else []
    junit = _parse_junit(JUNIT_XML)
    trace_rows = _read_csv(TRACE_CSV)
    decision_rows = _read_csv(DECISION_CSV)
    manual_rows = _read_csv(MANUAL_CSV)

    case_records: list[dict[str, Any]] = []
    case_map: dict[str, dict[str, Any]] = {}

    for row in cases:
        tc_id = row["Test Case ID"].strip()
        j = junit.get(tc_id, {})
        steps = _read_steps(tc_id)
        status = j.get("status", row.get("Result", "Chưa chạy"))
        detail = j.get("detail", "")
        ro_text = _format_ro(status, steps, detail) if j else row.get("RO", "Chưa chạy")

        if j:
            row["Result"] = status
            row["RO"] = ro_text

        rec = {
            "tc_id": tc_id,
            "user_story": row["User Story"],
            "scenario": row["Kịch bản"],
            "scenario_type": row["Loại kịch bản"],
            "decision_rules": row["Quy tắc bảng quyết định"],
            "user_group": row["Nhóm người dùng"],
            "account": row["Tài khoản thử"],
            "precondition": row["Precondition"],
            "expected_steps": [s.strip() for s in row["Mã các bước"].split(";") if s.strip()],
            "test_fn": j.get("test_fn"),
            "status": status,
            "duration_s": j.get("duration_s"),
            "ro": ro_text,
            "failure_detail": detail or None,
            "analysis": row.get("Phân tích", "").strip() or None,
            "steps": steps,
        }
        case_records.append(rec)
        case_map[tc_id] = rec

    if cases and fieldnames:
        _write_csv(CASES_CSV, fieldnames, cases)
    _update_markdown_ro(case_map)

    total = len(case_records)
    passed = sum(1 for c in case_records if c["status"] == "Pass")
    failed = sum(1 for c in case_records if c["status"] == "Fail")
    skipped = sum(1 for c in case_records if c["status"] == "Skip")
    not_run = total - passed - failed - skipped
    total_steps = sum(len(c["steps"]) for c in case_records)

    ket_qua = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "scope": {
            "covered_user_stories": ["US-02"],
            "excluded_user_stories": ["US-01", "US-03", "US-04", "HT-01"],
            "note": (
                "Phạm vi đợt chạy hiện tại chỉ bao gồm US-02 (Người phản biện chấm điểm đề xuất, S1-S9). "
                "US-01, US-03, US-04 và tích hợp HT-01 chưa nằm trong bộ ca đã triển khai."
            ),
        },
        "summary": {
            "total_cases": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "not_run": not_run,
            "total_steps_executed": total_steps,
            "manual_rows_recorded": len(manual_rows),
        },
        "cases": case_records,
        "traceability_rows": len(trace_rows),
        "decision_rules_count": len(decision_rows),
    }
    KET_QUA_JSON.write_text(
        json.dumps(ket_qua, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    md_lines = [
        "# Báo cáo Kiểm thử Hệ thống — Pretalx (US-02)",
        "",
        f"- **Thời điểm tạo báo cáo:** {ket_qua['generated_at']}",
        "- **Môi trường thử:** Django `System_v2.st_settings`, SQLite khôi phục sạch từ `seed.sqlite3` trước mỗi ca (`khoi_phuc.py`), trình duyệt Playwright (`headless`).",
        "- **Tuyên bố phạm vi (Mục 7.1 kế hoạch v4):** Phạm vi hiện tại **chỉ kiểm thử US-02 — Người phản biện chấm điểm đề xuất** (`S1`–`S9`, 9 ca `US02-TC01`..`US02-TC09`). Các User Story `US-01`, `US-03`, `US-04` và nhóm kiểm thử xuyên luồng `HT-01` **chưa được thực thi** trong phạm vi này và **không** được kết luận đạt toàn hệ thống.",
        "",
        "## 1. Tóm tắt kết quả chạy tự động (S6 — Playwright)",
        "",
        f"- Tổng số ca trong bộ test (`bo_test_he_thong.csv`): **{total}**",
        f"- Đạt (`Pass`): **{passed}** | Lỗi (`Fail`): **{failed}** | Bỏ qua (`Skip`): **{skipped}** | Chưa chạy: **{not_run}**",
        f"- Tổng số bước có log `buoc.jsonl` & ảnh chụp: **{total_steps}**",
        "",
        "| Mã ca | Kịch bản | Quy tắc | Tài khoản | Kết quả | Thời gian (s) | Số bước | Minh chứng |",
        "|---|---|---|---|---|---:|---:|---|",
    ]
    for c in case_records:
        dur = f"{c['duration_s']:.3f}" if c["duration_s"] is not None else "-"
        md_lines.append(
            f"| `{c['tc_id']}` | {c['scenario']} ({c['scenario_type']}) | {c['decision_rules']} | "
            f"`{c['account']}` | **{c['status']}** | {dur} | {len(c['steps'])}/{len(c['expected_steps'])} | "
            f"`system_v2/minh_chung/{c['tc_id']}/` |"
        )

    md_lines.extend(
        [
            "",
            "## 2. Trạng thái các bước cần con người thực hiện (S1b & S5)",
            "",
            "- **Duyệt baseline (`S1b`):** Trong `system_v2/user_stories/US-02.md`, mục `Duyệt baseline (S1b)` hiện vẫn ở trạng thái `Chờ duyệt S1b` (chưa có thành viên thứ hai trong nhóm ký duyệt).",
            f"- **Kiểm thử thủ công (`S5`):** Tệp `system_v2/chay_thu_cong.csv` hiện có **{len(manual_rows)}** bản ghi ({'chưa được người kiểm thử thực hiện thủ công' if not manual_rows else 'đã ghi nhận'}). Báo cáo này chỉ phản ánh kết quả chạy tự động S6 và không suy diễn kết quả thủ công S5.",
            "",
            "## 3. Phủ truy vết & Bảng quyết định (US-02)",
            "",
            f"- Số dòng trong `ma_tran_truy_vet.csv`: **{len(trace_rows)}** (`AC-02-01`..`AC-02-09`, `BR-02-01`..`BR-02-06`).",
            f"- Số quy tắc trong `bang_quyet_dinh.csv`: **{len(decision_rows)}** (`R1`..`R7`).",
            "- Chi tiết đối chiếu T1–T10 xem tại `system_v2/verify.json` do `tools/system_v2/verify.py` xuất ra.",
            "",
        ]
    )
    REPORT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Wrote {KET_QUA_JSON.relative_to(ROOT)} and {REPORT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
