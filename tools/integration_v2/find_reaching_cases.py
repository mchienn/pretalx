"""List unit-test cases that are candidates for L (reused) cases per cluster."""

from __future__ import annotations

import argparse
import ast
import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def test_functions(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    return [node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")]


def candidates(cluster: str) -> list[dict[str, str]]:
    cluster_row = next(row for row in read_csv(INTEGRATION / "cum_tich_hop.csv") if row["cluster_id"] == cluster)
    pairs = {tuple(edge.split("->", 1)) for edge in cluster_row["tree_edges"].split(";") if "->" in edge}
    calls = [
        row for row in read_csv(INTEGRATION / "do_thi" / "loi_goi_cho_noi.csv")
        if (row["source_module"], row["target_module"]) in pairs and row["caller_qualname"] != "<module>"
    ]
    units = [row for row in read_csv(INTEGRATION / "don_vi" / "danh_sach_don_vi.csv") if cluster in row["cum"].split(";")]
    unit_lookup = {(row["module"], row["qualified_name"]): row for row in units}
    output = []
    for call in calls:
        unit = unit_lookup.get((call["source_module"], call["caller_qualname"]))
        if not unit:
            continue
        test_path = ROOT / unit["test_hop_den"].replace("/", "\\")
        for function in test_functions(test_path):
            output.append({
                "cluster": cluster,
                "interface": f"{call['source_module']}.{call['caller_qualname']} -> {call['target_module']}.{call['target_symbol']}",
                "line": call["line"],
                "unit_id": unit["unit_id"],
                "unit_test_file": unit["test_hop_den"],
                "candidate_test_function": function,
                "review": "Candidate only: confirm this test executes the call-site before using as L",
            })
    return output


def main() -> None:
    clusters = [row["cluster_id"] for row in read_csv(INTEGRATION / "cum_tich_hop.csv")]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", choices=clusters, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    dossier = next(path for path in INTEGRATION.glob(f"{args.cluster}_*") if path.is_dir())
    output = args.output or dossier / "reaching_cases.csv"
    results = candidates(args.cluster)
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["cluster", "interface", "line", "unit_id", "unit_test_file", "candidate_test_function", "review"]
    with output.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    print(f"{args.cluster}: {len(results)} candidate L test functions -> {output}")


if __name__ == "__main__":
    main()
