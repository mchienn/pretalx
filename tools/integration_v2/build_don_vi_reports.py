#!/usr/bin/env python3
"""Step I3d: documents and summary of the unit evidence for the 42 interface units.

Reads only what earlier steps produced:
  * danh_sach_don_vi.csv (I3a), cfg of each unit (don_vi_cfg.py);
  * the test files: every test function has a docstring
      black-box: ``Kỹ thuật | Biến / Vùng | Precondition | Input | EO``
      C2:        ``Nhánh mục tiêu | Input | EO``
  * minh_chung/junit_*.xml and the coverage data of run_don_vi_tests.py (I3c).

Writes, for each new unit (sinh_moi/IU-xxx/):
  * bo_test_hop_den.md/.csv: mục 1 (biên) and mục 2 (phân hoạch) grouped from the
    test docstrings, mục 3 one row per executed test with RO/Result from junit;
  * bo_test_c2.md/.csv: per executed test the CFG path rebuilt from the arcs that
    coverage.py measured (the same method as v2 step 8.1) and the branches covered.
For every unit (copied and new): ket_qua.json (results of this run).
Summary: integration_v2/don_vi/chung_minh_don_vi.csv and README.md.

Copied v2 dossiers keep their own bo_test_*.md/.csv unchanged (see sao_chep.json).
"""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "whitebox"))
sys.path.insert(0, str(ROOT / "tools" / "integration_v2"))

import don_vi_cfg  # noqa: E402
import rebuild_unitv2_c2_docs as v2docs  # noqa: E402
from list_interface_units import make_unit  # noqa: E402
from wb_cfg import EXIT  # noqa: E402

DON_VI = ROOT / "integration_v2" / "don_vi"
EVIDENCE = DON_VI / "minh_chung"
COV_MAIN = ROOT / ".wb_cache" / ".coverage_i3_c2"
COV_ALT = ROOT / ".wb_cache" / ".coverage_i3_c2_khong_loai_noqa"


def md(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def load_junit(*paths: Path) -> dict[str, list[dict]]:
    """{test file stem: [{name, base, param, result, message}]} in execution order."""
    out: dict[str, list[dict]] = defaultdict(list)
    for path in paths:
        if not path.is_file():
            continue
        for tc in ET.parse(path).getroot().iter("testcase"):
            stem = tc.attrib["classname"].split(".")[-1]
            name = tc.attrib["name"]
            base = name.split("[", 1)[0]
            bad = tc.find("failure")
            if bad is None:
                bad = tc.find("error")
            msg = ""
            if bad is not None:
                msg = (bad.attrib.get("message") or bad.text or "").strip().splitlines()[0][:200]
            out[stem].append({
                "name": name, "base": base,
                "param": name[len(base) + 1:-1] if "[" in name else "",
                "result": "Fail" if bad is not None else "Pass", "message": msg,
            })
    return out


def docstrings(py: Path) -> dict[str, str]:
    tree = ast.parse(py.read_text(encoding="utf-8"))
    return {
        n.name: " ".join((ast.get_docstring(n) or "").split())
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")
    }


def fields(doc: str, n: int, test: str) -> list[str]:
    parts = [p.strip() for p in doc.split(" | ")]
    if len(parts) != n:
        raise ValueError(f"{test}: docstring must have {n} fields separated by ' | ', got {len(parts)}")
    return parts


# ---------------------------------------------------------------- black-box


def bb_rows(uid: str, py: Path, runs: list[dict]) -> list[dict]:
    docs = docstrings(py)
    rows = []
    for i, r in enumerate(runs, 1):
        tech, var, pre, inp, eo = fields(docs[r["base"]], 5, r["name"])
        if r["param"]:
            var = f"{var} [tham số: {r['param']}]"
        rows.append({
            "id": f"{uid}-BB-{i:02d}", "test": r["name"], "ky_thuat": tech, "bien": var,
            "pre": pre, "input": inp, "eo": eo,
            "ro": "Đúng như kết quả mong đợi" if r["result"] == "Pass" else r["message"],
            "result": r["result"],
        })
    return rows


def split_var(text: str) -> tuple[str, str]:
    for sep in (": ", " = "):
        if sep in text:
            a, b = text.split(sep, 1)
            return a.strip(), b.strip()
    return text, ""


def write_bb(row: dict, u_dir: Path, rows: list[dict], module_doc: str) -> None:
    uid = row["unit_id"]
    bva: OrderedDict[str, list[str]] = OrderedDict()
    ect: OrderedDict[str, list[str]] = OrderedDict()
    for r in rows:
        var, val = split_var(r["bien"])
        target = bva if r["ky_thuat"] in ("Biên", "Cận biên") else ect
        target.setdefault(var, [])
        if val and val not in target[var]:
            target[var].append(val)
    lines = [
        f"# Kiểm thử Hộp đen — {uid} (`{row['qualified_name']}`)",
        "",
        f"- **File nguồn:** `{row['source_file']}` (dòng {row['line_start']}–{row['line_end']})",
        f"- **File test:** `{row['test_hop_den']}`",
        "- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)",
        "- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring"
        " của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ"
        " `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.",
        "",
        "## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)",
        "",
        module_doc,
        "",
        "## 1. Phân tích giá trị biên (Biên mạnh & cận biên)",
        "",
    ]
    if bva:
        lines += ["| Biến đầu vào | Điểm biên / cận biên đã xét |", "|---|---|"]
        lines += [f"| {md(k)} | {md('; '.join(v))} |" for k, v in bva.items()]
    else:
        lines.append("Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.")
    lines += [
        "",
        "## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)",
        "",
        "| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |",
        "|---|---|",
    ]
    lines += [f"| {md(k)} | {md('; '.join(v) or '—')} |" for k, v in ect.items()]
    passed = sum(r["result"] == "Pass" for r in rows)
    lines += [
        "",
        f"## 3. Bảng Test Case Hộp đen ({len(rows)} ca chạy, {passed} Pass, {len(rows) - passed} Fail)",
        "",
        "| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |",
        "|---|---|---|---|---|---|---|---|",
    ]
    lines += [
        f"| `{r['id']}` | {md(r['ky_thuat'])} | {md(r['bien'])} | {md(r['pre'])} | {md(r['input'])} | {md(r['eo'])} | {md(r['ro'])} | **{r['result']}** |"
        for r in rows
    ]
    (u_dir / "bo_test_hop_den.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (u_dir / "bo_test_hop_den.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Test Case ID", "Test", "Kỹ thuật", "Biến / Vùng / Biên", "Precondition", "Input", "EO", "RO", "Result"])
        for r in rows:
            w.writerow([r["id"], r["test"], r["ky_thuat"], r["bien"], r["pre"], r["input"], r["eo"], r["ro"], r["result"]])


# ---------------------------------------------------------------- white-box


def arcs_by_test(index: dict, unit, parser, stem: str) -> dict[str, set]:
    by_ctx = index.get(str(unit.path.resolve()).lower(), {})
    out: dict[str, set] = {}
    for ctx_name, raw in by_ctx.items():
        if stem not in ctx_name:
            continue
        tname = ctx_name.split("::")[-1].split("|")[0]
        out.setdefault(tname, set()).update(
            (a, EXIT if b < 0 else b) for a, b in parser.translate_arcs(raw)
        )
    return out


def unit_statements(unit, parser) -> set[int]:
    return {ln for ln in parser.statements if unit.def_line < ln <= unit.end}


def c2_rows(uid, unit, cfg, per_test, runs, docs):
    branch = {(a["from"], a["to"]): a for a in cfg["branch_arcs"]}
    rows, covered, lines_hit = [], set(), set()
    for i, r in enumerate(runs, 1):
        arcs = per_test.get(r["name"], set())
        hit = [branch[k] for k in branch if k in arcs]
        covered |= {k for k in branch if k in arcs}
        lines_hit |= {x for a in arcs for x in a if isinstance(x, int) and x > 0}
        paths = v2docs._reconstruct_valid_cfg_paths(cfg, arcs) if arcs else []
        target, inp, eo = fields(docs[r["base"]], 3, r["name"]) if docs else ("", "", "")
        rows.append({
            "id": f"{uid}-WB-{i:02d}", "path_id": f"P{i}", "test": r["name"],
            "path": " ; ".join(" → ".join(p) for p in paths) or "—",
            "arcs": "; ".join(
                f"L{a['from']}→{'thoát hàm' if a['to'] == EXIT else 'L' + str(a['to'])} ({a['label']})" for a in hit
            ) or "— (không có nhánh đo được)",
            "target": target, "input": inp, "eo": eo, "result": r["result"],
        })
    return rows, covered, lines_hit


def write_c2(row, u_dir, unit, cfg, alt, rows, covered, stmt_hit, stmt_total):
    uid = row["unit_id"]
    total = len(cfg["branch_arcs"])
    c2 = f"{len(covered)}/{total} ({100.0 * len(covered) / total:.1f}%)" if total else "0/0 (không có nhánh đo được)"
    lines = [
        f"# {uid} · `{row['qualified_name']}` — Bộ test Hộp trắng (C2)",
        "",
        f"- Source File: `{row['source_file']}` (dòng {row['line_start']}–{row['line_end']})",
        f"- Test File: `{row['test_c2']}`",
        f"- CFG: [cfg.txt](./cfg.txt) (`N = {cfg['nodes']}`, `E = {cfg['edge_count']}`, `V(G) = {cfg['vg']}`, `C2 = {c2}`)",
        f"- Phủ câu lệnh của hàm: {stmt_hit}/{stmt_total}",
        f"- Cấu hình coverage: {'`coverage_khong_loai_noqa.toml` (cấu hình pretalx loại cả hàm này)' if alt else 'của pretalx (`pyproject.toml`)'}",
        f"- Số ca kiểm thử thực tế: **{len(rows)} ca**",
        "- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2),"
        " không do người hay AI tự viết.",
        "",
        "## 1. Đường đi kiểm thử",
        "",
        "| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |",
        "|---|---|---|---|",
    ]
    lines += [f"| {r['path_id']} | {r['id']} | `{md(r['path'])}` | {md(r['arcs'])} |" for r in rows]
    lines += [
        "",
        "## 2. Bảng Test Case Hộp trắng (C2)",
        "",
        "| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |",
        "|---|---|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {r['id']} | {r['path_id']} | `{md(r['test'])}` | {md(r['target'])} | {md(r['input'])} | {md(r['eo'])} | {md(r['arcs'])} | {r['result']} |"
        for r in rows
    ]
    missing = [a for a in cfg["branch_arcs"] if (a["from"], a["to"]) not in covered]
    if missing:
        lines += ["", "## 3. Nhánh chưa phủ", ""]
        lines += [f"- L{a['from']}→{'thoát hàm' if a['to'] == EXIT else 'L' + str(a['to'])} ({a['label']})" for a in missing]
    (u_dir / "bo_test_c2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (u_dir / "bo_test_c2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Test Case ID", "Path", "Test", "Test Path", "Nhánh mục tiêu", "Input", "EO", "Nhánh phủ", "Result"])
        for r in rows:
            w.writerow([r["id"], r["path_id"], r["test"], r["path"], r["target"], r["input"], r["eo"], r["arcs"], r["result"]])


# ---------------------------------------------------------------- main


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    with (DON_VI / "danh_sach_don_vi.csv").open(encoding="utf-8", newline="") as f:
        units = list(csv.DictReader(f))
    bb_junit = load_junit(EVIDENCE / "junit_hop_den.xml")
    c2_junit_main = load_junit(EVIDENCE / "junit_c2.xml")
    c2_junit_alt = load_junit(EVIDENCE / "junit_c2_khong_loai_noqa.xml")
    base_dir = ROOT / "kiemthu_tests"
    index_main = v2docs._load_all_contexts_sqlite(COV_MAIN, base_dir)
    index_alt = v2docs._load_all_contexts_sqlite(COV_ALT, base_dir) if COV_ALT.is_file() else {}

    summary = []
    for row in units:
        uid = row["unit_id"]
        u_dir = ROOT / row["thu_muc"]
        unit = make_unit(uid, row["source_file"], row["qualified_name"])
        cfg, parser, alt = don_vi_cfg.build(unit)
        bb_py, c2_py = ROOT / row["test_hop_den"], ROOT / row["test_c2"]
        bb_runs = bb_junit.get(bb_py.stem, [])
        c2_runs = (c2_junit_alt if alt else c2_junit_main).get(c2_py.stem, [])
        if not bb_runs or not c2_runs:
            raise SystemExit(f"{uid}: no executed tests in junit (run run_don_vi_tests.py first)")

        per_test = arcs_by_test(index_alt if alt else index_main, unit, parser, c2_py.stem)
        new = row["nguon"] == "sinh_moi"
        c2_docs = docstrings(c2_py) if new else {}
        rows_c2, covered, lines_hit = c2_rows(uid, unit, cfg, per_test, c2_runs, c2_docs)
        stmts = unit_statements(unit, parser)
        stmt_hit = len(stmts & lines_hit)
        if new:
            rows_bb = bb_rows(uid, bb_py, bb_runs)
            module_doc = ast.get_docstring(ast.parse(bb_py.read_text(encoding="utf-8"))) or ""
            write_bb(row, u_dir, rows_bb, module_doc)
            write_c2(row, u_dir, unit, cfg, alt, rows_c2, covered, stmt_hit, len(stmts))

        bb_pass = sum(r["result"] == "Pass" for r in bb_runs)
        c2_pass = sum(r["result"] == "Pass" for r in c2_runs)
        total = len(cfg["branch_arcs"])
        result = {
            "unit_id": uid,
            "nguon": row["nguon"],
            "qualified_name": row["qualified_name"],
            "source_file": row["source_file"],
            "cum": row["cum"].split(";"),
            "vai_tro": row["vai_tro"],
            "test_files": {"hop_den": row["test_hop_den"], "c2": row["test_c2"]},
            "cau_hinh_coverage": "coverage_khong_loai_noqa.toml" if alt else "pyproject.toml (pretalx)",
            "hop_den": {"total": len(bb_runs), "passed": bb_pass, "failed": len(bb_runs) - bb_pass,
                        "failed_cases": [r["name"] for r in bb_runs if r["result"] != "Pass"]},
            "c2": {"pytest_total": len(c2_runs), "pytest_passed": c2_pass, "vg": cfg["vg"],
                   "covered_branches": len(covered), "total_branches": total,
                   "c2_pct": round(100.0 * len(covered) / total, 1) if total else None,
                   "statements_hit": stmt_hit, "statements_total": len(stmts)},
        }
        (u_dir / "ket_qua.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary.append(result)

    write_summary(summary)
    return 0


def write_summary(summary: list[dict]) -> None:
    cols = ["unit_id", "nguon", "cum", "vai_tro", "ham", "hop_den_pass", "hop_den_total",
            "c2_nhanh_phu", "c2_tong_nhanh", "c2_pct", "cau_lenh_phu", "cau_lenh_tong", "cau_hinh_coverage", "ho_so"]
    with (DON_VI / "chung_minh_don_vi.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for s in summary:
            w.writerow([s["unit_id"], s["nguon"], ";".join(s["cum"]), s["vai_tro"],
                        s["qualified_name"], s["hop_den"]["passed"], s["hop_den"]["total"],
                        s["c2"]["covered_branches"], s["c2"]["total_branches"],
                        "" if s["c2"]["c2_pct"] is None else s["c2"]["c2_pct"],
                        s["c2"]["statements_hit"], s["c2"]["statements_total"],
                        s["cau_hinh_coverage"], f"{s['nguon']}/{s['unit_id']}"])

    bb_t = sum(s["hop_den"]["total"] for s in summary)
    bb_p = sum(s["hop_den"]["passed"] for s in summary)
    br_c = sum(s["c2"]["covered_branches"] for s in summary)
    br_t = sum(s["c2"]["total_branches"] for s in summary)
    n_new = sum(s["nguon"] == "sinh_moi" for s in summary)
    lines = [
        "# Bước I3 — Chứng minh các đơn vị trên chỗ nối đã được kiểm thử đơn vị",
        "",
        "Kế hoạch mục 5: mọi hàm nằm hai đầu một chỗ nối của 4 cụm phải có đủ bộ test đơn vị"
        " (đặc tả → hộp đen → C2). Không dùng bộ test có sẵn của pretalx.",
        "",
        "## Tổ chức thư mục",
        "",
        "| Đường dẫn | Nội dung |",
        "|---|---|",
        "| `danh_sach_don_vi.csv` | 42 đơn vị trên chỗ nối, cụm, vai trò (gọi / được gọi), lời gọi qua chỗ nối, nơi đặt hồ sơ và test |",
        "| `khong_phai_don_vi.csv` | Các lời gọi qua chỗ nối mà đầu được gọi không phải hàm của pretalx (lớp không tự định nghĩa `__init__`, tín hiệu, ORM), kèm lý do |",
        f"| `sao_chep_tu_v2/V2-xxx/` | {len(summary) - n_new} đơn vị đã có trong 400 unit v2: chép nguyên hồ sơ (trừ `c2_html/`); `sao_chep.json` ghi nguồn, commit và SHA-256 từng tệp |",
        f"| `sinh_moi/IU-xxx/` | {n_new} đơn vị chưa có trong v2: hồ sơ mới theo đúng quy trình v2 |",
        "| `minh_chung/` | junit và log của lần chạy (bước I3c) |",
        "| `chung_minh_don_vi.csv` | Bảng tổng hợp kết quả của 42 đơn vị |",
        "| `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/`, `bo_test_c2/` | Mã test. Tệp `test_V2_xxx_*` là bản chép từ v2, tệp `test_IU_xxx_*` là bản sinh mới |",
        "",
        "Hồ sơ `sinh_moi/IU-xxx/` gồm: `source.py`, `cfg.txt`, `context.json`, `prompt_dac_ta.md` → `dac_ta.md`"
        " → `prompt_hop_den.md` (điền từ đặc tả) → test hộp đen; `prompt_hop_trang.md` + `cfg.txt` → test C2;"
        " `bo_test_hop_den.md/.csv`, `bo_test_c2.md/.csv` và `ket_qua.json` do script sinh từ mã test và kết quả chạy.",
        "",
        "## Các bước và công cụ",
        "",
        "| Bước | Công cụ | Sản phẩm |",
        "|---|---|---|",
        "| I3a | `tools/integration_v2/list_interface_units.py` | `danh_sach_don_vi.csv`, `khong_phai_don_vi.csv` |",
        "| I3b | `tools/integration_v2/build_don_vi_dossiers.py` | `sao_chep_tu_v2/`; ở `sinh_moi/`: `source.py`, `cfg.txt`, `context.json`, 3 prompt |",
        "| (AI) | Claude, theo 3 prompt mẫu của v2 | `dac_ta.md`; tệp `test_IU_xxx_*.py` của hai bộ |",
        "| I3c | `tools/integration_v2/run_don_vi_tests.py` | `minh_chung/junit_*.xml`, log; dữ liệu coverage trong `.wb_cache/` |",
        "| I3d | `tools/integration_v2/build_don_vi_reports.py` | `bo_test_*.md/.csv` của `sinh_moi/`, `ket_qua.json`, `chung_minh_don_vi.csv`, tệp này |",
        "",
        "```powershell",
        ".venv\\Scripts\\python.exe tools\\integration_v2\\list_interface_units.py",
        ".venv\\Scripts\\python.exe tools\\integration_v2\\build_don_vi_dossiers.py",
        ".venv\\Scripts\\python.exe tools\\integration_v2\\run_don_vi_tests.py",
        ".venv\\Scripts\\python.exe tools\\integration_v2\\build_don_vi_reports.py",
        "```",
        "",
        "## Kết quả",
        "",
        f"- Hộp đen: {bb_t} ca chạy, {bb_p} Pass, {bb_t - bb_p} Fail.",
        f"- C2: {br_c}/{br_t} nhánh được phủ"
        f" ({sum(1 for s in summary if s['c2']['total_branches'] == 0)} đơn vị không có nhánh nào coverage.py đo được; với các đơn vị này ghi phủ câu lệnh).",
        "",
        "| Đơn vị | Nguồn | Cụm | Vai trò | Hàm | Hộp đen (Pass/Tổng) | C2 (nhánh phủ/tổng) | Câu lệnh | Hồ sơ |",
        "|---|---|---|---|---|---:|---:|---:|---|",
    ]
    for s in summary:
        c2 = s["c2"]
        c2_txt = f"{c2['covered_branches']}/{c2['total_branches']}" if c2["total_branches"] else "không có nhánh"
        link = f"{s['nguon']}/{s['unit_id']}/"
        lines.append(
            f"| {s['unit_id']} | {'chép từ v2' if s['nguon'] == 'sao_chep_tu_v2' else 'sinh mới'} | {', '.join(s['cum'])} | {s['vai_tro']} | `{s['qualified_name']}` "
            f"| {s['hop_den']['passed']}/{s['hop_den']['total']} | {c2_txt} | {c2['statements_hit']}/{c2['statements_total']} | [{link}]({link}) |"
        )
    fixes = DON_VI / "NHAT_KY_SUA_DAC_TA.md"
    if fixes.is_file():
        lines += ["", "## Sửa đặc tả sau lần chạy đầu", "", "Xem [NHAT_KY_SUA_DAC_TA.md](NHAT_KY_SUA_DAC_TA.md)."]
    (DON_VI / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Units: {len(summary)}; black-box {bb_p}/{bb_t} passed; C2 branches {br_c}/{br_t}")


if __name__ == "__main__":
    sys.exit(main())
