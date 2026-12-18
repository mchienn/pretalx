"""Summarize C3 bottom-up pytest, JUnit, and per-call-site coverage contexts."""

from __future__ import annotations

import ast
import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "integration_bottom_up" / "C3"
MANIFEST = EVIDENCE / "ca_kiem_thu.csv"
JUNIT = EVIDENCE / "junit.xml"
COVERAGE = EVIDENCE / "coverage_contexts.json"
RESULTS = EVIDENCE / "bo_test_tich_hop.csv"
CALLSITES = EVIDENCE / "callsite_coverage.csv"
SUMMARY = EVIDENCE / "ket_qua.json"
TEST_CONTEXT_PREFIX = "Integration_bottom_up/test_C3_smtp.py::"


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
                    problem.attrib.get("message", "")
                    or (problem.text or "").strip().splitlines()[-1]
                )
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
    _write_csv(RESULTS, result_rows)

    coverage = json.loads(COVERAGE.read_text(encoding="utf-8"))
    site_specs = [
        (
            "IF-01",
            "mail.domain.render.render_to_mail → get_mail_context",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "get_mail_context",
            0,
        ),
        (
            "IF-02",
            "mail.domain.render.render_to_mail → format_map (subject)",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "format_map",
            0,
        ),
        (
            "IF-03",
            "mail.domain.render.render_to_mail → format_map (text)",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "format_map",
            1,
        ),
        (
            "IF-04",
            "mail.domain.render.render_to_mail → render_mail_body",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "render_mail_body",
            0,
        ),
        (
            "IF-05",
            "mail.domain.render.render_to_mail → format_map (html)",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "format_map",
            2,
        ),
        (
            "IF-06",
            "mail.domain.render.render_to_mail → FormattedString",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "FormattedString",
            0,
        ),
        (
            "IF-07",
            "mail.domain.render.render_to_mail → QueuedMail",
            "src/pretalx/mail/domain/render.py",
            "render_to_mail",
            "QueuedMail",
            0,
        ),
        (
            "IF-08",
            "mail.domain.render.build_trusted_mail → QueuedMail",
            "src/pretalx/mail/domain/render.py",
            "build_trusted_mail",
            "QueuedMail",
            0,
        ),
        (
            "IF-09",
            "mail.domain.render.delivery_html_body → render_markdown_abslinks",
            "src/pretalx/mail/domain/render.py",
            "delivery_html_body",
            "render_markdown_abslinks",
            0,
        ),
        (
            "IF-10",
            "mail.domain.smtp.mail_backend_for_event → CustomSMTPBackend",
            "src/pretalx/mail/domain/smtp.py",
            "mail_backend_for_event",
            "CustomSMTPBackend",
            0,
        ),
        (
            "IF-11",
            "mail.domain.smtp.deliver_persisted → SendMailException",
            "src/pretalx/mail/domain/smtp.py",
            "deliver_persisted",
            "SendMailException",
            0,
        ),
        (
            "IF-12",
            "mail.domain.smtp.deliver_persisted → delivery_text",
            "src/pretalx/mail/domain/smtp.py",
            "deliver_persisted",
            "delivery_text",
            0,
        ),
        (
            "IF-13",
            "mail.domain.smtp.deliver_persisted → delivery_html",
            "src/pretalx/mail/domain/smtp.py",
            "deliver_persisted",
            "delivery_html",
            0,
        ),
        (
            "IF-14",
            "mail.smtp.create_connection → should_block_access",
            "src/pretalx/mail/smtp.py",
            "create_connection",
            "should_block_access",
            0,
        ),
    ]

    coverage_rows: list[dict[str, object]] = []
    for site_id, label, rel_path, function_name, call_name, occurrence in site_specs:
        source = ROOT / rel_path
        line = _call_line(source, function_name, call_name, occurrence=occurrence)
        file_data = _coverage_file(coverage, source)
        contexts = file_data.get("contexts", {}).get(str(line), [])
        tests = sorted(
            {
                ctx.split("|", 1)[0].replace("\\", "/")
                for ctx in contexts
                if ctx.replace("\\", "/").startswith(TEST_CONTEXT_PREFIX)
            }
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
    _write_csv(CALLSITES, coverage_rows)

    counts = {
        status: sum(1 for row in result_rows if row["Kết quả"] == status)
        for status in ("Pass", "Fail", "Skip", "Chưa chạy")
    }
    by_step = {
        step: {
            status: sum(
                1
                for row in result_rows
                if row["Bước bottom-up"] == step and row["Kết quả"] == status
            )
            for status in ("Pass", "Fail", "Skip", "Chưa chạy")
        }
        for step in ("B1", "B2", "B3", "B4")
    }
    summary = {
        "cluster": "C3",
        "method": "bottom-up",
        "test_doubles": False,
        "custom_driver_module": False,
        "total_cases": len(result_rows),
        "results": counts,
        "by_bottom_up_step": by_step,
        "callsite_coverage": {
            "covered": sum(
                1 for row in coverage_rows if row["Có context test"] == "Có"
            ),
            "total": len(coverage_rows),
        },
        "uncreated_cases": ["C3-L-03 (create_connection public IP connect)"],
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
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
