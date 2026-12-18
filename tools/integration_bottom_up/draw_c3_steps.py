"""Vẽ sơ đồ trạng thái lắp bottom-up của cụm C3 (cum_C3_buoc_B1..B4.svg).

Màu: xanh lá = module thật đã lắp ở bước trước; xanh dương = module vừa thêm ở
bước này; xám = chưa lắp. Mũi tên là chỗ nối IF-01..IF-14 theo cay.txt của C3.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "integration_bottom_up" / "C3"

# (tên module, tầng, cột)
MODULES = {
    "mail.domain.smtp": (0, 2.5),
    "mail.smtp": (1, 1.0),
    "mail.domain.render": (1, 3.8),
    "common.exceptions": (2, 0.0),
    "common.ssrf": (2, 1.0),
    "mail.domain.context": (2, 2.0),
    "common.text.formatting": (2, 3.0),
    "common.templatetags.rich_text": (2, 4.0),
    "mail.models": (2, 5.0),
}
EDGES = [
    ("mail.domain.smtp", "common.exceptions", "IF-11"),
    ("mail.domain.smtp", "mail.smtp", "IF-10"),
    ("mail.domain.smtp", "mail.domain.render", "IF-12/13"),
    ("mail.smtp", "common.ssrf", "IF-14"),
    ("mail.domain.render", "mail.domain.context", "IF-01"),
    ("mail.domain.render", "common.text.formatting", "IF-02/03/05/06"),
    ("mail.domain.render", "common.templatetags.rich_text", "IF-04/09"),
    ("mail.domain.render", "mail.models", "IF-07/08"),
]
STEPS = [
    (
        "B1",
        "các module lá",
        [
            "common.exceptions",
            "common.ssrf",
            "common.templatetags.rich_text",
            "common.text.formatting",
            "mail.models",
            "mail.domain.context",
        ],
    ),
    ("B2", "+ mail.smtp", ["mail.smtp"]),
    ("B3", "+ mail.domain.render", ["mail.domain.render"]),
    ("B4", "+ mail.domain.smtp (gốc)", ["mail.domain.smtp"]),
]
W, H, BW, BH = 1380, 440, 205, 52


def pos(name):
    layer, col = MODULES[name]
    x = 40 + col * 220
    y = 70 + layer * 125
    return x, y


def draw(step_index):
    code, label, added = STEPS[step_index]
    done = {m for _, _, mods in STEPS[:step_index] for m in mods}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="40" y="38" font-family="Arial, sans-serif" font-size="20" font-weight="bold">C3 bottom-up — {code}: {label}</text>',
    ]
    live = done | set(added)
    for src, dst, tag in EDGES:
        (x1, y1), (x2, y2) = pos(src), pos(dst)
        active = src in live and dst in live
        color = "#333333" if active else "#bbbbbb"
        out.append(
            f'<line x1="{x1 + BW / 2}" y1="{y1 + BH}" x2="{x2 + BW / 2}" y2="{y2}" stroke="{color}" stroke-width="2"/>'
        )
        out.append(
            f'<text x="{(x1 + x2) / 2 + BW / 2 + 4}" y="{(y1 + BH + y2) / 2}" font-family="Arial, sans-serif" font-size="12" fill="{color}">{tag}</text>'
        )
    for name in MODULES:
        x, y = pos(name)
        if name in added:
            fill, stroke, note = "#cfe2f3", "#1155cc", "thêm ở bước này"
        elif name in done:
            fill, stroke, note = "#d9ead3", "#38761d", "thật, đã lắp"
        else:
            fill, stroke, note = "#eeeeee", "#999999", "chưa lắp"
        out.append(
            f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        )
        out.append(
            f'<text x="{x + BW / 2}" y="{y + 23}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12">{name}</text>'
        )
        out.append(
            f'<text x="{x + BW / 2}" y="{y + 41}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#555555">{note}</text>'
        )
    out.append(
        f'<text x="40" y="{H - 20}" font-family="Arial, sans-serif" font-size="13">Không có stub: module chưa lắp không tham gia lượt chạy; driver (pytest) gọi module vừa thêm.</text>'
    )
    out.append("</svg>")
    (OUT / f"cum_C3_buoc_{code}.svg").write_text(
        "\n".join(out) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for index in range(len(STEPS)):
        draw(index)
