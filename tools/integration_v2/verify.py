"""Verify the I8 acceptance checks for a completed integration cluster."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"
EDGE_TERMS = {
    "C1-IF-01": "can_delete_access_code",
    "C1-IF-02": "SubmissionError",
    "C1-IF-03": "speaker_by_email",
    "C1-IF-04": "build_trusted_mail",
    "C1-IF-05": "save_draft",
    "C1-IF-06": "send_draft",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def dossier_for(cluster: str) -> Path:
    paths = [path for path in INTEGRATION.glob(f"{cluster}_*") if path.is_dir()]
    if len(paths) != 1:
        raise SystemExit(f"Expected one dossier for {cluster}; found {len(paths)}")
    return paths[0]


def check_stub_order(dossier: Path) -> list[str]:
    path = dossier / "stubs_C1.py"
    spec = importlib.util.spec_from_file_location("cluster_stubs_for_verify", path)
    if spec is None or spec.loader is None:
        return [f"Cannot load stub map: {path}"]
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    issues = []
    members = {f"pretalx.{name}" for name in module.CLUSTER_MODULES}
    external = set(module.EXTERNAL_STUBS)
    for step in range(len(module.INSTALL_ORDER)):
        real = set(module.real_modules(step))
        stubbed = set(module.stubbed_modules(step))
        if real & stubbed or real | stubbed != set(module.CLUSTER_MODULES):
            issues.append(f"Step {step}: real/stubbed modules do not partition C1")
        for target in module.INTERFACE_STUBS.get(step, {}).values():
            target = target if target.startswith("pretalx.") else f"pretalx.{target}"
            if target in members and target.removeprefix("pretalx.") not in stubbed:
                issues.append(f"Step {step}: interface stub still targets installed {target}")
        for target in module.BACK_EDGE_STUBS.get(step, {}).values():
            target = target if target.startswith("pretalx.") else f"pretalx.{target}"
            if target in members and target.removeprefix("pretalx.") not in stubbed:
                issues.append(f"Step {step}: back-edge stub still targets installed {target}")
            if target not in members and not any(
                external_target == target or external_target.startswith(target + ".")
                for external_target in external
            ):
                issues.append(f"Step {step}: unregistered external stub target {target}")
    return issues


def verify(cluster: str) -> dict:
    dossier = dossier_for(cluster)
    result_path = dossier / "result.json"
    if not result_path.is_file():
        raise SystemExit(f"Missing result.json; run build_reports.py first: {result_path}")
    result = json.loads(result_path.read_text(encoding="utf-8"))
    cases = read_csv(dossier / "bo_test_tich_hop.csv")
    junit_path = dossier / "minh_chung" / "junit.xml"
    suite = ET.parse(junit_path).getroot().find(".//testsuite")
    junit_cases = suite.findall("testcase") if suite is not None else []
    junit_ids = {case.attrib["name"].split("[")[-1].rstrip("]") for case in junit_cases}
    csv_ids = [case["Test Case ID"] for case in cases]
    coverage = json.loads((dossier / "phu_cho_noi.json").read_text(encoding="utf-8"))

    checks = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    record("JUnit equals test-case CSV", len(csv_ids) == len(set(csv_ids)) and set(csv_ids) == junit_ids,
           f"CSV {len(csv_ids)} rows; JUnit {len(junit_cases)} cases")
    no_failure = suite is not None and int(suite.attrib.get("failures", 0)) == 0 and int(suite.attrib.get("errors", 0)) == 0
    record("All executed tests passed", no_failure and all(case["Result"] == "Pass" for case in cases),
           f"{len(junit_cases)} executed; failures={suite.attrib.get('failures') if suite is not None else 'unknown'}")
    record("Every interface has coverage context", coverage.get("all_interfaces_covered", False)
           and coverage.get("covered_interfaces") == coverage.get("interface_count"),
           f"{coverage.get('covered_interfaces')}/{coverage.get('interface_count')} covered")

    missing_g = []
    for interface in coverage.get("interfaces", []):
        term = EDGE_TERMS.get(interface["id"], interface["callee"].split(".")[-1])
        if not any(term in case["Chỗ nối"] and any(group.startswith("G-") for group in case["Nhóm"].split(", ")) for case in cases):
            missing_g.append(interface["id"])
    record("Every interface has a G case", not missing_g,
           "All six call-sites map to at least one G case" if not missing_g else f"Missing: {missing_g}")

    missing_steps = []
    ids = set(csv_ids)
    for step in range(7):
        required = {f"C1-B{step}-L-01", f"C1-B{step}-G-KQ-01"}
        if step >= 2:
            required |= {f"C1-B{step}-G-HU-01", f"C1-B{step}-G-KQ-02", f"C1-B{step}-G-KQ-03"}
        if step >= 3:
            required |= {f"C1-B{step}-G-TS-01", f"C1-B{step}-G-TS-02"}
        if step in (3, 4):
            required.add(f"C1-B{step}-G-KQ-04")
        if step >= 5:
            required |= {f"C1-B{step}-G-KQ-05", f"C1-B{step}-G-KQ-06"}
        if not required.issubset(ids):
            missing_steps.append({"step": step, "missing": sorted(required - ids)})
    record("Regression cases exist at every applicable step", not missing_steps,
           "All prior applicable case groups recur at later installation steps" if not missing_steps else str(missing_steps))

    svg_missing = [str(dossier / f"cum_C1_buoc_{step}.svg") for step in range(7) if not (dossier / f"cum_C1_buoc_{step}.svg").is_file()]
    graph_snapshot = INTEGRATION / "do_thi" / f"cum_{cluster}_trong_toan_do_thi.png"
    record("Graph evidence exists for every step", not svg_missing and graph_snapshot.is_file(),
           "All seven step SVGs and cluster overview image exist" if not svg_missing and graph_snapshot.is_file() else f"Missing step SVGs={svg_missing}; overview={graph_snapshot.is_file()}")

    unit_list = [row for row in read_csv(INTEGRATION / "don_vi" / "danh_sach_don_vi.csv") if cluster in row["cum"].split(";")]
    unit_proofs = [row for row in read_csv(INTEGRATION / "don_vi" / "chung_minh_don_vi.csv") if cluster in row["cum"].split(";")]
    expected_units = {row["unit_id"] for row in unit_list}
    proven_units = {row["unit_id"] for row in unit_proofs}
    record("I3 evidence exists for every interface unit", expected_units == proven_units,
           f"{len(proven_units)}/{len(expected_units)} unit functions have evidence")

    stub_issues = check_stub_order(dossier)
    record("Stub map does not point into installed modules", not stub_issues,
           "Step mappings are consistent" if not stub_issues else "; ".join(stub_issues))

    all_pass = all(check["passed"] for check in checks)
    report = {
        "cluster_id": cluster,
        "status": "PASS" if all_pass and result.get("status") == "PASS" else "FAIL",
        "checks_passed": sum(check["passed"] for check in checks),
        "checks_total": len(checks),
        "checks": checks,
    }
    output = dossier / "verify.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", required=True, choices=["C1", "C2", "C3", "C4"])
    args = parser.parse_args()
    report = verify(args.cluster)
    for check in report["checks"]:
        print(f"{'PASS' if check['passed'] else 'FAIL'} {check['check']}: {check['detail']}")
    print(f"{report['cluster_id']}: {report['status']} ({report['checks_passed']}/{report['checks_total']})")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
