# Desktop Robot — Documentation

Design docs, hardware wiring, printable chassis, and software spec for a **desk voice companion on wheels** (Xiaozhi / ESP32-S3).

Firmware lives in a **separate repo** (fork of [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)). This repo is the product + hardware + mechanical source of truth.

## Start here

| Doc | What |
|---|---|
| [Product requirements](02-product/prd.md) | Goals, scope, face + voice + motion |
| [Software spec v0](05-software/software-spec-v0.md) | Firmware phases, board config, bring-up tests |
| [Pin config](03-hardware/hardware_doc/pin-config.md) | GPIO map and wiring rules |
| [Hardware spec](03-hardware/hardware_doc/hardware-spec.md) | Parts and electrical limits |
| [Power design](03-hardware/power-design.md) | Battery, charging, bring-up sequence |
| [Wiring diagram](03-hardware/wiring.svg) | Physical solder reference (SVG wins over text) |
| [Chassis / STL](04-frame/README.md) | OpenSCAD → printable box + lid |

## Folder layout

```
01-brainstorming/   early mindmaps
02-product/         PRD
03-hardware/        wiring, power, pin-config, Wokwi, review notes
04-frame/           OpenSCAD chassis + exported STLs
05-software/        software spec (no firmware source here)
```

## Conventions

- Units: **mm**. Body origin at floor centre; **+Y forward** (screen), **+X right**, **+Z up**.
- If `pin-config.md` and `wiring.svg` disagree, **fix the markdown** — the SVG is authoritative.
- LCD reset is **GPIO39** (never GPIO45). Onboard RGB LED is **GPIO48 or 38** depending on DevKit revision — header pins stay empty.

## Regenerate helpers

```bash
python 03-hardware/_check_wiring.py    # validate wiring.svg netlist
python _gen_pdf.py                     # export hardware PDFs (if configured)
```
