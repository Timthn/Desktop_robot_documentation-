# Power design

This is part of the product, not a later add-on. Schematic, parts, firmware, and operating rules.

Solder the nets in [wiring.svg](wiring.svg). Orange wires there are the battery rail. This file is the power rules; [power.svg](power.svg) is the same rail drawn as a block diagram.

Related: [../02-product/prd.md](../02-product/prd.md) §6.3 · [hardware-review.md](hardware-review.md) · [desktop-robot-hardware.xlsx](desktop-robot-hardware.xlsx) sheets `4_Power` and `5_Params`

---

## What we are not doing

- No AXP2101 / SY6970 / custom PMIC driver.
- No 5 V boost unless bring-up shows brown-out. [wiring.svg](wiring.svg) feeds `VBAT_SW` into the DevKit **left-row `5V` pin**, never the `3V3` pin (a full cell is 4.2 V; ESP32 abs max on that pin is 3.6 V). AMS1117 needs ~4.4 V to hold 3.3 V, so a single 18650 is marginal. Measure `3V3` after switch-on; if it sits below ~3.2 V or the S3 resets, add a 5 V boost on the `5V` pin.

Xiaozhi already has `AdcBatteryMonitor`. We use that.

---

## Block diagram

```
  18650 ──► TP4056 B+/B-          USB-C ──► TP4056 (charge only)
                 │
            OUT+ ──► rocker IN → OUT ──► VBAT_SW
            OUT- ──► DevKit GND (common)
                           │
            ┌──────────────┼──────────────┐
            ▼              ▼              ▼
     DevKit 左排 5V    TB6612 VM      R1 100 kΩ
     (LDO → 3V3)      + C1 1000µF        │
            │          AO1/2 左 TT     GPIO1
            ▼          BO1/2 右 TT        │
     3V3: INMP441 VDD                  R2 100 kΩ
          MAX98357A Vin/SD                │
          LCD VCC  ST7789V                ▼
          TB6612 VCC                    GND
```

All grounds common: charger, DevKit, amp, LCD, TB6612 PGND.

R3 10 kΩ also ties TB6612 `STBY` down to that same GND, so `VM` can be live while the bridges stay off.

---

## Nets

| Net | Voltage | Feeds |
|---|---|---|
| Pack (B+/B−) | 3.0–4.2 V | TP4056 battery pads only |
| Type-C | 5 V | **Product schematic:** TP4056 charge only — does **not** run the robot. **Desk 2026-08-24:** this port was re-soldered as a 5 V inlet (see Bench power). |
| VBAT_SW | pack, after switch | DevKit left-row `5V`, TB6612 `VM`, R1 |
| 3V3 | DevKit LDO | INMP441 `VDD`, MAX98357A `Vin`/`SD`, LCD `VCC`, TB6612 `VCC` |
| VM | = VBAT_SW | motors only, plus C1 |

---

## Parts on this rail

| Part | Role |
|---|---|
| 18650 cell | Energy. Holder does not include it. The one ordered (19 500 ₫, "4200 mAh") is almost certainly a recycled cell — real 18650 capacity stops around 3500 mAh. Expect high internal resistance and plan for the sag test below. |
| Holder | B+ / B− to TP4056 |
| TP4056 1 A Type-C with protection | Charge + DW01 cutout. OUT = pack voltage, not 5 V. On arrival confirm it is the protected variant: six pads (`IN+ IN− B+ B− OUT+ OUT−`) and a second small IC next to the TP4056. The charge-only version has no `OUT±` and this whole design switches on `OUT+`. |
| Rocker switch | Breaks OUT+ → VBAT_SW |
| C1 1000 µF 16 V | Across TB6612 `VM`–GND. Required, and **not in the parts that were ordered** — get one before the first motor test. |
| R1, R2 100 kΩ | ÷2 into GPIO1 |
| R3 10 kΩ | TB6612 `STBY` → GND. Keeps both bridges off while GPIO14 floats at boot and reset, so `VM` never reaches the motors uncommanded. |
| IPEX antenna | RF, not power, but part of the same “complete robot”. The one ordered is a GSM/GPRS model — usable only if its band covers 2400 MHz. |

Optional if USB and battery fight: Schottky (SS14) from USB 5V and from VBAT_SW into DevKit `5V`. Default rule is simpler: **flash with switch off; run with USB unplugged.**

---

## Firmware

Use in-tree `AdcBatteryMonitor` on the board (not a new driver):

- GPIO1, ADC1 channel 0, 12 dB attenuation (full-scale ~3.3 V).
- Series divider, same labels as [wiring.svg](wiring.svg): `VBAT_SW` → R1 100 kΩ → GPIO1 → R2 100 kΩ → GND. Do not parallel the two resistors.
- Full pack 4.20 V → GPIO1 2.10 V. Empty 3.30 V → 1.65 V. Cut motors at pack 3.50 V → GPIO1 1.75 V.
- Enable Xiaozhi battery icon / percent if the display status bar is still used; always expose percent on the web panel.
- `Move()` returns false and stops PWM when below cut.
- Face: map low battery to `sleepy`.

Do not bit-bang the TP4056. CHRG LED on the module is enough for “plugged in”.

---

## Operating rules

Same three lines as the [wiring.svg](wiring.svg) footer:

1. **Charge:** switch OFF + TP4056 Type-C. Wait for the full LED. Do not spin wheels — stall current can kill the protection MOSFET.
2. **Flash:** switch OFF + DevKit USB (not the TP4056 Type-C). Panel may light; motors have no `VM`.
3. **Run (product schematic):** unplug DevKit USB, switch ON. First motor test only after C1 is in.

**Desk demo overrides all three** — see Bench power below. Pack-only flickers the LCD; Type-C on this unit is a 5 V inlet, not a charger.

## Bench power (2026-08-24 — locked for the desk demo)

**Why two supplies:** pack-only (18650 → DevKit AMS1117) makes the **LCD flicker**. The LDO cannot hold 3.3 V from a sagging cell under backlight + Wi-Fi. Do **not** series two 18650s into the TP4056.

**What is on the desk now** — two 5 V inlets substitute for the pack. Product schematic above stays the long-term target (better cell or a 5 V boost).

```text
Supply 1 ──USB──► DevKit USB (stay plugged)     ESP, LCD, 3V3, TB6612 VCC, audio
Supply 2 ──Type-C──► re-soldered 5 V pass-through   TB6612 VM (+ C1); motors
                   GND──► common with DevKit
```

- **USB = logic / screen.** Leave DevKit USB plugged while talking or driving. Unplugging it is the flicker path.
- **Type-C = motor 5 V.** The chassis Type-C was **re-soldered** so 5 V from that cable feeds the robot **directly** (motor / `VM` rail). On this unit it is **not** “charge only”.
- Do **not** also tie pack `OUT+` to DevKit **`5V`** while USB is live.
- Flash: DevKit USB to the PC, COM5, `--before usb-reset`, app-only `0x20000`. Type-C motor supply may stay on.
- Product charge rule (later, after flicker is fixed): switch off, pack path only — do not treat this rewired Type-C as a charger.

---

## Why the capacitor stays

Two TT motors can pull ~1 A each at stall. One 18650 + TP4056 protection cannot hold voltage for that spike. C1 supplies the spike locally so the S3 does not reset and the Wi-Fi socket does not drop.

---

## Bring-up checks

1. No motors, USB flash, Xiaozhi boots.
2. Switch on, DevKit USB out. Measure `3V3` (expect ~3.3 V; if below ~3.2 V, add a 5 V boost). GPIO1 at a full cell = 2.10 V.
3. Wheels connected, switch on, firmware not driving them: nothing may move, not even a twitch. A twitch means R3 is missing or not making contact — fix that before any PWM test. `STBY` should read ~0 V.
4. Motors at low PWM: 3V3 stays; if S3 resets, shorten C1 leads or lower PWM.
5. At ~3.5 V pack (or simulated), motors refuse to start.

**Sag test for the cheap cell.** Charge it full, then measure pack voltage at the switch while both wheels start from standstill. A healthy 18650 dips a few tenths of a volt; this one may drop far more because the "4200 mAh" claim points at a recycled cell with high internal resistance. Read the real capacity too: run the robot idle-listening and see how long it lasts against the `5_Params` current budget. If the pack collapses below ~3.5 V on every motor start, the cell is the problem, not the firmware — swap in a known-brand 2600–3000 mAh cell, or add the 5 V boost on the DevKit `5V` pin.
