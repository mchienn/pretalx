"""Build I8 result JSON and cross-cluster summary from I7 evidence."""

from __future__ import annotations

import argparse
import csv
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def cluster_dir(cluster: str) -> Path:
    matches = list(INTEGRATION.glob(f"{cluster}_*"))
    matches = [path for path in matches if path.is_dir()]
    if len(matches) != 1:
        raise SystemExit(f"Expected one dossier for {cluster}; found {len(matches)}")
    return matches[0]


def build_cluster(cluster: str) -> dict:
    dossier = cluster_dir(cluster)
    cases = read_csv(dossier / "bo_test_tich_hop.csv")
    junit_path = dossier / "minh_chung" / "junit.xml"
    suite = ET.parse(junit_path).getroot().find(".//testsuite")
    if suite is None:
        raise SystemExit(f"JUnit has no testsuite: {junit_path}")
    junit_cases = suite.findall("testcase")
    junit_ids = {case.attrib["name"].split("[")[-1].rstrip("]") for case in junit_cases}
    csv_ids = [case["Test Case ID"] for case in cases]
    coverage_path = dossier / "phu_cho_noi.json"
    interface_report = json.loads(coverage_path.read_text(encoding="utf-8"))

    selected = next(
        row for row in read_csv(INTEGRATION / "cum_tich_hop.csv")
        if row["cluster_id"] == cluster
    )
    units = [
        row for row in read_csv(INTEGRATION / "don_vi" / "danh_sach_don_vi.csv")
        if cluster in row["cum"].split(";")
    ]
    proven_units = [
        row for row in read_csv(INTEGRATION / "don_vi" / "chung_minh_don_vi.csv")
        if cluster in row["cum"].split(";")
    ]
    test_steps = Counter(int(case["Bước"]) for case in cases)
    results = Counter(case["Result"] for case in cases)
    groups = Counter(group for case in cases for group in case["Nhóm"].split(", "))
    total = len(cases)
    passed = results["Pass"]
    failed = results["Fail"]
    interface_total = len(interface_report["interfaces"])
    all_pass = (
        len(csv_ids) == len(set(csv_ids))
        and set(csv_ids) == junit_ids
        and passed == total
        and failed == 0
        and int(suite.attrib.get("failures", 0)) == 0
        and int(suite.attrib.get("errors", 0)) == 0
        and len(units) == len(proven_units)
    )
    result = {
        "cluster_id": cluster,
        "status": "PASS" if all_pass and interface_report["all_interfaces_covered"] else "FAIL",
        "root_module": selected["root_module"],
        "module_count": int(selected["module_count"]),
        "tree_interface_count": int(selected["interface_call_count"]),
        "unit_evidence": {
            "required_units": len(units),
            "proven_units": len(proven_units),
            "complete": len(units) == len(proven_units),
        },
        "integration_tests": {
            "csv_case_count": total,
            "junit_case_count": len(junit_cases),
            "passed": passed,
            "failed": failed,
            "skipped": int(suite.attrib.get("skipped", 0)),
            "groups": dict(sorted(groups.items())),
            "cases_by_step": {str(k): test_steps[k] for k in sorted(test_steps)},
        },
        "interface_coverage": {
            "covered": interface_report["covered_interfaces"],
            "total": interface_report["interface_count"],
            "percent": interface_report["coverage_percent"],
            "all_covered": interface_report["all_interfaces_covered"],
            "interfaces": [
                {
                    "id": item["id"],
                    "caller": item["caller"],
                    "callee": item["callee"],
                    "line": item["line"],
                    "covered": item["covered"],
                    "contexts": len(item["contexts"]),
                }
                for item in interface_report["interfaces"]
            ],
        },
        "module_coverage_note": (
            "The aggregate statement/branch report includes unrelated functions; "
            f"acceptance is measured by the {interface_total} call-site contexts above."
        ),
        "artifacts": {
            "test_matrix_csv": str((dossier / "bo_test_tich_hop.csv").relative_to(ROOT)),
            "junit": str(junit_path.relative_to(ROOT)),
            "pytest_log": str((dossier / "minh_chung" / "pytest.log").relative_to(ROOT)),
            "interface_coverage": str(coverage_path.relative_to(ROOT)),
        },
    }
    result_path = dossier / "result.json"
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def write_aggregate(results: dict[str, dict]) -> None:
    selected = read_csv(INTEGRATION / "cum_tich_hop.csv")
    output = INTEGRATION / "bao_cao_tong_hop.csv"
    fields = [
        "cluster_id", "root_module", "module_count", "tree_interface_count",
        "unit_evidence", "test_cases", "passed", "failed", "interface_coverage", "status",
    ]
    with output.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        for row in selected:
            result = results.get(row["cluster_id"])
            writer.writerow({
                "cluster_id": row["cluster_id"],
                "root_module": row["root_module"],
                "module_count": row["module_count"],
                "tree_interface_count": row["interface_call_count"],
                "unit_evidence": (
                    f"{result['unit_evidence']['proven_units']}/{result['unit_evidence']['required_units']}"
                    if result else "Chưa I8"
                ),
                "test_cases": result["integration_tests"]["junit_case_count"] if result else "",
                "passed": result["integration_tests"]["passed"] if result else "",
                "failed": result["integration_tests"]["failed"] if result else "",
                "interface_coverage": (
                    f"{result['interface_coverage']['covered']}/{result['interface_coverage']['total']}"
                    if result else ""
                ),
                "status": result["status"] if result else "Chưa triển khai I4–I8",
            })


def write_process_doc(results: dict[str, dict]) -> None:
    completed = sorted(results)
    pending = [row["cluster_id"] for row in read_csv(INTEGRATION / "cum_tich_hop.csv") if row["cluster_id"] not in results]
    rows = [
        "# Quy trình và tổng hợp kiểm thử tích hợp",
        "",
        "Tài liệu này tổng hợp phạm vi đã chạy; trạng thái không được suy rộng sang cụm chưa có minh chứng.",
        "",
        "## Trạng thái cụm",
        "",
        "| Cụm | Trạng thái | Test | Chỗ nối |",
        "|---|---|---:|---:|",
    ]
    for cluster, result in sorted(results.items()):
        rows.append(
            f"| {cluster} | {result['status']} | {result['integration_tests']['passed']}/"
            f"{result['integration_tests']['junit_case_count']} pass | "
            f"{result['interface_coverage']['covered']}/{result['interface_coverage']['total']} |"
        )
    for cluster in pending:
        rows.append(f"| {cluster} | Chưa có kết quả I4–I8 | — | — |")
    rows.extend([
        "",
        f"Cụm đã tổng hợp: {', '.join(completed) if completed else 'không có'}. Cụm còn lại: {', '.join(pending) if pending else 'không có'}.",
        "",
        "## Quy trình thực hiện",
        "",
        "1. I1 dựng đồ thị import và lời gọi trong thân hàm; I2 vẽ đồ thị tổng thể và ảnh cụm.",
        "2. I3 lập bằng chứng unit cho mọi hàm hai đầu chỗ nối; không dùng test có sẵn của pretalx làm bộ test dự án.",
        "3. I4 xác định thứ tự lắp từ trên xuống, cấu hình stub theo bước và lưu sơ đồ từng bước.",
        "4. I5 đặc tả tham số, kết quả, ngoại lệ và hiệu ứng phụ tại mỗi chỗ nối.",
        "5. I6 thiết kế nhóm L/G-TS/G-KQ/G-HU; sau mỗi bước lắp, chạy lại ca hồi quy của bước trước.",
        "6. I7 chạy pytest với coverage context theo test; lưu JUnit, log và đo từng dòng call-site.",
        "7. I8 đối chiếu CSV với JUnit, kiểm tra call-site, ảnh bước lắp và trạng thái stub; tạo result.json và bảng tổng hợp.",
        "",
        "## Kết quả và giới hạn",
        "",
        *[
            line
            for cluster, result in sorted(results.items())
            for line in (
                f"- {cluster}: {result['integration_tests']['passed']}/{result['integration_tests']['junit_case_count']} ca pass, "
                f"{result['integration_tests']['failed']} ca fail; phủ "
                f"{result['interface_coverage']['covered']}/{result['interface_coverage']['total']} call-site.",
                *([f"- {cluster} có ca fail; xem cột Phân tích trong CSV và chi tiết JUnit. Trạng thái báo cáo phản ánh kết quả chạy, không sửa mã sản phẩm."] if result['integration_tests']['failed'] else []),
            )
        ],
        "- Stub chỉ dùng cho module ngoài cụm và tác vụ có side effect; helper thuộc module đã lắp thật được chạy thật.",
        "- Coverage dòng/nhánh của nhiều module không thay thế tiêu chí phủ call-site bằng coverage context.",
        "",
        "Mỗi cụm có `result.json`, `phu_cho_noi.json`, bảng ca và minh chứng JUnit/log trong thư mục hồ sơ `integration_v2/Cx_*`; bảng CSV tổng hợp nằm tại `integration_v2/bao_cao_tong_hop.csv`.",
        "",
    ])
    (INTEGRATION / "QUY_TRINH_TICH_HOP.md").write_text("\n".join(rows), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", action="append", dest="clusters", help="Cluster ID; repeat for multiple clusters")
    args = parser.parse_args()
    clusters = args.clusters or ["C1"]
    results = {}
    for dossier in INTEGRATION.glob("C[1-4]_*"):
        path = dossier / "result.json"
        if not path.is_file():
            continue
        try:
            result = json.loads(path.read_text(encoding="utf-8"))
            results[result["cluster_id"]] = result
        except (OSError, KeyError, json.JSONDecodeError):
            continue
    results.update({cluster: build_cluster(cluster) for cluster in clusters})
    write_aggregate(results)
    write_process_doc(results)
    for cluster, result in results.items():
        print(f"{cluster}: {result['status']} — {result['integration_tests']['passed']}/{result['integration_tests']['junit_case_count']} tests, "
              f"{result['interface_coverage']['covered']}/{result['interface_coverage']['total']} interfaces")


if __name__ == "__main__":
    main()
