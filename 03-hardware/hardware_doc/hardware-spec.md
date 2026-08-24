# Hardware specification — what was bought and what it can take

Electrical parameters for the parts actually ordered on 2026-08-13, the current budget they add up to, and the limits that must not be crossed.

| | |
|---|---|
| Wiring and pin reasoning | [pin-config.md](pin-config.md) |
| Power rail and bring-up | [../power-design.md](../power-design.md) |
| Source of these numbers | [../desktop-robot-hardware.xlsx](../desktop-robot-hardware.xlsx) sheet `5_Params`, with the datasheet named per row |
| Physical sizes | [../desktop-robot-dimensions.xlsx](../desktop-robot-dimensions.xlsx) |
| Order detail | Same workbook, sheet `1_ShoppingList`, columns `Shop` / `Paid_VND` / `Order_status` |

Everything below is a *typical* figure from a datasheet or a seller listing unless it says "measured". Nothing here has been measured yet.

---

## 1. What was bought

11 items, 4 shops, **547 205 ₫** including shipping.

| ID | Part | Shop | Paid ₫ |
|---|---|---|---|
| H01 | ESP32-S3-DevKitC-1 N16R8, headers pre-soldered | SAMIORE.vn | 160 140 |
| H02 | 2.8″ SPI TFT ST7789V 240×320, no touch | SAMIORE.vn | 139 220 |
| H03 | INMP441 I2S MEMS mic, MH-ET LIVE round module | SAMIORE.vn | 42 000 |
| H04 | MAX98357A I2S Class-D amp | SAMIORE.vn | 34 845 |
| H06 | TB6612FNG dual motor driver | SAMIORE.vn | 55 000 |
| H05 | Mini speaker 3 W 8 Ω with leads | Stem A-Z | 38 000 |
| H07 | Ball caster, buffalo-eye W420 | Stem A-Z | 15 000 |
| H08 | TP4056 1 A Type-C charger with protection | Stem A-Z | 10 000 |
| R01 | IPEX antenna (GSM/GPRS model) | Stem A-Z | 19 000 |
| H09 | 18650 holder, single cell, with leads | km.diy | 8 500 |
| R02 | 18650 Li-ion cell, claims 4200 mAh | Tapa Shop | 19 500 + shipping |

From lab stock, not ordered: TT geared motors ×2 with 70 mm wheels, rocker switch, dupont wires, 2× 100 kΩ, 1× 10 kΩ.

**Not yet in hand and required:** the **1000 µF 16 V** capacitor across TB6612 `VM`–GND. Do not spin a motor without it.

---

## 2. Electrical parameters

### Compute

| Item | ESP32-S3-WROOM-1 N16R8 on DevKitC-1 |
|---|---|
| Supply | 3.0 / **3.3** / 3.6 V at the module |
| Fed by | `VBAT_SW` 3.0–4.2 V into the DevKit `5V` pin → onboard regulator → 3V3 |
| Current, typical | Wi-Fi RX ≈ 95 mA; talking with the face rendering ≈ 150–250 mA average |
| Current, peak | 285–355 mA at 100 % Wi-Fi transmit |
| Logic | 3.3 V CMOS, absolute max 3.6 V on any GPIO |
| Memory | 16 MB flash, 8 MB octal PSRAM |
| Interfaces used | Wi-Fi 2.4 GHz, USB, UART0, SPI, 2× I2S, LEDC, ADC1 |
| Ambient | roughly −40 to 65 °C for N16R8 |

Source: Espressif WROOM-1 datasheet table 6-4, DevKitC-1 user guide.

### Audio

| Item | INMP441 mic | MAX98357A amp | Speaker |
|---|---|---|---|
| Supply | 1.62 / 3.3 / **3.63 V max — never 5 V** | 2.5 / **3.3** / 5.5 V | passive |
| Current | 1.4 mA at 1.8 V, ≈ 2.2 mA at 3.3 V | 2.4 mA idle | — |
| Standby | 0.8 mA; power-down ≈ 2 µA | `SD` low = shutdown | — |
| Interface | I2S 24-bit, `WS`/`SCK`/`SD`, `L/R` select | I2S `DIN`/`BCLK`/`LRC`, plus `SD` and `GAIN` | 2-wire analog, bridge-tied |
| Key spec | SNR 61 dBA, sensitivity −26 dBFS, 60 Hz–15 kHz, omnidirectional | 3.2 W into 4 Ω at 5 V; ≈ 92 % efficient at 1 W into 8 Ω | 8 Ω, rated 3 W |

**The amp will not reach 3 W here, and that is expected.** At our 3.3 V supply into 8 Ω it delivers roughly **0.6–0.8 W** at 10 % THD, drawing perhaps 300 mA on audio peaks. The speaker's 3 W rating is a thermal limit, not a promise. If it is too quiet, the options in order of preference are: tie `GAIN` to GND for 12 dB instead of the floating 9 dB, give the amp `Vin` from `VBAT_SW` instead of 3V3 while keeping I2S at 3.3 V, or build a better speaker enclosure — which usually helps more than either.

### Display

| Item | 2.8″ ST7789V 240×320 SPI |
|---|---|
| Supply | 2.5 / **3.3** / 3.6 V — the controller is not a 5 V part |
| Logic current | a few mA |
| Backlight | ≈ 60 mA typical, ≈ 80 mA maximum, Vf ≈ 3.0–3.3 V |
| Interface | 4-wire SPI, 240×320, 16-bit colour |
| Controller | ST7789V, Kconfig `CONFIG_LCD_ST7789_240X320` |

The listing advertises "5 V / 3.3 V" — that refers to the breakout PCB, not the controller. Feed it 3V3. 2.4″ kit diagrams that tie `VCC` to 5 V are not a precedent to copy. The backlight is the second largest consumer in the whole robot after the radio, so keep it on GPIO42 PWM rather than hard-on.

### Motor

| Item | TB6612FNG | TT geared motor ×2 |
|---|---|---|
| Supply | `VM` 2.5–13.5 V (abs 15 V), `VCC` 2.7–5.5 V | 3 V min, 3.7 V from our pack, 6 V typical rating |
| Our values | `VM` = `VBAT_SW` ≈ 3.7 V, `VCC` = 3V3 | driven through the TB6612 |
| Logic current | 1.1–1.8 mA at 3 V | — |
| Output | **1.2 A continuous, 3.2 A peak per channel** | no-load ≈ 80–150 mA each at 3.7 V |
| Stall | — | ≈ 0.5–1.0 A each at 3.7 V — **measure yours** |
| Control | `PWMA/B`, `AIN1/2`, `BIN1/2`, `STBY`, PWM to 100 kHz | 2-wire DC |
| Protection | thermal shutdown + undervoltage lockout | none |

One TT motor per channel is well inside the TB6612's rating. The part that gives out first under a double stall is not the driver — it is the cell and the TP4056's protection.

### Power path

| Item | TP4056 1 A Type-C with protection | 18650 cell | Holder | Rocker switch |
|---|---|---|---|---|
| Input | ≈ 4.5–6 V from USB | — | — | — |
| Output | pack voltage 3.0–4.2 V at `OUT±`, **not 5 V** | 3.0 V cutoff / 3.7 V nominal / 4.20 V charged | passive | mechanical |
| Current | 1 A charge, set by `Rprog` | 0.3 A talking, 0.6–1.0 A rolling | treat wiring as 2 A | design for under 2 A |
| Limit | protection MOSFET typically trips near 3 A | typical cells allow 5–10 A | — | hobby ratings are usually 3–6 A DC |
| Notes | linear charger, runs hot at 1 A; charge voltage 4.2 V ±1 % | see the warning in §5 | spring contact | breaks `VBAT_SW` |

### Passives

| Item | Value | Role |
|---|---|---|
| C1 | 1000 µF 16 V electrolytic, polarised | Across TB6612 `VM`–GND, short leads. Supplies motor inrush locally so the S3 does not brown out |
| R1, R2 | 100 kΩ 1/4 W, ratio 1:1 | Battery divider into GPIO1. Draws 21 µA at 4.2 V |
| R3 | 10 kΩ 1/4 W | TB6612 `STBY` to GND. Holds both bridges off while GPIO14 floats at boot |
| Antenna | 50 Ω, U.FL / IPEX | Only if the module is a WROOM-1U. See §5 |

R3 must be a pull-**down**. Tying `STBY` to 3V3 instead would enable the bridges permanently and remove the firmware's ability to brake.

---

## 3. Current budget

One 18650, our wiring. Estimates, to be replaced with measurements.

| State | Average | Peaks |
|---|---|---|
| Idle listening — Wi-Fi on, face rendering, no motors | 250–350 mA | ≈ 400 mA on transmit |
| Talking — ASR/TTS plus speaker | 300–450 mA | amp adds 100–300 mA |
| Rolling, both wheels at low PWM | 0.6–1.0 A | plus Wi-Fi |
| Both motors stalled | — | often 1.5–2 A+ for tens of milliseconds |

Roughly 6–10 hours of mostly-idle use on a genuine 2500 mAh cell. The two entries that shape the design: the stall peak is why C1 exists, and it is also why charging while driving is forbidden — the TP4056's protection can trip around 3 A.

## 4. Do not exceed

| Limit | Value |
|---|---|
| Any ESP32-S3 GPIO | 3.6 V absolute |
| GPIO1 from the divider | 2.10 V at a full 4.2 V pack |
| Mic `VDD` | 3.63 V. 5 V destroys it |
| LCD `VCC` | 3.6 V |
| TB6612 `VM` | 13.5 V rated, 15 V absolute — ours is 4.2 V |
| TB6612 per channel | 1.2 A continuous |
| Cell charge | 4.20 V, handled by the TP4056 |
| Motor cut-off | firmware stops `Move()` at pack 3.50 V, GPIO1 1.75 V |

Never feed the DevKit `3V3` pin from the battery, and never feed `VM` from 3V3.

---

## 5. Known issues with the units actually purchased

These are specific to what was ordered, not generic advice.

**The antenna is the wrong family, probably.** The `[G152]` diymore item is sold as GSM/GPRS. A plain GSM antenna covers 824–960 and 1710–1880 MHz and does nothing at 2.4 GHz. diymore also sells a 600–2700 MHz wideband version, which does include 2400–2500 MHz and is fine. Read the label: if it says 2.4 G, 2400, or 600–2700, use it. If it only says 900/1800, buy the R07 fallback for 10 000 ₫. Also check whether the DevKit needs it at all — a serpentine trace on the module means WROOM-1 with a built-in antenna and no socket; a small gold U.FL connector means WROOM-1U, where an external antenna is mandatory.

**The cell claims 4200 mAh for 19 500 ₫.** A real 18650 tops out near 3500 mAh, so treat the number as fiction and expect high internal resistance from a recycled cell. **Measured on desk 2026-08-24:** pack-only (cell → AMS1117) makes the **LCD flicker**. Demo therefore uses two 5 V supplies instead of the pack — see [../power-design.md](../power-design.md) “Bench power”. Sag test still applies before trusting pack-only again.

**Confirm the TP4056 is the protected variant.** It needs six pads — `IN+ IN− B+ B− OUT+ OUT−` — and a second small IC beside the TP4056. The charge-only version has no `OUT±` at all, and this entire design switches on `OUT+`.

**Confirm the driver chip says TB6612FNG.** It came from a different listing than planned, and some sellers mix DRV8833 into the same page. The pinouts are not interchangeable.

**Two boards ship with loose headers.** The TB6612 and the MAX98357A both had their pin headers lying beside the board in the listing photos, so solder those before breadboarding. The ESP32 was ordered in the *Welding* variant and the mic listing says the same.

**The caster changed model.** It is a buffalo-eye ball caster W420, not the CY-25A the earlier notes were sized around, so the 5 mm spacer figure no longer applies. Measure mounting-face to ball-bottom height `H`; the spacer is 35 mm − `H`, where 35 mm is the TT wheel radius.

---

## 6. Mechanical

Sizes are not in this file. [../desktop-robot-dimensions.xlsx](../desktop-robot-dimensions.xlsx) has per-part L/W/H with a confidence code on every row, a display breakdown separating the 81.7 × 50 mm module from the 43.2 × 57.6 mm active area, and the derived frame constraints.

Three parts have no published dimensions and must be measured on arrival: the speaker, the W420 caster, and the antenna.
