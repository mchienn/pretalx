"""Generate reproducible top-down cluster dossiers from I1/I2/I3 data."""

from __future__ import annotations

import argparse
import ast
import csv
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "integration_v2"
GRAPH = INTEGRATION / "do_thi"


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def csv_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def edge_pairs(value: str) -> set[tuple[str, str]]:
    return {tuple(edge.split("->", 1)) for edge in value.split(";") if "->" in edge}


def _cluster_row(cluster: str) -> dict[str, str]:
    return next(row for row in rows(INTEGRATION / "cum_tich_hop.csv") if row["cluster_id"] == cluster)


def _base_modules() -> set[str]:
    summary = json.loads((INTEGRATION / "summary.json").read_text(encoding="utf-8"))
    return {item["module"] for item in summary.get("base_modules", [])}


def _call_rows(cluster_row: dict[str, str]) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    tree = edge_pairs(cluster_row["tree_edges"])
    back = edge_pairs(cluster_row["back_edges"])
    all_calls = [call for call in rows(GRAPH / "loi_goi_cho_noi.csv") if call["caller_qualname"] != "<module>"]
    return (
        [call for call in all_calls if (call["source_module"], call["target_module"]) in tree],
        [call for call in all_calls if (call["source_module"], call["target_module"]) in back],
        all_calls,
    )


def _unit_map(cluster: str) -> dict[tuple[str, str], dict[str, str]]:
    return {
        (row["module"], row["qualified_name"]): row
        for row in rows(INTEGRATION / "don_vi" / "danh_sach_don_vi.csv")
        if cluster in row["cum"].split(";")
    }


def _local_alias(source_module: str, target_module: str, imported_name: str) -> str:
    source = ROOT / "src" / "pretalx" / Path(*source_module.split("."))
    source = source.with_suffix(".py")
    tree = ast.parse(source.read_text(encoding="utf-8"))
    wanted_module = f"pretalx.{target_module}"
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for alias in node.names:
                if alias.name == imported_name and (
                    f"{node.module}.{alias.name}" == wanted_module
                    or node.module == wanted_module
                ):
                    return alias.asname or alias.name
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == wanted_module:
                    return alias.asname or alias.name.split(".")[0]
    return imported_name


def _render_stub_config(cluster: str, install_order: list[str], tree_calls: list[dict[str, str]], back_calls: list[dict[str, str]], all_calls: list[dict[str, str]], bases: set[str]) -> str:
    members = set(install_order)
    interface_stubs: dict[int, dict[str, str]] = {}
    back_stubs: dict[int, dict[str, str]] = {}
    external_aliases: set[str] = set()
    for call in tree_calls:
        src, target = call["source_module"], call["target_module"]
        step = install_order.index(target) - 1
        local = _local_alias(src, target, call["imported_name"])
        alias = f"pretalx.{src}.{local}"
        interface_stubs.setdefault(step, {})[alias] = f"pretalx.{target}"
    for call in back_calls:
        src, target = call["source_module"], call["target_module"]
        src_step = install_order.index(src)
        if target in members and install_order.index(target) > src_step:
            back_stubs.setdefault(src_step, {})[
                f"pretalx.{src}.{_local_alias(src, target, call['imported_name'])}"
            ] = f"pretalx.{target}"
    for call in all_calls:
        src, target = call["source_module"], call["target_module"]
        if src not in members or target in members or any(
            target == base or target.startswith(base + ".") for base in bases
        ):
            continue
        local = _local_alias(src, target, call["imported_name"])
        alias = f"pretalx.{src}.{local}"
        target_module = f"pretalx.{target}"
        src_step = install_order.index(src)
        back_stubs.setdefault(src_step, {})[alias] = target_module
        external_aliases.add(f"{target_module}.{call['imported_name']}")
    lines = [
        f'"""Generated cluster stub map for {cluster}. Do not edit by hand.',
        "Source: tools/integration_v2/build_cluster_dossiers.py + I1/I2 CSVs.",
        '"""',
        "",
        "CLUSTER_MODULES = (",
    ]
    lines.extend(f"    {csv_string(module)}," for module in install_order)
    lines.extend([")", "", "INSTALL_ORDER = CLUSTER_MODULES", "", "INTERFACE_STUBS = {"])
    for step in sorted(interface_stubs):
        lines.append(f"    {step}: {{")
        lines.extend(f"        {csv_string(alias)}: {csv_string(target)}," for alias, target in sorted(interface_stubs[step].items()))
        lines.append("    },")
    lines.extend(["}", "", "BACK_EDGE_STUBS = {"])
    for step in sorted(back_stubs):
        lines.append(f"    {step}: {{")
        lines.extend(f"        {csv_string(alias)}: {csv_string(target)}," for alias, target in sorted(back_stubs[step].items()))
        lines.append("    },")
    lines.extend(["}", "", "EXTERNAL_STUBS = ("])
    lines.extend(f"    {csv_string(alias)}," for alias in sorted(external_aliases))
    lines.extend([
        ")",
        "",
        "def real_modules(step: int) -> tuple[str, ...]:",
        '    """Modules installed as real after this zero-based step."""',
        "    if step < 0 or step >= len(INSTALL_ORDER):",
        '        raise ValueError(f"step must be in 0..{len(INSTALL_ORDER) - 1}")',
        "    return INSTALL_ORDER[: step + 1]",
        "",
        "def stubbed_modules(step: int) -> tuple[str, ...]:",
        f'    """{cluster} modules still stubbed after this zero-based step."""',
        "    real = set(real_modules(step))",
        "    return tuple(module for module in CLUSTER_MODULES if module not in real)",
        "",
    ])
    return "\n".join(lines)


def _render_tree_svg(cluster: str, root: str, install_order: list[str], levels: dict[str, int], tree_pairs: set[tuple[str, str]], step: int) -> str:
    by_level = {level: sorted(module for module in install_order if levels[module] == level) for level in range(max(levels.values()) + 1)}
    width = max(840, max(len(items) for items in by_level.values()) * 210 + 100)
    positions = {}
    for level, items in by_level.items():
        spacing = width / (len(items) + 1)
        for index, module in enumerate(items, start=1):
            positions[module] = (spacing * index, 100 + level * 160)
    height = 170 + max(levels.values()) * 160
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<title>{html.escape(cluster)} integration step {step}</title>',
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
        f'<text x="24" y="32" font-family="Segoe UI, sans-serif" font-size="20" font-weight="700">{html.escape(cluster)} — bước {step}; module thật tô xanh, module còn stub tô xám</text>',
    ]
    for src, dst in sorted(tree_pairs):
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        elements.append(f'<line x1="{x1}" y1="{y1 + 28}" x2="{x2}" y2="{y2 - 24}" stroke="#64748b" stroke-width="2"/>')
    real = set(install_order[: step + 1])
    for module, (x, y) in positions.items():
        color, text_color = ("#bbf7d0", "#14532d") if module in real else ("#e2e8f0", "#334155")
        elements.append(f'<rect x="{x - 112}" y="{y - 24}" width="224" height="56" rx="10" fill="{color}" stroke="#475569"/>')
        elements.append(f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-family="Consolas, monospace" font-size="12" fill="{text_color}">{html.escape(module)}</text>')
    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def build(cluster: str) -> Path:
    cluster_row = _cluster_row(cluster)
    dossier = INTEGRATION / f"{cluster}_{cluster_row['root_module']}"
    dossier.mkdir(parents=True, exist_ok=True)
    level0 = cluster_row["level0_modules"].split(";")
    level1 = [item for item in cluster_row["level1_modules"].split(";") if item]
    level2 = sorted(item for item in cluster_row["level2_modules"].split(";") if item)
    install_order = list(dict.fromkeys(level0 + level1 + level2))
    levels = {module: 0 for module in level0}
    levels.update({module: 1 for module in level1})
    levels.update({module: 2 for module in level2})
    tree_pairs = edge_pairs(cluster_row["tree_edges"])
    back_pairs = edge_pairs(cluster_row["back_edges"])
    tree_calls, back_calls, all_calls = _call_rows(cluster_row)
    units = _unit_map(cluster)
    bases = _base_modules()

    tree_lines = [f"{cluster} — {cluster_row['root_module']}", ""]
    for level, modules in ((0, level0), (1, level1), (2, level2)):
        tree_lines.append(f"Tầng {level}")
        tree_lines.extend(f"{'└── ' if index == 0 else '├── '}{module}" for index, module in enumerate(modules))
    tree_lines.extend(["", f"{len(tree_pairs)} cạnh cây / {len(tree_calls)} lời gọi trong hàm:"])
    for index, call in enumerate(sorted(tree_calls, key=lambda c: (c["source_module"], int(c["line"]))), start=1):
        tree_lines.extend([
            f"{index}. {call['source_module']}.{call['caller_qualname']}",
            f"   -> {call['target_module']}.{call['target_symbol']} (L{call['line']})",
        ])
    if back_pairs:
        tree_lines.extend(["", "Cạnh ngược (không tạo thêm bước lắp):"])
        tree_lines.extend(f"- {src} -> {dst}" for src, dst in sorted(back_pairs))
    (dossier / "cay.txt").write_text("\n".join(tree_lines) + "\n", encoding="utf-8")

    table = [
        f"# Thứ tự tích hợp từ trên xuống — {cluster}",
        "",
        f"Gốc: `{cluster_row['root_module']}`. Theo chiều rộng; sau mỗi bước chạy lại các ca của những bước trước.",
        "",
        "| Bước | Module chuyển thành thật | Module Cx còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |",
        "|---:|---|---|---|---|",
    ]
    for step, module in enumerate(install_order):
        remaining = [item for item in install_order if item not in install_order[: step + 1]]
        new_calls = [call for call in tree_calls if call["target_module"] == module]
        links = "; ".join(f"{call['caller_qualname']} → {call['target_symbol']} (L{call['line']})" for call in new_calls) or "Không — kiểm tra root với stub"
        drivers = []
        for call in new_calls:
            unit = units.get((call["source_module"], call["caller_qualname"]))
            if unit:
                drivers.append(f"{unit['unit_id']} {call['caller_qualname']}")
        table.append(f"| {step} | `{module}` | {', '.join(f'`{item}`' for item in remaining) or 'Không còn'} | {links} | {', '.join(dict.fromkeys(drivers)) or 'Driver theo interface'} |")
    table.extend([
        "",
        "## Stub config",
        "",
        f"Các alias nội bộ và cạnh ngược được sinh trong [`stubs_{cluster}.py`](./stubs_{cluster}.py) từ cây/call-site I1.",
        "Module nền dùng thật; module ngoài cụm không nền được stub tại alias mà ca I6 đi qua.",
        "",
        "## Driver và hồi quy",
        "",
        "Driver gọi hàm public chứa từng chỗ nối. Từ bước kế tiếp, chạy lại các ca đã có rồi mới đánh giá ca mới.",
        "Ảnh trạng thái lắp từng bước: `cum_" + cluster + "_buoc_<k>.svg`.",
        "",
        "## Nguồn sinh",
        "",
        "Sinh bởi `tools/integration_v2/build_cluster_dossiers.py` từ `cum_tich_hop.csv`, `loi_goi_cho_noi.csv`, `summary.json` và `danh_sach_don_vi.csv`.",
        "",
    ])
    (dossier / "thu_tu_lap.md").write_text("\n".join(table), encoding="utf-8")
    (dossier / f"stubs_{cluster}.py").write_text(
        _render_stub_config(cluster, install_order, tree_calls, back_calls, all_calls, bases),
        encoding="utf-8",
    )
    for step in range(len(install_order)):
        svg = _render_tree_svg(cluster, cluster_row["root_module"], install_order, levels, tree_pairs, step)
        (dossier / f"cum_{cluster}_buoc_{step}.svg").write_text(svg, encoding="utf-8")

    prompt = [
        f"# Prompt thiết kế test tích hợp — {cluster}",
        "",
        "Chỉ sử dụng kế hoạch mục 6–7, đặc tả giao diện, hồ sơ unit, cây và stub config trong thư mục cụm.",
        "Với mỗi call-site trong `cay.txt`, tạo nhóm L/G-TS/G-KQ/G-HU phù hợp; driver gọi đúng hàm public chứa lời gọi.",
        "Ở bước k, gỡ stub chỉ khi target đã lắp thật. Từ bước 1, ghi các ca hồi quy được chạy lại.",
        "EO lấy từ đặc tả; không ghi RO/Result trước khi pytest thực thi. Mỗi ca gồm ID, cụm, bước, call-site/dòng, nhóm, precondition, input, EO, RO, Result, Phân tích.",
        "Mỗi call-site cần ít nhất một ca G và coverage context ở bước target đã lắp thật.",
        "Không sửa mã pretalx; ghi lỗi giao diện theo đúng hành vi thực tế.",
        "",
    ]
    (dossier / "prompt_tich_hop.md").write_text("\n".join(prompt), encoding="utf-8")
    return dossier


def main() -> None:
    clusters = [row["cluster_id"] for row in rows(INTEGRATION / "cum_tich_hop.csv")]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", action="append", choices=clusters, dest="clusters")
    args = parser.parse_args()
    for cluster in args.clusters or clusters:
        print(f"Generated {cluster}: {build(cluster)}")


if __name__ == "__main__":
    main()
