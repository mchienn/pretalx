"""Summarize C2 bottom-up pytest, JUnit, and call-site coverage evidence."""

from __future__ import annotations

import ast
import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "integration_bottom_up" / "C2"
MANIFEST = EVIDENCE / "ca_kiem_thu.csv"
JUNIT = EVIDENCE / "junit.xml"
COVERAGE = EVIDENCE / "coverage_contexts.json"
RESULTS = EVIDENCE / "bo_test_tich_hop.csv"
CALLSITES = EVIDENCE / "callsite_coverage.csv"
SUMMARY = EVIDENCE / "ket_qua.json"
SOURCE_PREFIX = "src/pretalx/"
TEST_CONTEXT_PREFIX = "Integration_bottom_up/test_C2_auth.py::"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"No rows to write to {path}")
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _test_function(node_id: str) -> str:
    """Tên test kèm tham số (vd. ``test_x[orga]``), để mỗi ca tham số hoá là một dòng."""
    return node_id.rsplit("::", 1)[-1]


def _call_line(
    source: Path, function_name: str, call_name: str, *, occurrence: int = 0
) -> int:
    tree = ast.parse(source.read_text(encoding="utf-8"))
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == function_name
    )
    calls = sorted(
        (
            node
            for node in ast.walk(function)
            if isinstance(node, ast.Call) and ast.unparse(node.func) == call_name
        ),
        key=lambda node: (node.lineno, node.col_offset),
    )
    if occurrence >= len(calls):
        raise ValueError(
            f"Cannot find {function_name} -> {call_name} occurrence {occurrence}"
        )
    return calls[occurrence].lineno


def _coverage_file(coverage: dict[str, object], source: Path) -> dict[str, object]:
    target = source.resolve().as_posix().lower()
    files = coverage.get("files", {})
    for path, data in files.items():
        if Path(path).resolve().as_posix().lower() == target:
            return data
    raise ValueError(f"Coverage report has no source entry for {source}")


def main() -> None:
    manifest = _read_csv(MANIFEST)
    junit_root = ET.parse(JUNIT).getroot()  # noqa: S314 - locally generated pytest XML
    junit_cases = {
        _test_function(case.attrib["name"]): case
        for case in junit_root.iter("testcase")
    }

    result_rows: list[dict[str, object]] = []
    for case in manifest:
        test_name = _test_function(case["Test pytest"])
        junit_case = junit_cases.get(test_name)
        if junit_case is None:
            status = "Chưa chạy"
            duration = ""
            detail = "Không tìm thấy test case trong JUnit."
        else:
            duration = junit_case.attrib.get("time", "")
            problem = junit_case.find("failure")
            if problem is None:
                problem = junit_case.find("error")
            skipped = junit_case.find("skipped")
            if problem is not None:
                status = "Fail"
                detail = (
                    problem.attrib.get("message", "") or (problem.text or "").strip()
                )
            elif skipped is not None:
                status = "Skip"
                detail = skipped.attrib.get("message", "")
            else:
                status = "Pass"
                detail = "Expected output asserted against real production modules."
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
    _write_csv(RESULTS, result_rows)

    coverage = json.loads(COVERAGE.read_text(encoding="utf-8"))
    source_specs = [
        ("IF-01", "VerifyView.get_success_url → build_login_redirect_url", "cfp/views/auth.py", "get_success_url", "build_login_redirect_url", 0),
        ("IF-02", "RecoverView.form_valid → change_password_after_reset", "cfp/views/auth.py", "form_valid", "change_password_after_reset", 0),
        ("IF-03", "get_login_redirect → is_htmx", "common/views/redirect.py", "get_login_redirect", "is_htmx", 0),
        ("IF-04", "get_login_redirect → get_htmx_current_url", "common/views/redirect.py", "get_login_redirect", "get_htmx_current_url", 0),
        ("IF-05", "get_login_redirect → htmx_redirect", "common/views/redirect.py", "get_login_redirect", "htmx_redirect", 0),
        ("IF-06", "deactivate_user → delete_user.send", "person/domain/user.py", "deactivate_user", "delete_user_signal.send", 0),
        ("IF-07", "shred_user → UserDeletionError", "person/domain/user.py", "shred_user", "UserDeletionError", 0),
        ("IF-08", "shred_user → actions_by", "person/domain/user.py", "shred_user", "actions_by", 0),
        ("IF-09", "shred_user → delete_user.send", "person/domain/user.py", "shred_user", "delete_user_signal.send", 0),
        ("IF-10", "reset_password → send_system_mail", "person/domain/user.py", "reset_password", "send_system_mail", 0),
        ("IF-11", "change_password → send_system_mail", "person/domain/user.py", "change_password", "send_system_mail", 0),
    ]

    callsite_rows: list[dict[str, object]] = []
    for (
        site_id,
        label,
        relative_path,
        function_name,
        call_name,
        occurrence,
    ) in source_specs:
        source = ROOT / SOURCE_PREFIX / relative_path
        line = _call_line(source, function_name, call_name, occurrence=occurrence)
        file_data = _coverage_file(coverage, source)
        contexts = file_data.get("contexts", {}).get(str(line), [])
        tests = sorted(
            context.split("|", 1)[0]
            for context in contexts
            if context.startswith(TEST_CONTEXT_PREFIX)
        )
        if site_id == "IF-04":
            # Dòng IF-04 là biểu thức short-circuit ``htmx and get_htmx_current_url(...)``:
            # coverage đánh dấu cả dòng khi request không phải HTMX dù lời gọi không chạy.
            tests = [test for test in tests if "non_htmx" not in test]
        callsite_rows.append(
            {
                "Chỗ nối": site_id,
                "Lời gọi": label,
                "Tệp nguồn": (Path(SOURCE_PREFIX) / relative_path).as_posix(),
                "Dòng": line,
                "Có context test": "Có" if tests else "Không",
                "Số test phủ": len(tests),
                "Test phủ": "; ".join(tests),
            }
        )
    _write_csv(CALLSITES, callsite_rows)

    counts = {
        status: sum(row["Kết quả"] == status for row in result_rows)
        for status in ("Pass", "Fail", "Skip", "Chưa chạy")
    }
    by_step = {
        step: {
            status: sum(
                row["Bước bottom-up"] == step and row["Kết quả"] == status
                for row in result_rows
            )
            for status in ("Pass", "Fail", "Skip", "Chưa chạy")
        }
        for step in ("B1", "B2", "B3", "B4")
    }
    summary = {
        "cluster": "C2",
        "method": "bottom-up",
        "test_doubles": False,
        "custom_driver_module": False,
        "total_cases": len(result_rows),
        "results": counts,
        "by_bottom_up_step": by_step,
        "callsite_coverage": {
            "covered": sum(row["Có context test"] == "Có" for row in callsite_rows),
            "total": len(callsite_rows),
        },
        "artifacts": {
            "cases": MANIFEST.relative_to(ROOT).as_posix(),
            "results": RESULTS.relative_to(ROOT).as_posix(),
            "junit": JUNIT.relative_to(ROOT).as_posix(),
            "coverage_contexts": COVERAGE.relative_to(ROOT).as_posix(),
            "callsite_coverage": CALLSITES.relative_to(ROOT).as_posix(),
        },
    }
    SUMMARY.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
