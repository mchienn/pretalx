"""Summarize C4 bottom-up pytest, JUnit, and call-site coverage evidence."""

from __future__ import annotations

import ast
import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "integration_bottom_up" / "C4"
MANIFEST = EVIDENCE / "ca_kiem_thu.csv"
JUNIT = EVIDENCE / "junit.xml"
COVERAGE = EVIDENCE / "coverage_contexts.json"
RESULTS = EVIDENCE / "bo_test_tich_hop.csv"
CALLSITES = EVIDENCE / "callsite_coverage.csv"
SUMMARY = EVIDENCE / "ket_qua.json"
SOURCE_PREFIX = "src/pretalx/"
TEST_CONTEXT_PREFIX = "Integration_bottom_up/test_C4_question_queries.py::"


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
    return node_id.rsplit("::", 1)[-1].split("[", 1)[0]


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
        (
            "IF-01",
            "questions_for_user → is_reviewer",
            "submission/domain/queries/question.py",
            "questions_for_user",
            "is_reviewer",
            0,
        ),
        (
            "IF-02",
            "questions_for_user → can_view_speaker_names",
            "submission/domain/queries/question.py",
            "questions_for_user",
            "can_view_speaker_names",
            0,
        ),
        (
            "IF-03",
            "question_scope_speakers(None) → submitters_for_event(include_bare=True)",
            "submission/domain/queries/question.py",
            "question_scope_speakers",
            "submitters_for_event",
            0,
        ),
        (
            "IF-04",
            "question_scope_speakers(submissions) → submitters_for_event",
            "submission/domain/queries/question.py",
            "question_scope_speakers",
            "submitters_for_event",
            1,
        ),
        (
            "IF-05",
            "count_missing_answers → submitters_for_event",
            "submission/domain/queries/question.py",
            "count_missing_answers",
            "submitters_for_event",
            0,
        ),
        (
            "IF-06",
            "can_view_speaker_names → user_reviewer_teams_in_event",
            "orga/rules.py",
            "can_view_speaker_names",
            "user_reviewer_teams_in_event",
            0,
        ),
        (
            "IF-07",
            "is_reviewer → user_reviewer_teams_in_event",
            "person/rules.py",
            "is_reviewer",
            "user_reviewer_teams_in_event",
            0,
        ),
        (
            "IF-08",
            "speaker_by_email → SpeakerRole.objects.filter",
            "person/domain/queries/profile.py",
            "speaker_by_email",
            "SpeakerRole.objects.filter",
            0,
        ),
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
        if site_id == "IF-02":
            # Coverage marks the full short-circuit expression's line even
            # when a non-reviewer skips the can_view_speaker_names call.
            tests = [
                test
                for test in tests
                if test.endswith(
                    (
                        "test_C4_B5_anonymised_reviewer_sees_only_public_questions",
                        "test_C4_B5_reviewer_questions_follow_real_visibility_rules",
                    )
                )
            ]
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
        for step in ("B1", "B2", "B3", "B4", "B5")
    }
    summary = {
        "cluster": "C4",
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
