"""Verify I8 evidence consistency for a selected integration cluster."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def dossier_for(cluster: str) -> Path:
    paths = [path for path in INTEGRATION.glob(f"{cluster}_*") if path.is_dir()]
    if len(paths) != 1:
        raise SystemExit(f"Expected one dossier for {cluster}; found {len(paths)}")
    return paths[0]


def load_stub_config(dossier: Path, cluster: str):
    path = dossier / f"stubs_{cluster}.py"
    spec = importlib.util.spec_from_file_location(f"stubs_{cluster}_verify", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Cannot load stub map: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_stub_order(dossier: Path, cluster: str) -> list[str]:
    module = load_stub_config(dossier, cluster)
    issues = []
    members = {f"pretalx.{name}" for name in module.CLUSTER_MODULES}
    external = set(module.EXTERNAL_STUBS)
    for step in range(len(module.INSTALL_ORDER)):
        real = set(module.real_modules(step))
        stubbed = set(module.stubbed_modules(step))
        if real & stubbed or real | stubbed != set(module.CLUSTER_MODULES):
            issues.append(f"Step {step}: real/stubbed modules do not partition {cluster}")
        mappings = list(module.INTERFACE_STUBS.get(step, {}).values()) + list(module.BACK_EDGE_STUBS.get(step, {}).values())
        for target in mappings:
            target = target if target.startswith("pretalx.") else f"pretalx.{target}"
            if target in members and target.removeprefix("pretalx.") not in stubbed:
                issues.append(f"Step {step}: stub still targets installed module {target}")
            if target not in members and not any(
                ext == target or ext.startswith(target + ".") or target.startswith(ext.rsplit(".", 1)[0] + ".")
                for ext in external
            ):
                issues.append(f"Step {step}: unregistered external stub target {target}")
    return issues


def verify(cluster: str) -> dict:
    dossier = dossier_for(cluster)
    result = json.loads((dossier / "result.json").read_text(encoding="utf-8"))
    cases = read_csv(dossier / "bo_test_tich_hop.csv")
    suite = ET.parse(dossier / "minh_chung" / "junit.xml").getroot().find(".//testsuite")
    if suite is None:
        raise SystemExit("JUnit has no testsuite")
    junit_cases = suite.findall("testcase")
    junit_by_id = {case.attrib["name"].split("[")[-1].rstrip("]"): case for case in junit_cases}
    csv_by_id = {case["Test Case ID"]: case for case in cases}
    coverage = json.loads((dossier / "phu_cho_noi.json").read_text(encoding="utf-8"))
    checks = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    record("JUnit IDs equal test-case CSV", len(csv_by_id) == len(cases) and set(csv_by_id) == set(junit_by_id),
           f"CSV {len(cases)} rows; JUnit {len(junit_cases)} cases")
    mismatches = []
    for case_id in set(csv_by_id) & set(junit_by_id):
        row, junit_case = csv_by_id[case_id], junit_by_id[case_id]
        failed = junit_case.find("failure") is not None or junit_case.find("error") is not None
        expected = "Fail" if failed else "Pass"
        if row.get("Result", "").strip() != expected:
            mismatches.append(f"{case_id}: CSV={row.get('Result')} JUnit={expected}")
        if failed and not row.get("Phân tích", "").strip():
            mismatches.append(f"{case_id}: failure has no analysis")
    record("CSV outcomes and failure analysis match JUnit", not mismatches,
           "All outcomes agree" if not mismatches else "; ".join(mismatches))

    record("Every interface has coverage context", coverage.get("all_interfaces_covered", False)
           and coverage.get("covered_interfaces") == coverage.get("interface_count"),
           f"{coverage.get('covered_interfaces')}/{coverage.get('interface_count')} covered")
    missing_g = []
    for interface in coverage.get("interfaces", []):
        term = interface["callee"].split(".")[-1]
        if not any(term in row.get("Chỗ nối", "") and any(group.startswith("G-") for group in row.get("Nhóm", "").split(", ")) for row in cases):
            missing_g.append(interface["id"])
    record("Every interface has a G case", not missing_g,
           "All covered call-sites map to a G case" if not missing_g else f"Missing: {missing_g}")

    signatures: dict[str, set[int]] = {}
    malformed = []
    for case_id in csv_by_id:
        match = re.fullmatch(rf"{re.escape(cluster)}-B(\d+)-(.+)", case_id)
        if not match:
            malformed.append(case_id)
            continue
        step, signature = int(match.group(1)), match.group(2)
        signatures.setdefault(signature, set()).add(step)
    gaps = {name: sorted(set(range(min(steps), max(steps) + 1)) - steps)
            for name, steps in signatures.items() if steps and max(steps) - min(steps) + 1 != len(steps)}
    record("Cluster IDs and repeated regressions are consistent", not malformed and not gaps,
           "IDs are cluster-scoped and each repeated case runs at contiguous steps" if not malformed and not gaps else f"Malformed={malformed}; gaps={gaps}")

    step_count = len(load_stub_config(dossier, cluster).INSTALL_ORDER)
    svg_missing = [f"cum_{cluster}_buoc_{step}.svg" for step in range(step_count)
                   if not (dossier / f"cum_{cluster}_buoc_{step}.svg").is_file()]
    overview = INTEGRATION / "do_thi" / f"cum_{cluster}_trong_toan_do_thi.png"
    record("Graph evidence exists for every install step", not svg_missing and overview.is_file(),
           f"Missing step SVGs={svg_missing}; overview={overview.is_file()}")

    units = [row for row in read_csv(INTEGRATION / "don_vi" / "danh_sach_don_vi.csv") if cluster in row["cum"].split(";")]
    proven = [row for row in read_csv(INTEGRATION / "don_vi" / "chung_minh_don_vi.csv") if cluster in row["cum"].split(";")]
    unit_ids = {row["unit_id"] for row in units}
    proven_ids = {row["unit_id"] for row in proven}
    record("I3 evidence exists for every interface unit", unit_ids == proven_ids,
           f"{len(proven_ids)}/{len(unit_ids)} unit functions have evidence")

    stub_issues = check_stub_order(dossier, cluster)
    record("Stub map does not point into installed modules", not stub_issues,
           "Step mappings are consistent" if not stub_issues else "; ".join(stub_issues))

    report = {
        "cluster_id": cluster,
        "status": "PASS" if all(check["passed"] for check in checks) else "FAIL",
        "integration_test_outcome": result.get("status", "UNKNOWN"),
        "checks_passed": sum(check["passed"] for check in checks),
        "checks_total": len(checks),
        "checks": checks,
    }
    (dossier / "verify.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    clusters = [row["cluster_id"] for row in read_csv(INTEGRATION / "cum_tich_hop.csv")]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", required=True, choices=clusters)
    args = parser.parse_args()
    report = verify(args.cluster)
    for check in report["checks"]:
        print(f"{'PASS' if check['passed'] else 'FAIL'} {check['check']}: {check['detail']}")
    print(f"{report['cluster_id']}: evidence {report['status']}; integration tests {report['integration_test_outcome']} ({report['checks_passed']}/{report['checks_total']})")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
