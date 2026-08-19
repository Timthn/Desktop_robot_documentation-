# Extract wiring.svg modules into standalone SVGs for Figma Place + Ungroup.
from pathlib import Path

OUT = Path(__file__).with_name("figma")
FONT = "Segoe UI, Microsoft JhengHei, sans-serif"
FILTER = """
<defs>
  <filter id="s" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-opacity=".18"/>
  </filter>
</defs>
"""


def wrap(view_box, inner, pad=16):
    x, y, w, h = view_box
    vx, vy, vw, vh = x - pad, y - pad, w + 2 * pad, h + 2 * pad
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" width="{vw:.0f}" height="{vh:.0f}" font-family="{FONT}">
{FILTER}
{inner}
</svg>
'''


parts = {
    "01-esp32-s3-devkitc-1.svg": (
        (845, 148, 230, 700),
        r'''
<rect x="850" y="150" width="220" height="740" rx="10" fill="#1B5E20" stroke="#0D3B12" stroke-width="2" filter="url(#s)"/>
<text x="960.0" y="172" text-anchor="middle" font-size="13" font-weight="700" fill="#C8E6C9">ESP32-S3-DevKitC-1</text>
<text x="960.0" y="190" text-anchor="middle" font-size="11" fill="#A5D6A7">N16R8  ·  IPEX 天線</text>
<rect x="928" y="198" width="28" height="14" rx="2" fill="#263238"/>
<rect x="960" y="198" width="28" height="14" rx="2" fill="#263238"/>
<text x="960.0" y="228" text-anchor="middle" font-size="9" fill="#90CAF9">USB 燒錄 / UART</text>
<rect x="860" y="239" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="252" font-size="11" font-weight="600" fill="#1B5E20">3V3</text>
<circle cx="850.0" cy="248.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="267" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="280" font-size="11" font-weight="600" fill="#1B5E20">3V3</text>
<circle cx="850.0" cy="276.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="295" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="308" font-size="11" font-weight="600" fill="#1B5E20">EN</text>
<circle cx="850.0" cy="304.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="860" y="323" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="336" font-size="11" font-weight="600" fill="#1B5E20">4</text>
<circle cx="850.0" cy="332.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="351" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="364" font-size="11" font-weight="600" fill="#1B5E20">5</text>
<circle cx="850.0" cy="360.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="379" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="392" font-size="11" font-weight="600" fill="#1B5E20">6</text>
<circle cx="850.0" cy="388.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="407" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="420" font-size="11" font-weight="600" fill="#1B5E20">7</text>
<circle cx="850.0" cy="416.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="435" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="448" font-size="11" font-weight="600" fill="#1B5E20">15</text>
<circle cx="850.0" cy="444.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="463" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="476" font-size="11" font-weight="600" fill="#1B5E20">16</text>
<circle cx="850.0" cy="472.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="491" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="504" font-size="11" font-weight="600" fill="#1B5E20">17</text>
<circle cx="850.0" cy="500.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="860" y="519" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="532" font-size="11" font-weight="600" fill="#1B5E20">18</text>
<circle cx="850.0" cy="528.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="860" y="547" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="560" font-size="11" font-weight="600" fill="#1B5E20">8</text>
<circle cx="850.0" cy="556.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="575" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="588" font-size="11" font-weight="600" fill="#1B5E20">3</text>
<circle cx="850.0" cy="584.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="860" y="603" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="616" font-size="11" font-weight="600" fill="#1B5E20">46</text>
<circle cx="850.0" cy="612.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="860" y="631" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="644" font-size="11" font-weight="600" fill="#1B5E20">9</text>
<circle cx="850.0" cy="640.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="659" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="672" font-size="11" font-weight="600" fill="#1B5E20">10</text>
<circle cx="850.0" cy="668.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="687" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="700" font-size="11" font-weight="600" fill="#1B5E20">11</text>
<circle cx="850.0" cy="696.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="715" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="728" font-size="11" font-weight="600" fill="#1B5E20">12</text>
<circle cx="850.0" cy="724.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="743" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="756" font-size="11" font-weight="600" fill="#1B5E20">13</text>
<circle cx="850.0" cy="752.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="771" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="784" font-size="11" font-weight="600" fill="#1B5E20">14</text>
<circle cx="850.0" cy="780.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="799" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="812" font-size="11" font-weight="600" fill="#1B5E20">5V</text>
<circle cx="850.0" cy="808.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="860" y="827" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="866" y="840" font-size="11" font-weight="600" fill="#1B5E20">GND</text>
<circle cx="850.0" cy="836.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="239" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="252" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">GND</text>
<circle cx="1070.0" cy="248.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="267" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="280" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">TX</text>
<circle cx="1070.0" cy="276.0" r="4.2" fill="#FFE082" stroke="#FFC107" stroke-width="1"/>
<rect x="1012" y="295" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="308" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">RX</text>
<circle cx="1070.0" cy="304.0" r="4.2" fill="#FFE082" stroke="#FFC107" stroke-width="1"/>
<rect x="1012" y="323" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="336" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">1</text>
<circle cx="1070.0" cy="332.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="351" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="364" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">2</text>
<circle cx="1070.0" cy="360.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="1012" y="379" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="392" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">42</text>
<circle cx="1070.0" cy="388.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="407" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="420" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">41</text>
<circle cx="1070.0" cy="416.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="435" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="448" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">40</text>
<circle cx="1070.0" cy="444.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="463" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="476" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">39</text>
<circle cx="1070.0" cy="472.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="491" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="504" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">38</text>
<circle cx="1070.0" cy="500.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="1012" y="519" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="532" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">37</text>
<circle cx="1070.0" cy="528.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="547" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="560" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">36</text>
<circle cx="1070.0" cy="556.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="575" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="588" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">35</text>
<circle cx="1070.0" cy="584.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="603" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="616" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">0</text>
<circle cx="1070.0" cy="612.0" r="4.2" fill="#FFE082" stroke="#FFC107" stroke-width="1"/>
<rect x="1012" y="631" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="644" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">45</text>
<circle cx="1070.0" cy="640.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="659" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="672" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">48</text>
<circle cx="1070.0" cy="668.0" r="4.2" fill="#BDBDBD" stroke="#9E9E9E" stroke-width="1"/>
<rect x="1012" y="687" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="700" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">47</text>
<circle cx="1070.0" cy="696.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="715" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="728" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">21</text>
<circle cx="1070.0" cy="724.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="743" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="756" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">20</text>
<circle cx="1070.0" cy="752.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="771" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="784" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">19</text>
<circle cx="1070.0" cy="780.0" r="4.2" fill="#E53935" stroke="#C62828" stroke-width="1"/>
<rect x="1012" y="799" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="812" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">GND</text>
<circle cx="1070.0" cy="808.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
<rect x="1012" y="827" width="48" height="18" rx="3" fill="#E8F5E9" stroke="#A5D6A7"/>
<text x="1056" y="840" text-anchor="end" font-size="11" font-weight="600" fill="#1B5E20">GND</text>
<circle cx="1070.0" cy="836.0" r="4.2" fill="#FFD54F" stroke="#F9A825" stroke-width="1"/>
''',
    ),
    "02-inmp441.svg": (
        (217, 230, 183, 176),
        r'''
<circle cx="285" cy="331" r="68" fill="#5E35B1" stroke="#111" stroke-width="1.2" filter="url(#s)"/>
<circle cx="285" cy="331" r="28" fill="none" stroke="#B39DDB" stroke-width="2"/>
<circle cx="285" cy="331" r="14" fill="#311B92" stroke="#CE93D8" stroke-width="1.5"/>
<circle cx="285" cy="331" r="5.5" fill="#1A237E"/>
<rect x="348" y="298" width="52" height="108" rx="4" fill="#5E35B1" stroke="#111" stroke-width="1.2"/>
<text x="285" y="246" text-anchor="middle" font-size="13" font-weight="700" fill="#5E35B1">INMP441</text>
<text x="285" y="260" text-anchor="middle" font-size="10" fill="#7E57C2">I2S mic  ·  禁止 5V</text>
<circle cx="395.0" cy="307.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="311" text-anchor="end" font-size="11" fill="#fff">VDD</text>
<circle cx="395.0" cy="325.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="329" text-anchor="end" font-size="11" fill="#fff">GND</text>
<circle cx="395.0" cy="343.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="347" text-anchor="end" font-size="11" fill="#fff">L/R</text>
<circle cx="395.0" cy="361.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="365" text-anchor="end" font-size="11" fill="#fff">WS</text>
<circle cx="395.0" cy="379.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="383" text-anchor="end" font-size="11" fill="#fff">SCK</text>
<circle cx="395.0" cy="397.0" r="4.2" fill="#4DB6AC" stroke="#00897B" stroke-width="1"/>
<text x="385" y="401" text-anchor="end" font-size="11" fill="#fff">SD</text>
''',
    ),
    "03-max98357a.svg": (
        (205, 418, 195, 188),
        r'''
<rect x="210" y="420" width="185" height="198" rx="8" fill="#6A1B9A" stroke="#111" stroke-width="1.2" filter="url(#s)"/>
<text x="302.5" y="440" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">MAX98357A</text>
<text x="302.5" y="456" text-anchor="middle" font-size="10" fill="#E0E0E0">I2S amp  ·  SD=3V3</text>
<circle cx="395.0" cy="474.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="478" text-anchor="end" font-size="11" fill="#fff">Vin</text>
<circle cx="395.0" cy="492.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="496" text-anchor="end" font-size="11" fill="#fff">GND</text>
<circle cx="395.0" cy="510.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="514" text-anchor="end" font-size="11" fill="#fff">SD</text>
<circle cx="395.0" cy="528.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="532" text-anchor="end" font-size="11" fill="#fff">DIN</text>
<circle cx="395.0" cy="546.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="550" text-anchor="end" font-size="11" fill="#fff">BCLK</text>
<circle cx="395.0" cy="564.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="385" y="568" text-anchor="end" font-size="11" fill="#fff">LRC</text>
<circle cx="210.0" cy="582.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="222" y="586" font-size="11" fill="#fff">OUT+</text>
<circle cx="210.0" cy="600.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<text x="222" y="604" font-size="11" fill="#fff">OUT-</text>
''',
    ),
    "04-speaker-8ohm.svg": (
        (48, 528, 92, 116),
        r'''
<rect x="50" y="532" width="85" height="86" rx="3" fill="#212121" stroke="#000" stroke-width="1.4" filter="url(#s)"/>
<circle cx="92.5" cy="575" r="34" fill="#37474F" stroke="#90A4AE" stroke-width="1.3"/>
<circle cx="92.5" cy="575" r="22" fill="#455A64"/>
<circle cx="92.5" cy="575" r="11" fill="#263238" stroke="#78909C" stroke-width="1"/>
<circle cx="92.5" cy="575" r="4" fill="#212121"/>
<text x="92.5" y="638" text-anchor="middle" font-size="11" fill="#424242">喇叭 3W 8Ω</text>
<circle cx="135.0" cy="556.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
<circle cx="135.0" cy="594.0" r="4.2" fill="#F48FB1" stroke="#C2185B" stroke-width="1"/>
''',
    ),
    "05-tb6612fng.svg": (
        (164, 638, 257, 210),
        r'''
<rect x="170" y="640" width="245" height="205" rx="8" fill="#33691E" stroke="#111" stroke-width="1.2" filter="url(#s)"/>
<text x="292.5" y="660" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">TB6612FNG</text>
<text x="292.5" y="676" text-anchor="middle" font-size="10" fill="#E0E0E0">VM=電池  VCC=3V3</text>
<circle cx="170.0" cy="694.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="698" font-size="11" fill="#fff">VM</text>
<circle cx="170.0" cy="714.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="718" font-size="11" fill="#fff">VCC</text>
<circle cx="170.0" cy="734.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="738" font-size="11" fill="#fff">GND</text>
<circle cx="170.0" cy="754.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="758" font-size="11" fill="#fff">AO1</text>
<circle cx="170.0" cy="774.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="778" font-size="11" fill="#fff">AO2</text>
<circle cx="170.0" cy="794.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="798" font-size="11" fill="#fff">BO1</text>
<circle cx="170.0" cy="814.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="182" y="818" font-size="11" fill="#fff">BO2</text>
<circle cx="415.0" cy="694.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="698" text-anchor="end" font-size="11" fill="#fff">PWMA</text>
<circle cx="415.0" cy="714.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="718" text-anchor="end" font-size="11" fill="#fff">AIN1</text>
<circle cx="415.0" cy="734.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="738" text-anchor="end" font-size="11" fill="#fff">AIN2</text>
<circle cx="415.0" cy="754.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="758" text-anchor="end" font-size="11" fill="#fff">PWMB</text>
<circle cx="415.0" cy="774.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="778" text-anchor="end" font-size="11" fill="#fff">BIN1</text>
<circle cx="415.0" cy="794.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="798" text-anchor="end" font-size="11" fill="#fff">BIN2</text>
<circle cx="415.0" cy="814.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="403" y="818" text-anchor="end" font-size="11" fill="#fff">STBY</text>
''',
    ),
    "06-c1-1000uf.svg": (
        (18, 676, 90, 76),
        r'''
<rect x="20" y="678" width="80" height="72" rx="8" fill="#ECEFF1" stroke="#78909C" stroke-width="1.2" filter="url(#s)"/>
<text x="60" y="704" text-anchor="middle" font-size="12" font-weight="700" fill="#37474F">C1 1000µF</text>
<text x="60" y="722" text-anchor="middle" font-size="10" fill="#546E7A">跨 VM–GND</text>
<circle cx="100.0" cy="694.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="100.0" cy="734.0" r="4.2" fill="#B0BEC5" stroke="#37474F" stroke-width="1"/>
''',
    ),
    "07-r3-10k-stby.svg": (
        (556, 874, 100, 46),
        r'''
<rect x="560" y="876" width="92" height="42" rx="8" fill="#E8F5E9" stroke="#2E7D32" stroke-width="1.2" filter="url(#s)"/>
<text x="606" y="894" text-anchor="middle" font-size="11" font-weight="700" fill="#1B5E20">R3 10k</text>
<text x="606" y="909" text-anchor="middle" font-size="9" fill="#2E7D32">STBY→GND 下拉</text>
<circle cx="560.0" cy="897.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<circle cx="652.0" cy="897.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
''',
    ),
    "08-tt-left.svg": (
        (14, 884, 137, 80),
        r'''
<rect x="20" y="900" width="125" height="62" rx="8" fill="#F9A825" stroke="#F57F17" stroke-width="1.2" filter="url(#s)"/>
<circle cx="121" cy="931" r="16" fill="#FDD835" stroke="#F9A825" stroke-width="3"/>
<text x="28" y="922" font-size="12" font-weight="700" fill="#5D4037">TT 左輪</text>
<text x="28" y="938" font-size="10" fill="#6D4C41">實驗室現成</text>
<circle cx="60.0" cy="900.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<circle cx="112.0" cy="900.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="67" y="895" font-size="9" font-weight="600" fill="#2E7D32">AO1</text>
<text x="119" y="895" font-size="9" font-weight="600" fill="#2E7D32">AO2</text>
''',
    ),
    "09-tt-right.svg": (
        (154, 884, 137, 80),
        r'''
<rect x="160" y="900" width="125" height="62" rx="8" fill="#F9A825" stroke="#F57F17" stroke-width="1.2" filter="url(#s)"/>
<circle cx="261" cy="931" r="16" fill="#FDD835" stroke="#F9A825" stroke-width="3"/>
<text x="168" y="922" font-size="12" font-weight="700" fill="#5D4037">TT 右輪</text>
<text x="168" y="938" font-size="10" fill="#6D4C41">實驗室現成</text>
<circle cx="200.0" cy="900.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<circle cx="245.0" cy="900.0" r="4.2" fill="#81C784" stroke="#2E7D32" stroke-width="1"/>
<text x="207" y="895" font-size="9" font-weight="600" fill="#2E7D32">BO1</text>
<text x="252" y="895" font-size="9" font-weight="600" fill="#2E7D32">BO2</text>
''',
    ),
    "10-st7789v.svg": (
        (1334, 298, 262, 404),
        r'''
<rect x="1340" y="300" width="250" height="400" rx="8" fill="#C62828" stroke="#7F0000" stroke-width="1.5" filter="url(#s)"/>
<rect x="1358" y="348" width="214" height="240" rx="4" fill="#111"/>
<text x="1465.0" y="326" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">ST7789V  2.8″  240×320</text>
<text x="1465.0" y="475" text-anchor="middle" font-size="12" fill="#90A4AE">無觸控</text>
<circle cx="1340.0" cy="340.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="344" font-size="11" fill="#FFECB3">VCC</text>
<circle cx="1340.0" cy="368.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="372" font-size="11" fill="#FFECB3">GND</text>
<circle cx="1340.0" cy="396.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="400" font-size="11" fill="#FFECB3">BL</text>
<circle cx="1340.0" cy="424.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="428" font-size="11" fill="#FFECB3">CS</text>
<circle cx="1340.0" cy="452.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="456" font-size="11" fill="#FFECB3">DC</text>
<circle cx="1340.0" cy="480.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="484" font-size="11" fill="#FFECB3">RST</text>
<circle cx="1340.0" cy="508.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="512" font-size="11" fill="#FFECB3">MOSI</text>
<circle cx="1340.0" cy="536.0" r="4.2" fill="#90CAF9" stroke="#1565C0" stroke-width="1"/>
<text x="1352" y="540" font-size="11" fill="#FFECB3">SCK</text>
''',
    ),
    "11-r1-100k.svg": (
        (1144, 748, 96, 58),
        r'''
<rect x="1148" y="750" width="88" height="54" rx="8" fill="#FFF3E0" stroke="#EF6C00" stroke-width="1.2" filter="url(#s)"/>
<text x="1192" y="768" text-anchor="middle" font-size="11" font-weight="700" fill="#E65100">R1 100k</text>
<text x="1192" y="784" text-anchor="middle" font-size="9" fill="#EF6C00">VBAT→GPIO1</text>
<circle cx="1148.0" cy="794.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="1236.0" cy="794.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
''',
    ),
    "12-r2-100k.svg": (
        (1144, 812, 96, 58),
        r'''
<rect x="1148" y="814" width="88" height="54" rx="8" fill="#FFF3E0" stroke="#EF6C00" stroke-width="1.2" filter="url(#s)"/>
<text x="1192" y="832" text-anchor="middle" font-size="11" font-weight="700" fill="#E65100">R2 100k</text>
<text x="1192" y="848" text-anchor="middle" font-size="9" fill="#EF6C00">GPIO1→GND</text>
<circle cx="1148.0" cy="858.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="1236.0" cy="858.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
''',
    ),
    "13-18650.svg": (
        (638, 1083, 74, 134),
        r'''
<rect x="640" y="1085" width="66" height="130" rx="8" fill="#B0BEC5" stroke="#546E7A" stroke-width="1.2" filter="url(#s)"/>
<rect x="651" y="1085" width="44" height="12" rx="3" fill="#CFD8DC"/>
<text x="673" y="1160" text-anchor="middle" font-size="12" font-weight="700" fill="#263238">18650</text>
<text x="673" y="1176" text-anchor="middle" font-size="10" fill="#455A64">3.0–4.2V</text>
<text x="673" y="1192" text-anchor="middle" font-size="9" fill="#C62828">電芯另買</text>
<circle cx="706.0" cy="1104.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="706.0" cy="1196.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
''',
    ),
    "14-tp4056.svg": (
        (724, 1093, 177, 124),
        r'''
<rect x="730" y="1095" width="165" height="120" rx="8" fill="#263238" stroke="#111" stroke-width="1.2" filter="url(#s)"/>
<text x="812" y="1113" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">TP4056 Type-C</text>
<text x="812" y="1129" text-anchor="middle" font-size="10" fill="#E0E0E0">OUT = 電池電壓 不是 5V</text>
<rect x="767" y="1190" width="90" height="16" rx="4" fill="#90CAF9" stroke="#1565C0"/>
<text x="812" y="1202" text-anchor="middle" font-size="9" fill="#0D47A1">USB-C 只充電</text>
<text x="744" y="1154" font-size="11" fill="#fff">B+</text>
<text x="744" y="1180" font-size="11" fill="#fff">B-</text>
<text x="880" y="1154" text-anchor="end" font-size="11" fill="#fff">OUT+</text>
<text x="880" y="1180" text-anchor="end" font-size="11" fill="#fff">OUT-</text>
<circle cx="730.0" cy="1150.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="730.0" cy="1176.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="895.0" cy="1150.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="895.0" cy="1176.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
''',
    ),
    "15-rocker-switch.svg": (
        (916, 1113, 116, 88),
        r'''
<rect x="920" y="1115" width="108" height="84" rx="8" fill="#FAFAFA" stroke="#E65100" stroke-width="2" filter="url(#s)"/>
<text x="974" y="1134" text-anchor="middle" font-size="12" font-weight="700" fill="#E65100">翹板開關</text>
<rect x="946" y="1142" width="54" height="16" rx="8" fill="#EF6C00"/>
<circle cx="984" cy="1150" r="6" fill="#fff"/>
<text x="932" y="1188" font-size="9" fill="#E65100">IN</text>
<text x="1016" y="1188" text-anchor="end" font-size="9" fill="#E65100">OUT</text>
<circle cx="920.0" cy="1188.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
<circle cx="1028.0" cy="1188.0" r="4.2" fill="#FFCC80" stroke="#EF6C00" stroke-width="1"/>
''',
    ),
}

OUT.mkdir(exist_ok=True)
for name, (vb, inner) in parts.items():
    path = OUT / name
    path.write_text(wrap(vb, inner.strip()), encoding="utf-8")
    print(path.name)
print("wrote", len(parts), "svgs to", OUT)
