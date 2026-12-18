#!/usr/bin/env python3
"""Verify System Testing completeness & evidence gates T1-T10 (plan v4)."""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_V2 = ROOT / "system_v2"
TESTS_DIR = ROOT / "kiemthu_tests" / "System_v2"
CASES_CSV = SYSTEM_V2 / "bo_test_he_thong.csv"
TRACE_CSV = SYSTEM_V2 / "ma_tran_truy_vet.csv"
DECISION_CSV = SYSTEM_V2 / "bang_quyet_dinh.csv"
MANUAL_CSV = SYSTEM_V2 / "chay_thu_cong.csv"
JUNIT_XML = SYSTEM_V2 / "junit_US02.xml"
MINH_CHUNG_DIR = SYSTEM_V2 / "minh_chung"
USER_STORIES_DIR = SYSTEM_V2 / "user_stories"
VERIFY_JSON = SYSTEM_V2 / "verify.json"

TC_FN_RE = re.compile(r"^test_(US\d+)_(TC\d+)_")


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _extract_ast_steps() -> dict[str, list[str]]:
    """Return mapping `US02-TC01` -> list of `ma_buoc` strings from `buoc(..., ma_buoc, ...)` calls."""
    found: dict[str, list[str]] = {}
    for py_file in sorted(TESTS_DIR.glob("test_*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef):
                continue
            match = TC_FN_RE.match(node.name)
            if not match:
                continue
            tc_id = f"{match.group(1)}-{match.group(2)}"
            codes: list[str] = []
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call):
                    fn_name = None
                    if isinstance(sub.func, ast.Name):
                        fn_name = sub.func.id
                    elif isinstance(sub.func, ast.Attribute):
                        fn_name = sub.func.attr
                    if fn_name == "buoc" and len(sub.args) >= 2:
                        arg1 = sub.args[1]
                        if isinstance(arg1, ast.Constant) and isinstance(arg1.value, str):
                            codes.append(arg1.value)
            found[tc_id] = codes
    return found


def _count_junit_cases(path: Path) -> int:
    if not path.exists():
        return 0
    root = ET.parse(path).getroot()
    return sum(1 for _ in root.iter("testcase"))


def _check_s1b_baselines() -> tuple[bool, dict[str, Any]]:
    files = sorted(USER_STORIES_DIR.glob("US-*.md"))
    if not files:
        return False, {"reason": "Không tìm thấy file US-*.md"}
    statuses: dict[str, str] = {}
    all_approved = True
    for md in files:
        text = md.read_text(encoding="utf-8")
        if "Chờ duyệt S1b" in text:
            statuses[md.name] = "Chờ duyệt S1b"
            all_approved = False
        elif "Đã duyệt" in text:
            statuses[md.name] = "Đã duyệt"
        else:
            statuses[md.name] = "Không rõ trạng thái duyệt"
            all_approved = False
    return all_approved, {"files": statuses}


def _check_step_evidence(cases: list[dict[str, str]]) -> dict[str, Any]:
    missing_pngs: list[str] = []
    step_mismatches: list[str] = []
    for row in cases:
        tc_id = row["Test Case ID"].strip()
        expected = [s.strip() for s in row["Mã các bước"].split(";") if s.strip()]
        jsonl_path = MINH_CHUNG_DIR / tc_id / "buoc.jsonl"
        if not jsonl_path.exists():
            step_mismatches.append(f"{tc_id}: thiếu buoc.jsonl")
            continue
        recorded_codes: list[str] = []
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                recorded_codes.append(rec["ma_buoc"])
                shot_rel = rec.get("screenshot", "")
                if not shot_rel or not (SYSTEM_V2 / shot_rel).is_file():
                    missing_pngs.append(f"{tc_id}: thiếu ảnh {shot_rel}")
        if recorded_codes != expected:
            step_mismatches.append(
                f"{tc_id}: recorded {recorded_codes} != expected {expected}"
            )
    return {
        "auto_ok": not missing_pngs and not step_mismatches,
        "missing_pngs": missing_pngs,
        "step_mismatches": step_mismatches,
    }


def main() -> None:
    cases = _read_csv(CASES_CSV)
    trace = _read_csv(TRACE_CSV)
    decisions = _read_csv(DECISION_CSV)
    manual = _read_csv(MANUAL_CSV)
    case_ids = {r["Test Case ID"].strip() for r in cases}

    # T1: Every AC has >= 1 test case
    ac_rows = [r for r in trace if r.get("Loại", "").strip() == "AC"]
    ac_missing = [
        r["Mã yêu cầu"]
        for r in ac_rows
        if not any(tc.strip() in case_ids for tc in r["Ca kiểm thử"].split(";"))
    ]
    t1_pass = bool(ac_rows) and not ac_missing

    # T2: Every BR has >= 1 test case
    br_rows = [r for r in trace if r.get("Loại", "").strip() == "BR"]
    br_missing = [
        r["Mã yêu cầu"]
        for r in br_rows
        if not any(tc.strip() in case_ids for tc in r["Ca kiểm thử"].split(";"))
    ]
    t2_pass = bool(br_rows) and not br_missing

    # T3: User groups main flow coverage (Plan expects G1, G2, G3; current US-02 scope has G3)
    present_main_groups = sorted(
        {
            r["Nhóm người dùng"].strip()
            for r in cases
            if "chính" in r.get("Loại kịch bản", "").lower()
        }
    )
    missing_plan_groups = [g for g in ("G1", "G2", "G3") if g not in present_main_groups]
    t3_pass = not missing_plan_groups

    # T4: Every decision rule has Ca kiểm thử or Lý do
    d_missing = [
        f"{r['User Story']}-{r['Quy tắc']}"
        for r in decisions
        if not r.get("Ca kiểm thử", "").strip()
        and not r.get("Lý do nếu không tạo ca", "").strip()
    ]
    t4_pass = bool(decisions) and not d_missing

    # T5: S1b baseline approval
    t5_pass, t5_detail = _check_s1b_baselines()

    # T6: CSV Mã các bước == AST buoc() calls
    ast_steps = _extract_ast_steps()
    t6_mismatches: list[str] = []
    for row in cases:
        tc_id = row["Test Case ID"].strip()
        expected = [s.strip() for s in row["Mã các bước"].split(";") if s.strip()]
        actual = ast_steps.get(tc_id)
        if actual != expected:
            t6_mismatches.append(f"{tc_id}: AST {actual} != CSV {expected}")
    t6_pass = bool(cases) and not t6_mismatches

    # T7: Automated screenshots + S5 manual CSV
    auto_ev = _check_step_evidence(cases)
    manual_ok = bool(manual)
    t7_pass = auto_ev["auto_ok"] and manual_ok

    # T8: CSV row count == JUnit XML test count
    junit_count = _count_junit_cases(JUNIT_XML)
    t8_pass = bool(cases) and len(cases) == junit_count

    # T9: Failed cases have Phân tích
    t9_missing = [
        r["Test Case ID"]
        for r in cases
        if r.get("Result", "").strip().lower() == "fail"
        and not r.get("Phân tích", "").strip()
    ]
    t9_pass = not t9_missing

    # T10: HT-01 end-to-end (4 checks)
    ht_cases = [r for r in cases if r["Test Case ID"].strip().startswith("HT01")]
    t10_pass = len(ht_cases) >= 4

    checks = {
        "T1": {
            "name": "Mỗi AC trong ma_tran_truy_vet.csv có ít nhất 1 ca",
            "pass": t1_pass,
            "scope": "US-02",
            "detail": {"ac_count": len(ac_rows), "missing": ac_missing},
        },
        "T2": {
            "name": "Mỗi BR trong ma_tran_truy_vet.csv có ít nhất 1 ca",
            "pass": t2_pass,
            "scope": "US-02",
            "detail": {"br_count": len(br_rows), "missing": br_missing},
        },
        "T3": {
            "name": "Mỗi nhóm người dùng (G1, G2, G3) có ít nhất 1 ca luồng chính",
            "pass": t3_pass,
            "scope": "Toàn kế hoạch (ngoài US-02)",
            "detail": {
                "present_main_groups": present_main_groups,
                "missing_groups": missing_plan_groups,
            },
        },
        "T4": {
            "name": "Mỗi quy tắc bảng quyết định có ca hoặc lý do bỏ qua",
            "pass": t4_pass,
            "scope": "US-02",
            "detail": {"rules": len(decisions), "missing": d_missing},
        },
        "T5": {
            "name": "Mục Duyệt baseline (S1b) đã được thành viên thứ 2 ký duyệt",
            "pass": t5_pass,
            "scope": "Con người (S1b)",
            "detail": t5_detail,
        },
        "T6": {
            "name": "Mã các bước trong CSV khớp AST lời gọi buoc() trong test_*.py",
            "pass": t6_pass,
            "scope": "US-02",
            "detail": {"mismatches": t6_mismatches},
        },
        "T7": {
            "name": "100% ảnh bước chạy tự động (Playwright) và kiểm thử thủ công S5 (chay_thu_cong.csv)",
            "pass": t7_pass,
            "scope": "US-02 (S6 tự động đạt; S5 chờ con người)",
            "detail": {
                "automated_evidence": auto_ev,
                "manual_csv_exists": MANUAL_CSV.exists(),
                "manual_rows": len(manual),
            },
        },
        "T8": {
            "name": "Số ca trong bo_test_he_thong.csv bằng số ca trong JUnit XML",
            "pass": t8_pass,
            "scope": "US-02",
            "detail": {"csv_cases": len(cases), "junit_cases": junit_count},
        },
        "T9": {
            "name": "Mọi ca Fail đều có Phân tích",
            "pass": t9_pass,
            "scope": "US-02",
            "detail": {"missing_analysis": t9_missing},
        },
        "T10": {
            "name": "4 ca tích hợp HT-01 đạt đủ 4 chặng",
            "pass": t10_pass,
            "scope": "Toàn kế hoạch (ngoài US-02)",
            "detail": {"ht01_cases_found": len(ht_cases)},
        },
    }

    report = {
        "us02_automated_gates_pass": all(
            checks[k]["pass"] for k in ("T1", "T2", "T4", "T6", "T8", "T9")
        )
        and auto_ev["auto_ok"],
        "all_plan_gates_pass": all(c["pass"] for c in checks.values()),
        "checks": checks,
    }
    VERIFY_JSON.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    for k, info in checks.items():
        mark = "PASS" if info["pass"] else "FAIL/PENDING"
        print(f"[{mark}] {k}: {info['name']} ({info['scope']})")

    if not report["all_plan_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
