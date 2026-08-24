# Hardware review

Status: **buy this set, solder from [wiring.svg](wiring.svg).**  
Audio and LCD use Xiaozhi in-tree drivers. Wheels need a new TB6612 driver. Battery uses in-tree `AdcBatteryMonitor` plus [power-design.md](power-design.md).

| Field | Value |
|---|---|
| Product spec | [../02-product/prd.md](../02-product/prd.md) — §6 Hardware is this file in short form |
| Donor board | `main/boards/bread-compact-wifi-lcd` |
| LCD Kconfig | `CONFIG_LCD_ST7789_240X320` |
| Solder diagram | [wiring.svg](wiring.svg) — **this is what you wire** |
| Power | [power.svg](power.svg) · [power-design.md](power-design.md) |
| Spreadsheet | [desktop-robot-hardware.xlsx](desktop-robot-hardware.xlsx) |
| Frame dimensions | [desktop-robot-dimensions.xlsx](desktop-robot-dimensions.xlsx) — **the source of truth for mechanical design** |
| Pin reasoning | [hardware_doc/pin-config.md](hardware_doc/pin-config.md) — every pin, why it was chosen, what breaks otherwise |
| Part parameters | [hardware_doc/hardware-spec.md](hardware_doc/hardware-spec.md) — voltage, current, limits, budget |

Do **not** copy MShop / Wokwi **AI XIAOZHI 2.4INCH** diagrams (TJC TM24024, 150 mAh pouch, touch pins). Mic pins happen to match; LCD and GPIO1 do not. See §4.

---

## 1. Drivers

| Part | In-tree? | How |
|---|---|---|
| ESP32-S3 N16R8 | Yes | Official target |
| INMP441 | Yes | `NoAudioCodecSimplex` |
| MAX98357A + 3W 8Ω | Yes | Same; speaker is analog |
| ST7789V 240×320 SPI | Yes | `esp_lcd_panel_st7789` |
| 18650 + TP4056 + switch + divider | Yes (monitor only) | `AdcBatteryMonitor` on GPIO1 |
| TB6612FNG + TT motors | **No** | Only new driver |
| Ball caster (W420) | Mechanical | None |

Order the LCD as **ST7789V**, not ILI9341 on the same listing. If colors look inverted, try `CONFIG_LCD_ST7789_240X320_NO_IPS`.

---

## 2. Cart — ordered 2026-08-13

11 items across 4 shops, 547 205 ₫ including shipping. Per-item shop, price paid and status are in `1_ShoppingList` columns `Shop` / `Paid_VND` / `Order_status`, colour-coded by shop.

| Shop | Items | Paid |
|---|---|---|
| SAMIORE.vn | ESP32-S3 (headers welded), 2.8″ ST7789V, TB6612, INMP441, MAX98357A | 431 205 ₫ |
| Stem A-Z | speaker 3 W 8 Ω, antenna, ball caster, TP4056 | 82 000 ₫ |
| km.diy | 18650 holder with leads | 8 500 ₫ |
| Tapa Shop | 18650 cell | 25 500 ₫ |

Two items came from different listings than the ones planned in the sheet: TB6612 (55 000 ₫ instead of 38 535 ₫) and the cell. `Price_VND` keeps the planned price, `Paid_VND` is what it cost.

**Still needed before the first motor test**

- **1000 µF 16 V** on TB6612 `VM`–GND — not in the 11 items. Lab stock or buy it; do not spin motors without it
- 2× 100 kΩ divider, 1× 10 kΩ `STBY` pull-down, rocker switch, dupont wires, TT motors + wheels — all lab stock, confirm they exist

**Three things to check the moment the parcels arrive**

1. **The antenna is a GSM/GPRS model** ([G152] diymore), not the 2.4 GHz one in the plan. Plain GSM antennas cover 824–960 / 1710–1880 MHz and are useless at 2.4 GHz; diymore also sells a 600–2700 MHz wideband version, which does cover 2400–2500 MHz and is fine. Read the label or the seller spec: if it mentions 2.4 G / 2400 / 600–2700, use it; if it only says 900/1800, buy R07 (10 000 ₫) instead. Also check whether the DevKit even needs it — a serpentine PCB trace on the module means WROOM-1 with a built-in antenna, a tiny gold U.FL socket means WROOM-1U and the external antenna is mandatory
2. **The caster is a "buffalo-eye" ball caster W420**, not CY-25A, so the 5 mm spacer number no longer applies. Measure mounting-face-to-ball-bottom height `H`; spacer = 35 mm − `H`
3. **The cell claims 4200 mAh for 19 500 ₫.** A real 18650 tops out around 3500 mAh, so treat the number as fiction and expect high internal resistance. Fine for bring-up, but see the sag test in [power-design.md](power-design.md)

**Do not buy**

- TT motors and yellow 70 mm wheels (lab)
- A second motor driver
- AXP / “battery management” IC — TP4056 + ADC is the design

**Assembly note**

In both listing photos the TB6612 and MAX98357A have their pin headers lying loose next to the board, so expect to solder those two yourself before breadboarding. The ESP32 was ordered in the *Welding* variant, so its headers are already on, and the mic listing says the same.

---

## 3. GPIO (locked)

Enough pins (~22 used with ADC, ~9 free). Same numbers as `wiring.svg` and spreadsheet `2_PinMap`. This section is the summary; [hardware_doc/pin-config.md](hardware_doc/pin-config.md) is the same map with the reasoning, the failure mode for each mistake, and the meter checks to run before first power-on.

**Never wire:** GPIO35/36/37 (octal PSRAM), GPIO19/20 (USB), GPIO45/46 (strapping). Keep 43/44 for UART0.

| Function | Pins |
|---|---|
| Mic INMP441 | WS=4, SCK=5, SD=6, L/R=GND, VDD=3V3 |
| Amp MAX98357A | DIN=7, BCLK=15, LRC=16, SD=3V3, Vin=3V3 |
| LCD ST7789V 2.8″ | SCK=21, MOSI=47, CS=41, DC=40, RST=**39**, BL=42 |
| Motors TB6612 | PWMA=8 AIN1=9 AIN2=10 / PWMB=11 BIN1=12 BIN2=13 / STBY=14 + 10 kΩ to GND |
| Battery ADC | GPIO1 via 100k/100k from VBAT_SW |
| RGB LED | 48 onboard |
| BOOT | 0 onboard |

GPIO45 is `VDD_SPI` strapping on N16R8 — leave it empty. Held high at reset it switches `VDD_SPI` to 1.8 V while the module's flash and PSRAM need 3.3 V, so **do not put a pull-up on it**. LCD RST is GPIO39, a plain GPIO. If the panel stays black, check RST/BL polarity and `CONFIG_LCD_ST7789_240X320` first — not GPIO45.

**Wiring rules**

- Common GND, including motors
- Short I2S; mic away from speaker and gearbox
- MAX98357A `SD` to that board's own `Vin`, not to the DevKit 3V3 pin. `SD` is shutdown + channel select with a 100 kΩ pull-down inside the chip, so floating = 0 V = shut down = no sound. Above 1.4 V = left channel, always on. Taking it from the same `Vin` node keeps VDDIO = VDD, which is the datasheet's own advice for driving `SD` hard high
- LCD `VCC` = 3.3 V — not 5 V. Leave MISO and all `T_*` touch pins unconnected
- TB6612 `VM` = VBAT_SW, `VCC` = 3V3 — never 3V3 into VM
- TB6612 `STBY` = GPIO14 **plus 10 kΩ to GND** (R3), so the bridges stay disabled while GPIO14 floats at boot
- Product: flash with switch off; run USB out, switch on; no motors while charging
- **Desk 2026-08-24:** pack-only flickers the LCD. Demo power = DevKit USB **plugged** + Type-C **re-soldered as 5 V inlet** for motors. See [power-design.md](power-design.md) “Bench power”

---

## 4. Solder from wiring.svg — not the 2.4″ kit

Open [wiring.svg](wiring.svg). One colour per module for signals, two dedicated colours for the rails. DevKit in the centre. Follow the labelled GPIO, not the wire path art. **Wires that cross without a dot are not connected** — every real junction has a dot or ends on a pin, and where a misread would be expensive the crossed wire is drawn with a visible break. Two ties look alarming but are correct and required: mic `L/R` onto the GND rail, and amp `SD` onto amp `Vin`. Run `python 03-hardware/_check_wiring.py` after editing the SVG; it prints the netlist and fails on wires that only look connected.

| Colour | Net |
|---|---|
| Dark red | 3V3 rail — every module's power pin |
| Slate | GND rail — common ground, including motors and mic `L/R` |
| Teal | INMP441 signals |
| Magenta | MAX98357A signals + speaker |
| Blue | ST7789V signals |
| Green | TB6612 signals + motor outputs + R3 |
| Orange | VBAT_SW: 18650 / TP4056 / switch / `VM` / ADC divider |

**vs MShop “AI XIAOZHI 2.4INCH” (TJC TM24024)**

| Interface | That 2.4″ picture | This robot | Copy it? |
|---|---|---|---|
| Mic | WS=4 SCK=5 SD=6 | Same | Yes |
| Amp | Often 15–18, or SD on a GPIO | DIN=**7** BCLK=15 LRC=16, SD=**3V3** | No |
| LCD | 2.4″ + touch; CS/RST/DC/MOSI/SCK/LED/MISO on **1, 2, 42, 41, 40, 39, 38** | 2.8″ no touch; **21, 47, 41, 40, 39, 42** | No |
| GPIO1 | LCD CS | **Battery ADC** | No — conflict |
| Touch `T_*` | Drawn | Do not wire | No |
| Power | 150 mAh pouch → charger → 5V | 18650 + TP4056, VBAT_SW splits 5V / VM / ADC | No |
| Motors | None | TB6612 GPIO 8–14 | Extra, ours |
| LCD VCC | Often tied to 5 V | **3V3** | No |

Solder checklist:

1. Antenna on the DevKit U.FL socket before any Wi-Fi test — if the module has one, and only an antenna whose band covers 2400 MHz (see §2)
2. Mic / amp / LCD / TB6612 logic on **3V3**, all GND common
3. C1 1000 µF: **+** to TB6612 `VM`, **−** to GND, short leads
4. Divider: VBAT_SW → 100 kΩ → GPIO1 → 100 kΩ → GND. Never put pack voltage straight on GPIO1
5. R3 10 kΩ from TB6612 `STBY` to GND, alongside the GPIO14 wire
6. Mic `L/R` to GND (left channel). Floating it is not "left" — it is undefined
7. Amp `SD` to that same board's `Vin`. Left open it sits at 0 V and the amp is shut down — silence, not "default on"
8. Red pins on the DevKit drawing stay empty: 19, 20, 35, 36, 37, **45**

Steps 6 and 7 each tie two neighbouring pins of the same header together, which looks like a solder bridge on the drawing and in real life. Both are required — they are channel-select pins, not power or data.

Bring-up: [power-design.md](power-design.md) last section.

---

## 5. Diagrams

- [wiring.svg](wiring.svg) — module-to-pin map (same GPIOs as §3)
- [figma/](figma/) — one SVG per module for Figma Place; you draw the wires
- [power.svg](power.svg) — same orange rail as `wiring.svg` (18650 → TP4056 → switch → `5V` / `VM` / R1–GPIO1–R2)
- `wokwi/diagram.json` — optional layout sketch; if it disagrees with `wiring.svg`, **wiring.svg wins**
- [modules.mmd](modules.mmd) · [hardware-mindmap.mmd](hardware-mindmap.mmd) — Mermaid sources for Figma

Scripts, all run from the repo root:

| Script | Does |
|---|---|
| `python 03-hardware/_check_wiring.py` | Netlist + drawing audit of `wiring.svg`. Non-zero exit = a wire that only looks connected. Run after every SVG edit |
| `python 03-hardware/_gen_figma_parts.py` | Rebuilds `figma/*.svg` from the same module definitions |
| `python 03-hardware/_gen_hardware_mindmap.py` | Rebuilds `hardware-mindmap.svg` |
| `python _gen_pdf.py` | Rebuilds the PDFs of `prd.md`, `hardware-spec.md` and `pin-config.md`. Needs Edge or Chrome; no pandoc or LaTeX |

---

## 6. Spreadsheet tabs

1. `1_ShoppingList`
2. `2_PinMap`
3. `3_Dimensions` — blue = screenshot, purple = searched. **Superseded for frame work** by `desktop-robot-dimensions.xlsx`
4. `4_Power` — nets and operating rules
5. `5_Params` — voltage / current / interface + system current budget
6. `0_Readme`

---

## 7. Frame design

Mechanical numbers live in [desktop-robot-dimensions.xlsx](desktop-robot-dimensions.xlsx). Printable main box + lid: [../04-frame/chassis.scad](../04-frame/chassis.scad). Look-dev shell: [../04-frame/appearance.scad](../04-frame/appearance.scad).

Read it with two rules in mind:

1. Every row carries a confidence code. `A` is an official drawing, `B` is a number printed in the seller's product photo, `C` is typical-for-this-module, `D` is unknown. Model against the `Design_*` columns, which already add clearance for that row's confidence.
2. Three parts are still `D`: the **speaker**, the **W420 ball caster** and the **antenna**. The caster blocks the whole ride-height chain, because mount-face-to-ball-bottom plus spacer has to come to 35 mm — the wheel radius. Keep those pockets parametric until you have calipers on the real parts.

For the LCD, the module and the picture are different sizes: the part is 81.7 × 50 mm, the glass is 50 × 69.2 mm, and only **43.2 × 57.6 mm** of it lights up. Cut the window to 44.2 × 58.6 mm. In landscape (`SWAP_XY`, 320 × 240) that window is 57.6 wide by 43.2 tall.
