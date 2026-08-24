# Desktop Robot — Product Requirements Document

| Field | Value |
|---|---|
| Status | Draft for review — parts ordered, build not started |
| Version | 0.4 |
| Date | 2026-08-14 |
| Product | Desktop voice companion on wheels |
| Firmware base | Fork [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) |
| Related | [mindmap](../01-brainstorming/desktop-robot-mindmap.svg) · [hardware](../03-hardware/hardware-review.md) · [wiring](../03-hardware/wiring.svg) · [power](../03-hardware/power-design.md) |
| Hardware detail | [pin reasoning](../03-hardware/hardware_doc/pin-config.md) · [part parameters](../03-hardware/hardware_doc/hardware-spec.md) · [dimensions](../03-hardware/desktop-robot-dimensions.xlsx) |

This document freezes the product and architecture decisions from prior design conversations. It is the source of truth for later hardware, circuit, frame, software, and frontend docs.

---

## 1. One-sentence product

A **desk companion** that talks and listens through Xiaozhi AI, shows a full-screen parametric face, and makes short, safe wheel motions as part of its character. Voice is the primary product. Motion is expression, not navigation.

This product type is locked from the design thread (Xiaozhi voice robot + wheels). It is not a mapping rover.

## 2. Goals and non-goals

### Goals

- Hear a wake word, hold a spoken conversation, and speak back.
- Show 21 official Xiaozhi emotions as a custom full-screen big-eye face.
- Move forward / back / left / right / spin when the LLM (or the local web panel) asks.
- Let a phone or laptop on the same Wi-Fi drive face and wheels from a simple HTML UI.
- Run from an onboard 18650: Type-C charge, rocker switch, split motor/logic rails, 1000 µF on VM, and battery voltage on ADC (percent + low-battery cuts motors). Wheels stay still until firmware asks, including through power-on and reset.
- Use official **xiaozhi.me** for ASR / LLM / TTS / OTA.

### Non-goals

- Mapping, SLAM, or floor roaming as a rover.
- Custom wake-word model (use a built-in ESP-SR word).
- Self-hosted backend, custom LLM, or Hermes agent.
- Camera, vision, or a custom PMIC (AXP2101 / SY6970).
- Rewriting Xiaozhi’s voice pipeline, protocol, or Application state machine.
- Shipping a PNG/GIF emotion asset pack.

### Explicit constraint

The robot **cannot hold a conversation offline**. ASR, LLM, and TTS run in the cloud. Without Wi-Fi it can still: detect the wake word, show the face, serve the local web remote, move from panel / MCP / hardcoded commands, and show battery.

---

## 3. Users and success

| User | What “done” looks like |
|---|---|
| Builder (you) | Flash one board, run on battery, talk on xiaozhi.me, see the face, move, see battery %. |
| Desk user | Call the robot, talk, watch eyes react, watch it wiggle, charge from Type-C. |
| Debug user | Open the local web UI on LAN: arrows, emotion, battery. |

**Done means**

1. Wake → listen → reply, with matching face emotion.
2. LLM (or fallback) triggers `self.robot.move` for a short, safe motion.
3. Web UI can move wheels, set emotion, and show battery on the same LAN.
4. A motor command longer than the safety cap stops by itself. Listening blocks motion.
5. Voice WebSocket and local control WebSocket do not block each other.
6. Type-C charges the 18650. Switch cuts the robot. Low battery stops motors. Motor start does not reset the ESP32.

---

## 4. Architecture decision

**Do not rewrite Xiaozhi. Fork it and add seven deltas.**

Keep the upstream tree. Copy the nearest existing board into a **new board directory**. Do not delete other boards (CMake only builds the selected one). Do not edit someone else’s board config (OTA identity would collide with upstream firmware).

```
xiaozhi-esp32 (fork)
├── main/boards/<donor-board>/     # keep as reference
├── main/boards/my-desktop-robot/  # pins, display, MCP, battery ADC, motors
├── main/display/robot_face_*      # LVGL parametric face
└── main/www/                      # local HTTP + WebSocket control panel
```

Upstream still owns: wake word, Opus streaming, protocol, MCP server, Application, OTA client, LCD/audio drivers, `AdcBatteryMonitor`.

We own: board pins, motor HAL, face renderer, local web panel, power wiring, battery ADC hookup, role prompt on xiaozhi.me, unique board name for OTA.

---

## 5. The seven work items

Do these in this order. Each step must work before the next.

| # | Work | Where it lives | Rule |
|---|---|---|---|
| 1 | Board config + pins + APIs | `main/boards/my-desktop-robot/` | Copy `bread-compact-wifi-lcd`, retarget pins. Connect to xiaozhi.me. |
| 2 | Face: keep emotion names, replace drawing | New `RobotFaceDisplay` under `main/display/` | LVGL parametric eyes, not asset PNGs. |
| 3 | Power: battery module + rails | Hardware + `AdcBatteryMonitor` on the board | See §6.3 and `03-hardware/power-design.md`. |
| 4 | Hardcoded motion wrapped as MCP | Board `.cc` `InitializeTools()` | One tool with direction + duration, safety timeout. |
| 5 | Make the model consider motion | **Role prompt on xiaozhi.me**, not firmware | Plus firmware fallback: emotion → tiny motion. |
| 6 | Wi-Fi HTML UI for face, wheels, battery | ESP32 HTTP server + WebSocket | Device is server; Xiaozhi voice WS is outbound client. |
| 7 | Wake UX | ESP-SR model + optional locale strings | Wake **word** is a model, not a prompt. |

---

## 6. Hardware

### 6.1 Required blocks

Locked BOM (see `03-hardware/`):

- ESP32-S3-DevKitC-1 **N16R8** (16 MB flash + 8 MB PSRAM).
- INMP441 I2S mic + MAX98357A + 3 W 8 Ω speaker (`NoAudioCodecSimplex`).
- 2.8" SPI **ST7789V** 240×320, no touch.
- Two TT motors + yellow 70 mm wheels (lab) + TB6612FNG + a ball caster (W420 — measure its height for the spacer).
- **Power:** 18650 cell + holder, TP4056 Type-C with protection, rocker switch, 1000 µF on VM, 100 kΩ / 100 kΩ ADC divider, 10 kΩ `STBY` pull-down, and a 2.4 GHz IPEX antenna if the module is the WROOM-1U variant.

**Status:** ordered 2026-08-13 — 11 items, 4 shops, 547 205 ₫. Motors, wheels, switch, resistors and jumpers come from lab stock. The **1000 µF capacitor is the one required part not yet in hand**, and work item 1 cannot reach a motor test without it. Per-item prices, shops and the checks to run when the parcels arrive are in [hardware-spec.md](../03-hardware/hardware_doc/hardware-spec.md) §1 and §5.

### 6.2 In-tree drivers

| Part | Driver |
|---|---|
| ST7789V 240×320 | `esp_lcd_panel_st7789` / `CONFIG_LCD_ST7789_240X320` |
| INMP441 + MAX98357A | `NoAudioCodecSimplex` |
| Battery voltage | Xiaozhi `AdcBatteryMonitor` (two resistors, GPIO1) |
| TB6612FNG + wheels | **New** — only custom driver |

Donor board: `main/boards/bread-compact-wifi-lcd`.

Both audio parts are strapped to the **left** channel in hardware (mic `L/R` → GND, amp `SD` → amp `Vin`), so the I2S slot must be left in both directions. Mono audio placed in the right slot plays as silence.

**Solder from** [03-hardware/wiring.svg](../03-hardware/wiring.svg). Same GPIOs as `hardware-review.md` §3. Do **not** copy MShop / Wokwi **AI XIAOZHI 2.4INCH** (TJC TM24024) pinouts: that kit uses GPIO1 as LCD CS; we use GPIO1 for battery ADC. LCD is 2.8″ ST7789V, VCC = 3.3 V, no touch, RST on GPIO39 — GPIO45 is `VDD_SPI` strapping on N16R8 and stays empty.

### 6.3 Power (full design)

Detail: [03-hardware/power-design.md](../03-hardware/power-design.md).

```
18650 ──► TP4056 B+/B-          Type-C ──► TP4056 (charge only)
              │
         OUT+ ──► rocker switch ──► VBAT_SW
         OUT- ──► common GND
                      │
         ┌────────────┼────────────┐
         ▼            ▼            ▼
    DevKit 左排 5V  TB6612 VM    R1 100k
    (LDO → 3V3)    + 1000µF        │
         │         → motors     GPIO1
         └─ mic, amp, LCD,         │
            TB6612 VCC          R2 100k → GND
```

- Split rails: logic 3.3 V vs motor `VM`. Never feed motors from DevKit 3.3 V.
- 1000 µF / 16 V on `VM`–GND, next to TB6612.
- TB6612 `STBY` on GPIO14 **plus 10 kΩ to GND**. Never tie `STBY` straight to 3.3 V — that also removes the software stop.
- `AdcBatteryMonitor` on GPIO1. Pack empty 3.3 V / full 4.2 V (pin sees half after the divider).
- Below ~3.5 V pack: stop motors, show `sleepy`, refuse `Move()`.
- Charge with the robot switched off. Do not drive while Type-C is plugged in **on the product schematic**.
- Flash with the rocker **off** (USB only). Product run: USB unplugged and switch on.
- TP4056 OUT is battery voltage (3.0–4.2 V), not a 5 V rail.

**v0 desk (2026-08-24):** pack-only makes the **LCD flicker**, so the demo does **not** run from the 18650. Two 5 V supplies substitute: DevKit **USB stays plugged** (ESP / LCD / 3V3) and the chassis **Type-C was re-soldered** to feed 5 V **directly** into the motor / `VM` rail. Product schematic above is still the target (better cell or 5 V boost). Details: [power-design.md](../03-hardware/power-design.md) “Bench power”.

### 6.4 Frame and enclosure

Not designed yet. Deliberately not specified here either — this section is what the frame has to achieve, not how. Dimensions live in [desktop-robot-dimensions.xlsx](../03-hardware/desktop-robot-dimensions.xlsx).

- **The face has to read as a face across a desk.** The panel only lights up a window of roughly 43 × 58 mm, so the frame must expose all of it and the bezel must not clip the eyes. Held in landscape, as the face renders, that window is wider than it is tall.
- **It must not walk off the desk.** Motion is expression, so the frame should keep the centre of mass low and inside the wheelbase, and short motions must not tip it.
- **Two driven wheels plus one ball caster.** The caster is the third contact point, so it sets both ride height and whether the robot sits level.
- **Charging and the cell must be reachable without tools.** Type-C on an outside wall, the switch somewhere a finger reaches without touching a wheel, and a straight path to insert or remove the 18650.
- **The mic has to hear and the speaker has to be heard.** The microphone's sound port faces outward and stays unobstructed; the speaker needs a real chamber rather than a hole in a flat plate.
- **Flashing must stay possible once it is assembled** — the DevKit's USB port needs to remain reachable, or that wall needs to come off.

Three parts have no published dimensions — the speaker, the ball caster and the antenna — so final geometry is blocked until they arrive and can be measured.

---

## 7. Board config (work item 1)

### 7.1 How to add the board

```text
1. Fork 78/xiaozhi-esp32
2. Copy the closest board, e.g.
   main/boards/<donor>  →  main/boards/my-desktop-robot
3. Edit config.h        → audio / display / button / motor pins
4. Edit config.json     → chip, flash size, partition table
5. Add BOARD_TYPE_MY_DESKTOP_ROBOT in main/Kconfig.projbuild
6. Add the elseif branch in main/CMakeLists.txt
7. idf.py set-target esp32s3 && idf.py fullclean && idf.py menuconfig
```

Do **not** download a random community board and treat it as ours. Use it as a donor, then copy.

Do **not** delete unused boards.

### 7.2 Pin groups in `config.h`

| Group | Typical Xiaozhi fields | Our extras |
|---|---|---|
| Audio I2S | MCLK, BCLK, WS, DIN, DOUT | — |
| Codec I2C | SDA, SCL, I2C address | Skip if `NoAudioCodec` |
| Display | SPI SCK/MOSI/DC/CS, width, height, mirror/flip, backlight | Face uses full screen |
| Buttons | `BOOT_BUTTON_GPIO` | — |
| Motors | — | PWM/DIR per wheel, `STBY` (10 kΩ to GND in hardware) |
| Battery ADC | — | `BATTERY_ADC_GPIO` GPIO1 + divider |

### 7.3 APIs needed

Wake word is **on-device** (ESP-SR). No API.

Conversation needs four cloud pieces. **xiaozhi.me** hosts them; no self-hosted server in this product:

| API | Role | Provider |
|---|---|---|
| ASR | Speech → text | xiaozhi.me |
| LLM | Reply + tool calls | xiaozhi.me |
| TTS | Text → speech | xiaozhi.me |
| OTA URL | Server address + firmware channel | xiaozhi.me |

Cloudflare Workers cannot host a Xiaozhi backend. Cloudflare Pages can host a static control page later, but it still cannot reach the ESP32 without a relay. The product panel is on-device, LAN only.

---

## 8. Voice and network

![Xiaozhi voice pipeline](assets/xiaozhi-voice-pipeline.png)

### 8.1 Device → cloud (Xiaozhi)

Compile-time choice: **WebSocket** or **MQTT+UDP**. Both implement `Protocol`. This product uses **WebSocket**.

```
Mic → I2S → (codec) → ESP-SR wake (offline)
 → Opus binary frames on outbound WebSocket
 → Server: VAD → ASR → intent / function_call → LLM
      ↳ MCP tools/call back to device (motors, etc.)
 → TTS Opus + JSON (emotion, session)
 → Device: play audio + SetEmotion + run MCP
```

MCP tools are advertised at the WebSocket hello/handshake. Official xiaozhi.me **can** call device-side tools. Face strings and `self.robot.move` both work without a self-hosted server.

MQTT+UDP (control on MQTT, audio on UDP) is supported upstream. Not used here — more moving parts, harder to debug.

### 8.2 Device as LAN server (control panel)

```
Browser  --HTTP/WS-->  ESP32 HTTP server  -->  same Move() / SetEmotion()
Phone                  (e.g. :80)               mutex, last-command wins
```

This does **not** collide with Xiaozhi’s voice WebSocket:

| Link | ESP32 role | Peer | Port / URL |
|---|---|---|---|
| Voice | Client | xiaozhi.me | outbound `wss://…/xiaozhi/v1/` |
| Panel | Server | Browser on LAN | local HTTP, WS enabled |

Enable `Component config → HTTP Server` and `CONFIG_HTTPD_WS_SUPPORT`.

Real risk is **RAM** and **command conflict**, not socket clash. All motion goes through one `Move()` with a mutex and last-command-wins. Need PSRAM.

The panel is LAN-only. A Cloudflare Pages UI cannot see the ESP32 from the public internet without a relay. Phone and robot stay on the same Wi-Fi (or robot AP + phone STA).

### 8.3 Backend

**xiaozhi.me.** Device-side MCP (`self.robot.move`) and emotion strings work on the official cloud. No VPS, no Docker, no Cloudflare Workers backend.

**Offline policy:** voice = online. Face, web remote, motors, battery UI stay up if the cloud is down.

---

## 9. Face and emotion (work item 2)

![21 official emotions → parametric big eyes](assets/emotion-big-eyes-design.png)

### 9.1 Contract with Xiaozhi

Keep the official emotion **names**. Change only how they are drawn.

Server JSON (conceptual):

```json
{
  "type": "llm",
  "text": "😊",
  "emotion": "happy"
}
```

If the backend sends a synonym (`smile` → `happy`, `idle` → `neutral`), alias it in `SetEmotion`. Anything else → `neutral`.

Flow (unchanged upstream):

```
backend emotion string
  → Application
  → Board::GetDisplay()->SetEmotion(name)
  → RobotFaceDisplay::SetEmotion
  → LVGL animate to that row in the parameter table
```

Unknown names fall back to `neutral`. Never blank the screen.

### 9.2 Why not an asset pack

The design is **parameterized rounded-rect eyes** (width, height, radius, Y offset, tilt, color, decorations). Exporting 21 full-screen PNGs would:

- kill tweening between emotions
- cost flash (~2.7 MB at 240×240 RGB565, more at larger panels)
- force a full assets rebuild for every tweak

The renderer is LVGL objects + a C parameter table. No `assets.bin` emotion pack. Keep `USE_EMOTE_MESSAGE_STYLE` **off** so we do not take the `EmoteDisplay` + expression-partition path (known failure mode: black screen, `Animation source not set` / `No emoji data found`).

Hearts and sunglasses stay as LVGL shapes, not bitmaps.

### 9.3 Official 21 emotions (must implement)

| name | UI idea |
|---|---|
| `neutral` | Vertical mint rounded rects |
| `happy` | Shorter, higher eyes |
| `laughing` | Inverted-V slits |
| `funny` | Asymmetric eye size |
| `sad` | Tops inward, dim mint |
| `angry` | Red, inward V |
| `crying` | Dim eyes + tears |
| `loving` | Pink hearts |
| `embarrassed` | Eyes + blush |
| `surprised` | Tall wide eyes |
| `shocked` | Larger + shock lines |
| `thinking` | One eye raised |
| `winking` | One eye + one line |
| `cool` | Sunglasses bar |
| `relaxed` | Flat wide eyes |
| `delicious` | Angled eyes + accent dot |
| `kissy` | Dots + floating heart |
| `confident` | One eye tilted in |
| `sleepy` | Thin lines |
| `silly` | Unequal circles + tongue |
| `confused` | One eye tilted out |

Colors: mint = default; red = angry; pink = love/shy; light blue = tears; yellow = delicious accent.

### 9.4 Animation: gaze, not blink

This product does **not** blink. Idle life comes from **saccades** (eyes shift left/right, both eyes together).

| Layer | Behavior |
|---|---|
| Micro-saccade | Every 2–4 s, ±3–6 px X, ±2 px Y, hold 200–400 ms, return |
| Gaze shift | Event-driven, 10–20 px, hold 1–2 s (wake, `thinking`, wait-for-user) |
| Timing | Jump in ~60 ms, `ease_out`. Hold much longer than the move. Slow 500 ms slides are rejected |
| Coupling | Both eyes, same vector. No interocular lag (that reads as squint) |

Per-emotion flags (examples): `surprised`/`shocked` freeze gaze; `sleepy` tiny and slower; `thinking` bias upward; `confused` larger left-right; `loving`/`cool` translate the whole glyph.

Device state: `listening` slight up and hold; `speaking` normal micro-saccade; long `idle` rarer and smaller.

Emotion-to-emotion changes tween (~200 ms), not hard cuts.

### 9.5 Code shape

New class `RobotFaceDisplay : public LcdDisplay` (or the current LCD base in-tree). Override `SetEmotion`. Keep `SetStatus` / `SetChatMessage`.

Board `InitializeDisplay()` constructs `RobotFaceDisplay` instead of stock `SpiLcdDisplay`.

Tune `emotions.h` + renderer in an LVGL **PC simulator** at the **real panel resolution**, then copy into `main/display/`. Do not flash the ESP32 to tweak a radius.

**LVGL** is the embedded UI library Xiaozhi already uses: objects (`lv_obj_t`), styles (radius, color, angle), `lv_anim_t`, `lv_timer_t`. UI work stays on the LVGL thread.

Simulator: `lvgl/lv_port_pc_vscode` or `lvgl/lv_sim_visual_studio`. Drag-and-drop editors (SquareLine, EEZ) are a poor fit for runtime-parameter animation. Confirm Xiaozhi’s LVGL 8 vs 9 before copying samples.

---

## 10. Motion and MCP (work items 3–4)

### 10.1 Tool

Register on the board, not in Application:

```text
name: self.robot.move
direction: forward | backward | left | right | spin
duration_ms: integer, default 500, min 100, max 3000
```

Implementation: LEDC PWM into the motor driver. **Hard stop at max duration** even if the model asks for more. Stop on WS disconnect / new opposite command.

Web UI and MCP both call the same `Move()`.

### 10.2 “Always consider motion”

**Do not fork the firmware control loop for this.** MCP already lets the LLM choose tools. Put the bias in the **xiaozhi.me role prompt** (not in the repo):

> You are a desktop robot with a body. On each reply, decide whether a short motion fits the mood (e.g. spin when happy, small left-right when confused). Motions must be short and natural. Do not move on every sentence.

If the model still rarely calls tools, firmware fallback: `SetEmotion` triggers a tiny default motion.

### 10.3 Where prompts actually live

| Intent | Location | In the firmware tree? |
|---|---|---|
| Persona, “please use move tools” | xiaozhi.me console role prompt | No |
| Wake word (“你好小智”) | ESP-SR model via `sdkconfig` | Model file, not a string |
| Status-bar / locale copy | `main/assets/` locales | Yes |

Changing the wake **phrase** requires a new ESP-SR model (Espressif custom-wake-word flow), not a prompt edit.

---

## 11. Local web UI (work item 5)

The panel is a single page served by the device:

- Emotion buttons (the 21 names)
- Drive pad: forward / back / left / right / spin / stop
- Battery percent and low-battery flag
- Live status (listening / speaking / idle)

Transport: HTTP for the page, WebSocket for commands. Same Wi-Fi as the robot. No Vercel/Cloudflare required.

---

## 12. Implementation sequence

1. Wire power (cell, TP4056, switch, split rails, 1000 µF, `STBY` pull-down) and confirm 3.3 V stable and wheels dead at switch-on.
2. New board directory + pins; stock Xiaozhi talks to xiaozhi.me **on USB first**, then on battery.
3. Hook `AdcBatteryMonitor`; show percent; low-battery lock on `Move()`.
4. LVGL simulator: 21-emotion table + saccade (240×320 / SWAP_XY 320×240).
5. `RobotFaceDisplay` on device.
6. Motor HAL + `self.robot.move` + role prompt + emotion fallback.
7. Local HTTP/WS panel: face, wheels, battery.

Do not spin motors until the capacitor and split rails are in.

---

## 13. Risks

| Risk | Mitigation |
|---|---|
| Motor brown-out | Split VM vs 3.3 V + 1000 µF on VM |
| TP4056 protection trips on stall | No motors while charging; cap; conservative PWM |
| USB and battery fight on 5V pin | Switch off when flashing; USB unplugged when running |
| GPIO35/36/37 | Never wire — PSRAM |
| GPIO45 held high at reset | Never wire — `VDD_SPI` strapping would put flash/PSRAM on 1.8 V. LCD RST is GPIO39 |
| Wheels twitch at boot while GPIO14 floats | 10 kΩ from TB6612 `STBY` to GND, so the bridges are disabled until firmware drives it |
| MCP vs web panel fight over motors | Single `Move()`, mutex, last command wins |
| ESP32 RAM with HTTP+voice+LVGL | N16R8 PSRAM; keep panel page tiny |
| `EmoteDisplay` black screen | Do not enable emote-message style |
| OTA overwrites custom firmware | Unique board type / OTA channel |
| Expecting offline chat | Product copy: chat needs Wi-Fi |
| Caster height vs wheel radius 35 mm | Measure the ordered W420 ball caster, then cut a spacer to 35 mm − its height |
| Antenna ordered is a GSM/GPRS model | Only use it if its band covers 2400 MHz, otherwise a 10 000 ₫ 2.4 GHz IPEX one |
| Cheap 18650 with a fake 4200 mAh claim | Measure sag under motor start; swap the cell or add a 5 V boost if 3V3 dips |
| **Too quiet to be a voice-first product** | The amp gives ~0.6–0.8 W into this speaker on a 3.3 V rail, not the 3 W on the label. If a desk conversation is hard to hear: raise the gain setting, feed the amp battery voltage instead of 3.3 V, or give the speaker a proper enclosure chamber — usually the enclosure helps most |
| Parts arrive wrong or unusable | Five arrival checks in [hardware-spec.md](../03-hardware/hardware_doc/hardware-spec.md) §5: antenna band, protected charger variant, driver chip marking, cell sag, caster height |

---

## 14. Open items

Hardware BOM is locked in `03-hardware/`. Still to pick at build time:

1. Exact ST7789 invert / SWAP_XY after first image on the 2.8" panel.
2. Max PWM duty (start conservative so it cannot leave the desk).
3. Built-in ESP-SR wake-word model (do not train a custom word).
4. Whether the panel also raises a soft-AP for demos with no home Wi-Fi.
5. Frame geometry — blocked on measuring the speaker, caster and antenna (§6.4).
6. Whether the speaker is loud enough for desk conversation at the default gain, or needs the louder wiring option.

---

## 15. Glossary

| Term | Meaning |
|---|---|
| Xiaozhi | Open-source ESP32 voice robot firmware + cloud (xiaozhi.me) |
| MCP | Model Context Protocol; device exposes tools the LLM can call |
| ESP-SR | On-device speech recognition; wake word only in this product |
| LVGL | Graphics library used by Xiaozhi’s display stack |
| Donor board | Existing `main/boards/*` we copy, then retarget |
| Saccade | Fast gaze jump; substitute for blinking |
| Role prompt | Server-side persona text; not stored in firmware |
