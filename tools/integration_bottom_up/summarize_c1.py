"""Summarize the C1 pytest/JUnit and per-call-site coverage contexts."""

from __future__ import annotations

import ast
import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "integration_bottom_up" / "C1"
MANIFEST = EVIDENCE / "ca_kiem_thu.csv"
JUNIT = EVIDENCE / "junit.xml"
COVERAGE = EVIDENCE / "coverage_contexts.json"
RESULTS = EVIDENCE / "bo_test_tich_hop.csv"
CALLSITES = EVIDENCE / "callsite_coverage.csv"
SUMMARY = EVIDENCE / "ket_qua.json"
TEST_CONTEXT_PREFIX = "Integration_bottom_up/test_C1_access_code.py::"


def call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def find_call_line(path: Path, function_name: str, called_name: str) -> int:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function_name:
            for child in ast.walk(node):
                if isinstance(child, ast.Call) and call_name(child.func) == called_name:
                    return child.lineno
    raise ValueError(f"Could not locate {function_name} -> {called_name} in {path}")


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    with MANIFEST.open(encoding="utf-8-sig", newline="") as fh:
        manifest = list(csv.DictReader(fh))

    xml = ET.parse(JUNIT).getroot()
    junit_cases = {
        case.attrib["name"]: case
        for case in xml.iter("testcase")
    }

    result_rows: list[dict[str, object]] = []
    for case in manifest:
        junit_case = junit_cases.get(case["Test pytest"])
        if junit_case is None:
            status = "Chưa chạy"
            duration = ""
            detail = "Không tìm thấy testcase trong JUnit."
        else:
            duration = junit_case.attrib.get("time", "")
            failure = junit_case.find("failure")
            error = junit_case.find("error")
            skipped = junit_case.find("skipped")
            problem = failure if failure is not None else error
            if problem is not None:
                status = "Fail"
                message = problem.attrib.get("message", "")
                detail = message or (problem.text or "").strip().splitlines()[-1]
            elif skipped is not None:
                status = "Skip"
                detail = skipped.attrib.get("message", "")
            else:
                status = "Pass"
                detail = "Expected output asserted against real module behavior."
        result_rows.append(
            {
                "Mã ca": case["Mã ca"],
                "Bước bottom-up": case["Bước"],
                "Chỗ nối": case["Chỗ nối"],
                "Nhóm": case["Nhóm"],
                "Tên test": case["Test pytest"],
                "Trường hợp": case["Trường hợp"],
                "Expected Output": case["Expected Output"],
                "Kết quả": status,
                "Actual Output / phân tích": detail,
                "Thời gian (s)": duration,
            }
        )

    result_fields = list(result_rows[0]) if result_rows else []
    write_csv(RESULTS, result_fields, result_rows)

    coverage = json.loads(COVERAGE.read_text(encoding="utf-8"))
    site_specs = [
        ("IF-01", "api.views.access_code.perform_destroy → can_delete_access_code", "src/pretalx/api/views/access_code.py", "perform_destroy", "can_delete_access_code"),
        ("IF-02", "submission.domain.access_code.redeem_access_code → SubmissionError", "src/pretalx/submission/domain/access_code.py", "redeem_access_code", "SubmissionError"),
        ("IF-03", "send_access_code → speaker_by_email", "src/pretalx/submission/domain/access_code.py", "send_access_code", "speaker_by_email"),
        ("IF-04", "send_access_code → build_trusted_mail", "src/pretalx/submission/domain/access_code.py", "send_access_code", "build_trusted_mail"),
        ("IF-05", "send_access_code → save_draft", "src/pretalx/submission/domain/access_code.py", "send_access_code", "save_draft"),
        ("IF-06", "send_access_code → send_draft", "src/pretalx/submission/domain/access_code.py", "send_access_code", "send_draft"),
    ]
    coverage_rows = []
    for site_id, label, rel_path, function_name, called_name in site_specs:
        source = ROOT / rel_path
        line = find_call_line(source, function_name, called_name)
        report_path = str(source.resolve())
        file_data = coverage["files"].get(report_path, {})
        contexts = file_data.get("contexts", {}).get(str(line), [])
        tests = sorted(
            context.split("|", 1)[0]
            for context in contexts
            if context.startswith(TEST_CONTEXT_PREFIX)
        )
        coverage_rows.append(
            {
                "Chỗ nối": site_id,
                "Lời gọi": label,
                "Tệp nguồn": rel_path,
                "Dòng": line,
                "Có context test": "Có" if tests else "Không",
                "Số test phủ": len(tests),
                "Test phủ": "; ".join(tests),
            }
        )
    write_csv(CALLSITES, list(coverage_rows[0]), coverage_rows)

    counts = {
        status: sum(1 for row in result_rows if row["Kết quả"] == status)
        for status in ("Pass", "Fail", "Skip", "Chưa chạy")
    }
    by_step = {}
    for step in ("B1", "B2", "B3"):
        rows = [row for row in result_rows if row["Bước bottom-up"] == step]
        by_step[step] = {
            status: sum(1 for row in rows if row["Kết quả"] == status)
            for status in ("Pass", "Fail", "Skip", "Chưa chạy")
        }
    summary = {
        "cluster": "C1",
        "method": "bottom-up",
        "test_doubles": False,
        "custom_driver_module": False,
        "total_cases": len(result_rows),
        "results": counts,
        "by_bottom_up_step": by_step,
        "callsite_coverage": {
            "covered": sum(1 for row in coverage_rows if row["Có context test"] == "Có"),
            "total": len(coverage_rows),
        },
        "known_failure": "C1-B2-G-KQ-04 reproduces RuntimeError in send_draft when save_draft returns None.",
        "artifacts": {
            "cases": RESULTS.relative_to(ROOT).as_posix(),
            "junit": JUNIT.relative_to(ROOT).as_posix(),
            "coverage_contexts": COVERAGE.relative_to(ROOT).as_posix(),
            "callsite_coverage": CALLSITES.relative_to(ROOT).as_posix(),
        },
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
