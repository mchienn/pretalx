"""Vẽ sơ đồ trạng thái lắp bottom-up của cụm C2 (cum_C2_buoc_B1..B4.svg).

Màu: xanh lá = module thật đã lắp ở bước trước; xanh dương = module vừa thêm ở
bước này; xám = chưa lắp. Mũi tên là chỗ nối IF-xx theo cay.txt của C2.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "integration_bottom_up" / "C2"

# (tên module, tầng, cột)
MODULES = {
    "cfp.views.auth": (0, 2),
    "common.views.redirect": (1, 1),
    "person.domain.user": (1, 3),
    "common.views.helpers": (2, 0),
    "mail.domain.send": (2, 1),
    "common.exceptions": (2, 2),
    "common.domain.queries.log": (2, 3),
    "person.signals": (2, 4),
}
EDGES = [
    ("cfp.views.auth", "common.views.redirect", "IF-01"),
    ("cfp.views.auth", "person.domain.user", "IF-02"),
    ("common.views.redirect", "common.views.helpers", "IF-03/04/05"),
    ("person.domain.user", "person.signals", "IF-06/09"),
    ("person.domain.user", "common.exceptions", "IF-07"),
    ("person.domain.user", "common.domain.queries.log", "IF-08"),
    ("person.domain.user", "mail.domain.send", "IF-10/11"),
]
STEPS = [
    ("B1", "các module lá", ["common.views.helpers", "mail.domain.send", "common.exceptions", "common.domain.queries.log", "person.signals"]),
    ("B2", "+ common.views.redirect", ["common.views.redirect"]),
    ("B3", "+ person.domain.user", ["person.domain.user"]),
    ("B4", "+ cfp.views.auth (gốc)", ["cfp.views.auth"]),
]
W, H, BW, BH = 1100, 420, 200, 52


def pos(name):
    layer, col = MODULES[name]
    x = 40 + col * 210
    y = 70 + layer * 120
    return x, y


def draw(step_index):
    code, label, added = STEPS[step_index]
    done = {m for _, _, mods in STEPS[:step_index] for m in mods}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="40" y="38" font-family="Arial, sans-serif" font-size="20" font-weight="bold">C2 bottom-up — {code}: {label}</text>',
    ]
    live = done | set(added)
    for src, dst, tag in EDGES:
        (x1, y1), (x2, y2) = pos(src), pos(dst)
        active = src in live and dst in live
        color = "#333333" if active else "#bbbbbb"
        out.append(f'<line x1="{x1 + BW / 2}" y1="{y1 + BH}" x2="{x2 + BW / 2}" y2="{y2}" stroke="{color}" stroke-width="2"/>')
        out.append(f'<text x="{(x1 + x2) / 2 + BW / 2 + 4}" y="{(y1 + BH + y2) / 2}" font-family="Arial, sans-serif" font-size="12" fill="{color}">{tag}</text>')
    for name in MODULES:
        x, y = pos(name)
        if name in added:
            fill, stroke, note = "#cfe2f3", "#1155cc", "thêm ở bước này"
        elif name in done:
            fill, stroke, note = "#d9ead3", "#38761d", "thật, đã lắp"
        else:
            fill, stroke, note = "#eeeeee", "#999999", "chưa lắp"
        out.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        out.append(f'<text x="{x + BW / 2}" y="{y + 23}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13">{name}</text>')
        out.append(f'<text x="{x + BW / 2}" y="{y + 41}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#555555">{note}</text>')
    out.append(f'<text x="40" y="{H - 20}" font-family="Arial, sans-serif" font-size="13">Không có stub: module chưa lắp không tham gia lượt chạy; driver (pytest) gọi module vừa thêm.</text>')
    out.append("</svg>")
    (OUT / f"cum_C2_buoc_{code}.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for index in range(len(STEPS)):
        draw(index)
