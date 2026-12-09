#!/usr/bin/env python3
"""Step I3a: list the units that sit on the interfaces (chỗ nối) of the 4 clusters.

For every tree edge A -> B of every selected cluster (integration_v2/summary.json),
take each call made from inside a function of module A to a name imported from B
(do_thi/loi_goi_cho_noi.csv). Both ends of such a call are units that must be fully
unit-tested before integration (plan, mục 5):

  * the caller function in A (top-down step 0 tests it with B stubbed);
  * the callee in B when it is a pretalx function/method, or the ``__init__`` of a
    pretalx class that defines one.

Callees that are not pretalx functions (classes without their own ``__init__`` such
as exceptions and Django models, Django signals, ORM managers) are written to
``khong_phai_don_vi.csv`` with the reason.

Units already in the 400 v2 units keep their V2 id and are copied (folder sao_chep_tu_v2/);
the other units get ids IU-001... in sorted (module, qualified_name) order and get a new
unit test suite (folder sinh_moi/).

Outputs (integration_v2/don_vi/): danh_sach_don_vi.csv, khong_phai_don_vi.csv
"""

from __future__ import annotations

import ast
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "whitebox"))
sys.path.insert(0, str(ROOT / "tools" / "integration_v2"))

import don_vi_cfg  # noqa: E402
import wb_units  # noqa: E402
from select_clusters import function_qualnames  # noqa: E402

IV2 = ROOT / "integration_v2"
OUT = IV2 / "don_vi"
V2_CSV = ROOT / "reports" / "unitv2" / "unitv2_400.csv"


def slug(name: str) -> str:
    return name.replace(".", "_").replace("__", "_").strip("_")


def find_def(path: Path, qualname: str) -> ast.AST:
    _, tree = wb_units.parse_file(path)
    for qn, node in wb_units._definitions(tree):
        if qn == qualname:
            return node
    raise LookupError(f"{qualname} not found in {path}")


def make_unit(uid: str, source_file: str, qualname: str) -> wb_units.Unit:
    node = find_def(ROOT / source_file, qualname)
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return wb_units.Unit(
        uid=uid,
        name=qualname,
        source_file=source_file,
        csv_start=node.lineno,
        csv_end=node.end_lineno,
        cc=0,
        node=node,
        start=start,
        def_line=node.lineno,
        end=node.end_lineno,
    )


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    summary = json.loads((IV2 / "summary.json").read_text(encoding="utf-8"))
    clusters = summary["cluster_selection"]["selected_clusters"]
    with (IV2 / "do_thi" / "modules.csv").open(encoding="utf-8", newline="") as f:
        paths = {r["module"]: r["file_path"] for r in csv.DictReader(f)}
    with (IV2 / "do_thi" / "loi_goi_cho_noi.csv").open(encoding="utf-8-sig", newline="") as f:
        calls = list(csv.DictReader(f))
    with V2_CSV.open(encoding="utf-8-sig", newline="") as f:
        v2 = {
            (r["module"].removeprefix("pretalx."), r["qualified_name"]): r["unit_id"]
            for r in csv.DictReader(f)
        }

    funcs: dict[str, set[str]] = {}

    def funcs_of(module: str) -> set[str]:
        if module not in funcs:
            funcs[module] = function_qualnames(ROOT / paths[module])
        return funcs[module]

    # (module, qualname) -> info
    units: dict[tuple[str, str], dict] = {}
    not_units: list[dict] = []

    def add(module: str, qualname: str, role: str, cid: str, link: str) -> None:
        u = units.setdefault(
            (module, qualname),
            {"roles": set(), "clusters": set(), "links": set()},
        )
        u["roles"].add(role)
        u["clusters"].add(cid)
        u["links"].add(link)

    for c in clusters:
        cid = c["cluster_id"]
        tree_edges = {(e["source"], e["target"]) for e in c["tree_edges"]}
        for x in calls:
            src, tgt = x["source_module"], x["target_module"]
            if (src, tgt) not in tree_edges:
                continue
            caller = x["caller_qualname"]
            if caller not in funcs_of(src):
                continue  # module-level or class-body call: not an interface
            sym = x["target_symbol"]
            link = f"{cid}: {src}.{caller} -> {tgt}.{sym} (L{x['line']})"
            add(src, caller, "goi", cid, link)
            if sym in funcs_of(tgt):
                add(tgt, sym, "duoc_goi", cid, link)
            elif f"{sym}.__init__" in funcs_of(tgt):
                add(tgt, f"{sym}.__init__", "duoc_goi", cid, link)
            else:
                head = sym.split(".")[0]
                reason = (
                    "Gọi phương thức của tín hiệu Django / ORM (không phải hàm của pretalx)"
                    if "." in sym
                    else "Lớp không tự định nghĩa __init__ (khởi tạo do lớp cha Django/Python thực hiện)"
                )
                not_units.append(
                    {
                        "cluster_id": cid,
                        "caller": f"{src}.{caller}",
                        "target": f"{tgt}.{sym}",
                        "line": x["line"],
                        "target_symbol_root": head,
                        "ly_do": reason,
                        "xu_ly": "Không có đơn vị để kiểm thử đơn vị; chỗ nối này vẫn được kiểm ở bước tích hợp",
                    }
                )

    new_keys = sorted(k for k in units if k not in v2)
    new_ids = {k: f"IU-{i:03d}" for i, k in enumerate(new_keys, 1)}

    rows = []
    for key in sorted(units, key=lambda k: (k not in v2, v2.get(k) or new_ids[k])):
        module, qualname = key
        info = units[key]
        source_file = paths[module]
        if key in v2:
            uid, origin = v2[key], "sao_chep_tu_v2"
        else:
            uid, origin = new_ids[key], "sinh_moi"
        unit = make_unit(uid, source_file, qualname)
        cfg, _, alt = don_vi_cfg.build(unit)
        uid_file = uid.replace("-", "_")
        roles = info["roles"]
        rows.append(
            {
                "unit_id": uid,
                "nguon": origin,
                "module": module,
                "qualified_name": qualname,
                "source_file": source_file,
                "line_start": unit.def_line,
                "line_end": unit.end,
                "vg": cfg["vg"],
                "c2_branches": len(cfg["branch_arcs"]),
                "cau_hinh_coverage": "khong_loai_noqa" if alt else "pretalx",
                "vai_tro": "ca_hai" if len(roles) == 2 else next(iter(roles)),
                "cum": ";".join(sorted(info["clusters"])),
                "cho_noi": " | ".join(sorted(info["links"])),
                "thu_muc": f"integration_v2/don_vi/{origin}/{uid}",
                "test_hop_den": f"kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_{uid_file}_{slug(qualname)}.py",
                "test_c2": f"kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_{uid_file}_{slug(qualname)}.py",
            }
        )

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "danh_sach_don_vi.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with (OUT / "khong_phai_don_vi.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(not_units[0]))
        w.writeheader()
        w.writerows(not_units)

    by_origin = defaultdict(int)
    for r in rows:
        by_origin[r["nguon"]] += 1
    print(
        f"Units on interfaces: {len(rows)} (sao_chep_tu_v2={by_origin["sao_chep_tu_v2"]}, sinh_moi={by_origin["sinh_moi"]}); "
        f"non-unit callees: {len(not_units)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
