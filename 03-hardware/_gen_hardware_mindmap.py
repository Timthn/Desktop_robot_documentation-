# Left-to-right hardware breakdown, Figma-pasteable, monochrome like the old mindmap.
from pathlib import Path

W = 1180
BOTTOM_MARGIN = 36  # H is derived from the tree so new leaves cannot fall off the canvas
FONT = "Inter, Microsoft JhengHei, Noto Sans TC, Arial, sans-serif"
INK = "#111111"
MUTED = "#8A8A8A"
LINE = "#C9C9C9"
FILL = "#FFFFFF"

ROOT_W, ROOT_H = 132, 56
CAT_W, CAT_H = 168, 52
LEAF_W, LEAF_H = 300, 50
LEAF_GAP = 8
BRANCH_GAP = 22

ROOT_X = 36
CAT_X = 248
LEAF_X = 500
SPINE1 = CAT_X - 28
SPINE2 = LEAF_X - 28


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def box(x, y, w, h, zh, en, title_size=14, sub_size=11):
    zh_y = y + (h / 2 - 6 if en else h / 2 + 5)
    sub = ""
    if en:
        sub = (
            f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 14:.1f}" text-anchor="middle" '
            f'font-family="{FONT}" font-size="{sub_size}" fill="{MUTED}">{esc(en)}</text>'
        )
    return f'''<g>
  <rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="10" fill="{FILL}" stroke="{INK}" stroke-width="1.35"/>
  <text x="{x + w / 2:.1f}" y="{zh_y:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{title_size}" font-weight="700" fill="{INK}">{esc(zh)}</text>
  {sub}
</g>'''


def elbow(x1, y1, x2, y2, xm):
    return (
        f'<path d="M{x1:.1f},{y1:.1f} H{xm:.1f} V{y2:.1f} H{x2:.1f}" '
        f'fill="none" stroke="{LINE}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
    )


branches = [
    (
        "主控",
        "MCU",
        [
            ("ESP32-S3-DevKitC-1 N16R8", "Official Xiaozhi target (H01)"),
            ("PSRAM 8MB / Flash 16MB", "N16R8 — flash and PSRAM need 3.3V"),
            ("IPEX 天線", "Ordered a GSM/GPRS one — band must cover 2400MHz"),
            ("勿接 19/20/35/36/37/45", "USB · octal PSRAM · VDD_SPI strapping"),
        ],
    ),
    (
        "顯示",
        "Display",
        [
            ("2.8″ ST7789V 240×320", "No-touch, 3.3V SPI — not ILI9341"),
            ("Donor bread-compact-wifi-lcd", "CONFIG_LCD_ST7789_240X320"),
        ],
    ),
    (
        "音訊",
        "Audio",
        [
            ("INMP441 I2S 麥克風", "VDD=3.3V · L/R=GND (left)"),
            ("MAX98357A + 3W 8Ω 喇叭", "SD → its own Vin = on, left channel"),
        ],
    ),
    (
        "運動",
        "Locomotion",
        [
            ("TT 減速馬達 ×2", "Lab stock — do not buy"),
            ("黃輪 70mm ×2 + 牛眼輪 W420", "Spacer = 35mm − measured caster height"),
            ("TB6612FNG 雙路驅動", "Only new driver · VM=battery, VCC=3V3"),
            ("10kΩ STBY 下拉", "Bridges off while GPIO14 floats at boot"),
        ],
    ),
    (
        "感測",
        "Sensing",
        [
            ("電池 ADC 分壓 GPIO1", "100k / 100k · AdcBatteryMonitor"),
            ("v1 無防掉桌 / IMU", "No TCRT5000 · no MPU6050"),
        ],
    ),
    (
        "電源",
        "Power",
        [
            ("18650 單節 + 電池盒", "Holder is empty — buy the cell"),
            ("TP4056 Type-C 帶保護", "Charge only · OUT = pack voltage"),
            ("1000µF 16V", "Across TB6612 VM–GND (required)"),
            ("翹板開關", "Charge/flash OFF · run with USB out"),
        ],
    ),
    (
        "線材雜項",
        "Misc parts",
        [
            ("杜邦線 母對母 / 公對母", "Bring-up wiring (lab)"),
            ("牛眼輪 不接電", "Mechanical only · no GPIO"),
        ],
    ),
]


def branch_height(leaves):
    n = len(leaves)
    return n * LEAF_H + (n - 1) * LEAF_GAP


y = 88
placed = []
for zh, en, leaves in branches:
    bh = branch_height(leaves)
    cat_y = y + bh / 2 - CAT_H / 2
    leaf_ys = []
    ly = y
    for _ in leaves:
        leaf_ys.append(ly)
        ly += LEAF_H + LEAF_GAP
    placed.append((zh, en, cat_y, leaves, leaf_ys))
    y += bh + BRANCH_GAP

tree_bottom = y - BRANCH_GAP
H = int(tree_bottom + BOTTOM_MARGIN)
root_y = 88 + (tree_bottom - 88) / 2 - ROOT_H / 2
root_cy = root_y + ROOT_H / 2

header = [
    f'<rect width="{W}" height="{H}" fill="{FILL}"/>',
    f'<text x="36" y="36" font-family="{FONT}" font-size="20" font-weight="700" fill="{INK}">桌面機器人專案 ・ 組成拆解</text>',
    f'<text x="36" y="56" font-family="{FONT}" font-size="12" fill="{MUTED}">硬體清單 desktop-robot-hardware.xlsx  ·  拖進 Figma 後可 Ungroup</text>',
]
nodes = [box(ROOT_X, root_y, ROOT_W, ROOT_H, "硬體", "Hardware", 16, 12)]
lines = []
for zh, en, cat_y, leaves, leaf_ys in placed:
    cat_cy = cat_y + CAT_H / 2
    lines.append(elbow(ROOT_X + ROOT_W, root_cy, CAT_X, cat_cy, SPINE1))
    nodes.append(box(CAT_X, cat_y, CAT_W, CAT_H, zh, en, 14, 11))
    for (lzh, len_), ly in zip(leaves, leaf_ys):
        lcy = ly + LEAF_H / 2
        lines.append(elbow(CAT_X + CAT_W, cat_cy, LEAF_X, lcy, SPINE2))
        nodes.append(box(LEAF_X, ly, LEAF_W, LEAF_H, lzh, len_, 13, 10.5))

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <title>Desktop robot hardware breakdown</title>
  {"".join(header)}
  {"".join(lines)}
  {"".join(nodes)}
</svg>
'''

out = Path(__file__).with_name("hardware-mindmap.svg")
out.write_text(svg, encoding="utf-8")
print(out)
