"""Measure selected cluster call-sites from coverage.py test contexts.

The cluster tree is read from ``cum_tich_hop.csv`` and call locations from
``do_thi/loi_goi_cho_noi.csv``. The cluster's ``stubs_Cx.py`` supplies the
module installation order; no call-site or test name is hard-coded here.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

from coverage import CoverageData


ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_stub_config(cluster: str):
    dossiers = [path for path in INTEGRATION.glob(f"{cluster}_*") if path.is_dir()]
    if len(dossiers) != 1:
        raise SystemExit(f"Expected one dossier for {cluster}; found {len(dossiers)}")
    path = dossiers[0] / f"stubs_{cluster}.py"
    spec = importlib.util.spec_from_file_location(f"stubs_{cluster}_coverage", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Cannot load cluster stub config: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return dossiers[0], module


def interface_calls(cluster: str) -> list[dict[str, str]]:
    selection = next(
        (row for row in read_csv(INTEGRATION / "cum_tich_hop.csv") if row["cluster_id"] == cluster),
        None,
    )
    if selection is None:
        raise SystemExit(f"Cluster is not in cum_tich_hop.csv: {cluster}")
    tree_pairs = {
        tuple(edge.split("->", 1))
        for edge in selection["tree_edges"].split(";")
        if "->" in edge
    }
    calls = []
    for call in read_csv(INTEGRATION / "do_thi" / "loi_goi_cho_noi.csv"):
        pair = (call["source_module"], call["target_module"])
        if pair not in tree_pairs or call["caller_qualname"] == "<module>":
            continue
        calls.append(call)
    return calls


def contexts_at(data: CoverageData, source: Path, line: int) -> list[str]:
    target = source.resolve()
    measured = next(
        (path for path in data.measured_files() if Path(path).resolve() == target),
        None,
    )
    return sorted(data.contexts_by_lineno(measured).get(line, set())) if measured else []


def inspect_cluster(cluster: str, coverage_file: Path) -> dict:
    dossier, stub_config = load_stub_config(cluster)
    data = CoverageData(basename=str(coverage_file))
    data.read()
    module_order = list(stub_config.INSTALL_ORDER)
    interfaces = []
    for index, call in enumerate(interface_calls(cluster), start=1):
        target_module = call["target_module"]
        if target_module not in module_order:
            raise SystemExit(f"Call target is not in {cluster} install order: {target_module}")
        real_from_step = module_order.index(target_module)
        source = ROOT / "src" / "pretalx" / Path(*call["source_module"].split("."))
        source = source.with_suffix(".py")
        contexts = contexts_at(data, source, int(call["line"]))
        eligible = []
        for context in contexts:
            match = re.search(rf"\[{re.escape(cluster)}-B(\d+)-", context)
            if match and int(match.group(1)) >= real_from_step:
                eligible.append(context.removesuffix("|run"))
        interfaces.append(
            {
                "id": f"{cluster}-IF-{index:02d}",
                "caller": f"{call['source_module']}.{call['caller_qualname']}",
                "callee": f"{target_module}.{call['target_symbol']}",
                "source": str(source.relative_to(ROOT)).replace("\\", "/"),
                "line": int(call["line"]),
                "real_from_step": real_from_step,
                "covered": bool(eligible),
                "contexts": eligible,
            }
        )
    passed = sum(item["covered"] for item in interfaces)
    return {
        "cluster": cluster,
        "coverage_file": str(coverage_file),
        "interface_count": len(interfaces),
        "covered_interfaces": passed,
        "coverage_percent": round(100 * passed / len(interfaces), 1) if interfaces else 0.0,
        "all_interfaces_covered": bool(interfaces) and passed == len(interfaces),
        "interfaces": interfaces,
        "dossier": str(dossier.relative_to(ROOT)).replace("\\", "/"),
    }


def main() -> int:
    clusters = [row["cluster_id"] for row in read_csv(INTEGRATION / "cum_tich_hop.csv")]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=clusters, required=True)
    parser.add_argument("--coverage-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = inspect_cluster(args.cluster, args.coverage_file)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{report['cluster']}: {report['covered_interfaces']}/{report['interface_count']} interface call-sites covered")
    if not report["all_interfaces_covered"]:
        for item in report["interfaces"]:
            if not item["covered"]:
                print(f"MISSING {item['id']} line {item['line']}: {item['caller']} -> {item['callee']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
