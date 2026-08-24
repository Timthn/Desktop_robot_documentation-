# Pin configuration — what connects where, and why

Every pin on this robot, the reason it was chosen, and what breaks if you wire it differently.

| | |
|---|---|
| Solder from | [../wiring.svg](../wiring.svg) — the drawing is what you physically follow |
| Machine-readable list | [../desktop-robot-hardware.xlsx](../desktop-robot-hardware.xlsx) sheet `2_PinMap` |
| Electrical limits | [hardware-spec.md](hardware-spec.md) |
| Power rail rules | [../power-design.md](../power-design.md) |
| Board | ESP32-S3-DevKitC-1, module ESP32-S3-WROOM-1 **N16R8** (16 MB flash, 8 MB octal PSRAM) |
| Firmware base | Xiaozhi `main/boards/bread-compact-wifi-lcd` |

If this file and `wiring.svg` ever disagree, **the SVG wins** and this file is the thing to fix. Run `python 03-hardware/_check_wiring.py` after editing the SVG; it extracts the netlist and fails on wires that only look connected.

---

## Four rules before you touch a wire

1. **One ground.** Charger, DevKit, mic, amp, LCD, and the TB6612's motor ground all tie together. I2S and SPI are voltage-referenced to ground — a separate motor ground is not a shortcut, it is a broken bus.
2. **Logic is 3.3 V.** Only two places may see raw battery voltage: the DevKit `5V` input pin and the TB6612 `VM` pin. Everything else takes 3V3 from the DevKit's regulator.
3. **Eight pins are permanently off-limits** — 35, 36, 37 (PSRAM), 19, 20 (USB), 45, 46 (strapping). 43 and 44 are reserved for the serial console.
4. **Two connections look like solder bridges and are correct.** Mic `L/R` onto ground, and amp `SD` onto amp `Vin`. Details in the section below — get these wrong and the audio silently does nothing.

---

## The complete map

22 pins used, plus the 3V3 and GND rails.

### Audio in — INMP441, I2S peripheral 0

| GPIO | Module pin | Dir | Firmware macro | Why this pin |
|---|---|---|---|---|
| 4 | `WS` | out | `AUDIO_I2S_MIC_GPIO_WS` | Xiaozhi default for the donor board |
| 5 | `SCK` | out | `AUDIO_I2S_MIC_GPIO_SCK` | Xiaozhi default |
| 6 | `SD` | **in** | `AUDIO_I2S_MIC_GPIO_DIN` | Xiaozhi default. The module silkscreen says `SD` because it is data *out of the mic* — into the ESP32 |
| 3V3 | `VDD` | pwr | — | 1.62–3.63 V part. 5 V destroys it |
| GND | `L/R` | pwr | — | Channel select, see below |

### Audio out — MAX98357A, I2S peripheral 1

| GPIO | Module pin | Dir | Firmware macro | Why this pin |
|---|---|---|---|---|
| 7 | `DIN` | out | `AUDIO_I2S_SPK_GPIO_DOUT` | Xiaozhi default |
| 15 | `BCLK` | out | `AUDIO_I2S_SPK_GPIO_BCLK` | Xiaozhi default |
| 16 | `LRC` | out | `AUDIO_I2S_SPK_GPIO_LRCK` | Xiaozhi default |
| 3V3 | `Vin` | pwr | — | 2.5–5.5 V part, run at 3.3 V |
| `Vin` | `SD` | pwr | — | Shutdown + channel select, see below |
| — | `GAIN` | — | — | Leave floating = 9 dB |

The speaker's two wires go to the amp's `+` and `−` **only**. That output is a bridge-tied load: neither terminal is ground, and neither may ever touch a GPIO.

Mic and amp sit on two *separate* I2S peripherals — that is why there are six clock and data pins instead of three shared ones. The S3 has two I2S blocks, so recording and playback run simultaneously without sharing a clock domain. In firmware this is `NoAudioCodecSimplex`.

### Display — ST7789V 2.8″ 240×320, 4-wire SPI

| GPIO | Module pin | Dir | Firmware macro | Why this pin |
|---|---|---|---|---|
| 21 | `SCL` / `SCK` | out | `DISPLAY_CLK_PIN` | Xiaozhi default. Not the GPIO40 you see in 2.4″ kit diagrams |
| 47 | `SDA` / `MOSI` | out | `DISPLAY_MOSI_PIN` | Xiaozhi default |
| 41 | `CS` | out | `DISPLAY_CS_PIN` | Xiaozhi default. 2.4″ kits put `CS` on GPIO1 — we need GPIO1 for the ADC |
| 40 | `DC` / `RS` | out | `DISPLAY_DC_PIN` | Xiaozhi default |
| 39 | `RES` / `RST` | out | `DISPLAY_RST_PIN` | **Moved here from GPIO45.** See the forbidden-pin section |
| 42 | `BLK` / `LED` | out | `DISPLAY_BACKLIGHT_PIN` | PWM backlight via LEDC |
| 3V3 | `VCC` | pwr | — | The ST7789V is a 3.3 V chip |
| GND | `GND` | pwr | — | |

Leave `MISO` and every `T_*` touch pin unconnected — we bought the no-touch variant and never read back from the panel. The 14-pin header carries spare duplicated `VCC`/`GND` positions; trust the silkscreen on your board, not the pin count.

GPIO39–42 double as the S3's JTAG pins (`MTCK`, `MTDO`, `MTDI`, `MTMS`). Using them for the LCD is fine and costs nothing here, but it does mean hardware JTAG debugging is unavailable while the panel is attached. USB-serial-JTAG over the DevKit's USB port still works.

### Motors — TB6612FNG

| GPIO | Module pin | Dir | Firmware macro | Why this pin |
|---|---|---|---|---|
| 8 | `PWMA` | out PWM | `MOTOR_PWMA` | Left wheel speed |
| 9 | `AIN1` | out | `MOTOR_AIN1` | Left direction |
| 10 | `AIN2` | out | `MOTOR_AIN2` | Left direction |
| 11 | `PWMB` | out PWM | `MOTOR_PWMB` | Right wheel speed |
| 12 | `BIN1` | out | `MOTOR_BIN1` | Right direction |
| 13 | `BIN2` | out | `MOTOR_BIN2` | Right direction |
| 14 | `STBY` | out | `MOTOR_STBY` | High = enable. **Plus R3 10 kΩ to GND** |
| 3V3 | `VCC` | pwr | — | Logic supply, 2.7–5.5 V |
| VBAT_SW | `VM` | pwr | — | Motor supply, straight off the battery, with C1 across it |
| — | `AO1`/`AO2` | out | — | Left TT motor leads |
| — | `BO1`/`BO2` | out | — | Right TT motor leads |

GPIO8–14 is one contiguous run of plain GPIOs with no strapping, PSRAM or USB conflict, which keeps the motor driver code readable and the wiring bundle tidy. Any S3 pin can produce PWM because LEDC routes through the GPIO matrix, so there is nothing special about 8 and 11 beyond being adjacent to the direction pins.

If a wheel spins backwards, swap `AIN1`/`AIN2` in firmware rather than resoldering.

### Battery sense

| GPIO | Connects to | Dir | Firmware macro |
|---|---|---|---|
| 1 | Mid-point of the 100 kΩ / 100 kΩ divider | in, ADC | `BATTERY_ADC_GPIO` |

Wire it in series, never in parallel: `VBAT_SW` → R1 100 kΩ → **GPIO1** → R2 100 kΩ → GND.

Three reasons this pin and this circuit:

- **It must be an ADC1 channel.** ADC2 is unusable while Wi-Fi is running, and this robot is never off Wi-Fi. GPIO1 is `ADC1_CH0`.
- **The divider is not optional.** A full cell is 4.20 V and the absolute maximum on any GPIO is 3.6 V. Halving gives 2.10 V, comfortably inside the 12 dB attenuation range. Pack voltage straight onto GPIO1 destroys the pin.
- **100 kΩ each.** Together they leak only 21 µA at 4.2 V, which is negligible against idle current, while staying low enough for the ADC's input impedance.

Reference points: 4.20 V pack → 2.10 V at GPIO1. 3.50 V cut-off → 1.75 V. 3.30 V empty → 1.65 V.

### Onboard, already wired on the DevKit

These are **not jumper wires**. Do not plug anything into the header pins below for these functions.

| GPIO | Function | Firmware macro |
|---|---|---|
| 0 | BOOT button — Xiaozhi pairing / wake | `BOOT_BUTTON_GPIO` |
| 48 or 38 | RGB status LED (WS2812), already on the PCB | `BUILTIN_LED_GPIO` |

**The RGB LED is the tiny square on the DevKit**, usually next to the ESP32 or the USB connector. Espressif traces it internally: DevKitC-1 **v1.0 → GPIO48**, **v1.1 → GPIO38**. Both revisions are on the market. The silkscreen pins labelled 38 and 48 on the header therefore look empty — that is correct. Do not solder a second LED onto them.

If that square never changes colour after a flash, change the firmware macro 48 ↔ 38. Do not rewire. Until you know the revision, do not treat GPIO38 as a free pin (on v1.1 it is the LED). GPIO48 on v1.1 is then a normal unused header pin.

Do not confuse this with the LCD pin labelled `LED` / `BLK` — that is the **backlight**, on **GPIO42**.

### Power rail

| Net | Voltage | Goes to |
|---|---|---|
| Pack `B+`/`B−` | 3.0–4.2 V | TP4056 battery pads only |
| Type-C on TP4056 | 5 V | **Product:** charging only. **Desk 2026-08-24:** re-soldered as a 5 V inlet for motors — see [power-design.md](../power-design.md) “Bench power” |
| `VBAT_SW` | pack, after the switch | DevKit `5V` pin, TB6612 `VM`, divider R1 |
| `3V3` | DevKit regulator | Mic `VDD`, amp `Vin` + `SD`, LCD `VCC`, TB6612 `VCC` |

Battery goes into the DevKit's **`5V` pin, never the `3V3` pin** in the **product** schematic. The `5V` pin feeds the onboard regulator; the `3V3` pin is the regulator's output and back-feeding 4.2 V into it exceeds the 3.6 V maximum on everything downstream. **Desk 2026-08-24:** pack-only flickers the LCD, so the demo uses **two 5 V supplies** — DevKit **USB** (logic / screen, stay plugged) + **Type-C re-soldered as a direct 5 V inlet** (motors / `VM`). See [power-design.md](../power-design.md) “Bench power”.

---

## The two connections that look like mistakes

Both tie neighbouring pins of the same header together. On the drawing and on the bench they look like solder bridges. Both are required, because these are configuration inputs, not power or data.

**Mic `L/R` → GND.** This selects which half of the I2S frame the mic drives. Ground = left channel, which is where Xiaozhi's mono capture reads. Tied to 3V3 it moves to the right channel and you record silence. Left floating it is not "default left" — it is undefined, and it may work on the bench and fail after you touch the board.

**Amp `SD` → the amp board's own `Vin`.** `SD` is shutdown *and* channel select, with a 100 kΩ pull-down inside the chip. Floating therefore means 0 V, which means shut down, which means the amp is completely silent while every I2S signal looks perfect on a scope. This is the single most common "my MAX98357A is dead" cause. Above 1.4 V it runs, in left-channel mode.

Take that 3.3 V from the amp board's own `Vin` pin, not from the DevKit's 3V3 header. Same rail electrically, but it guarantees `SD` never rises before `Vin` does, which is the datasheet's own recommendation for driving `SD` high.

---

## Forbidden pins, and what actually happens

| Pin | Why | If you wire it anyway |
|---|---|---|
| 35, 36, 37 | Octal PSRAM on N16R8 | The 8 MB PSRAM stops working. The pins are on the header and look free — they are not |
| 19, 20 | USB D− / D+ | USB flashing and USB-serial break. GPIO20 is exposed on the header, so this is easy to do by accident |
| **45** | `VDD_SPI` strapping | Held high at reset it switches `VDD_SPI` to 1.8 V, but this module's flash and PSRAM need 3.3 V. The board may not boot at all. Leave it empty and **do not put a pull-up on it** |
| 46 | Boot-message strapping | Sampled at reset; driving it changes boot behaviour |
| 43, 44 | `U0TXD` / `U0RXD` | You lose the serial console you need for debugging |

GPIO45 is why the LCD reset moved to GPIO39. Older notes in this repo had `RST = 45`; that was wrong and is fixed everywhere. If the panel stays black, check `RST` and backlight polarity and `CONFIG_LCD_ST7789_240X320` — not GPIO45.

Also strapping, and best avoided even though we use one: GPIO0 (BOOT, already onboard) and GPIO3 (JTAG source select).

## What is left free

**GPIO2, 17, 18** are free, safe and plain. **GPIO38** is free only on v1.0 boards (v1.1 uses it for the onboard RGB). **GPIO48** is free only on v1.1 boards (v1.0 uses it for the onboard RGB). Leave both header pins unwired either way.

That is enough for an encoder pair or an extra button later. If you need more, the honest candidates are GPIO43/44 by giving up the serial console, and GPIO3 by accepting a strapping pin.

---

## Solder order

Doing it in this order means each stage can be tested before the next one can break it.

1. **Antenna first**, if the module has a U.FL socket, before any Wi-Fi test. Check the band actually covers 2400 MHz — see [hardware-spec.md](hardware-spec.md).
2. **Grounds.** Every module's `GND` to a common point.
3. **3V3** to mic `VDD`, amp `Vin`, LCD `VCC`, TB6612 `VCC`.
4. **The two configuration ties**: mic `L/R` to GND, amp `SD` to amp `Vin`.
5. **Signals**, one bus at a time: mic 4/5/6, then amp 7/15/16, then LCD 21/47/41/40/39/42, then motors 8–14.
6. **R3 10 kΩ** from TB6612 `STBY` to GND, alongside the GPIO14 wire.
7. **Power last**: C1 1000 µF across `VM`–GND with short leads and correct polarity, then the divider `VBAT_SW` → 100 kΩ → GPIO1 → 100 kΩ → GND.

Do not spin a motor before C1 is fitted.

## Meter checks before first power-on

With the battery out and the switch off:

1. **3V3 to GND** — no continuity. A short here is the most common assembly fault.
2. **VBAT_SW to 3V3** — no continuity. These must never meet.
3. **Mic `L/R` to GND** — continuity. This one *should* beep.
4. **Amp `SD` to amp `Vin`** — continuity. Also should beep.
5. **TB6612 `STBY` to GND** — about 10 kΩ, not 0 Ω. Zero means R3 is shorting the pin and the motors will never enable.
6. **Divider** — about 200 kΩ from `VBAT_SW` to GND, about 100 kΩ from GPIO1 to GND.
7. **C1 polarity** — `+` to `VM`. Backwards, an electrolytic vents.

Then follow the bring-up sequence in [../power-design.md](../power-design.md). The check that matters most: with wheels connected, power on and firmware not driving them, **nothing may move, not even a twitch.** A twitch means R3 is missing or not making contact.
