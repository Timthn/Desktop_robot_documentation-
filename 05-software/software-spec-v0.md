# Desktop Robot — Software spec v0

| Field | Value |
|---|---|
| Status | **v0 draft** — follow this, then ask / answer the questions in §12 |
| Date | 2026-08-18 |
| Product | Desk voice companion on wheels |
| Firmware base | Fork [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) |
| Cloud | Official [xiaozhi.me](https://xiaozhi.me) — no self-hosted server in v0 |
| Hardware truth | [pin-config.md](../03-hardware/hardware_doc/pin-config.md) · [hardware-spec.md](../03-hardware/hardware_doc/hardware-spec.md) · [prd.md](../02-product/prd.md) |

This file is the **software** source of truth. If it disagrees with the PRD on the face renderer, this spec wins for v0 (PNG mapping + cheap motion). Hardware pins still follow `pin-config.md`; if this file and the SVG disagree, the SVG wins.

Do not start PWM / MCP until Phase A (stock Xiaozhi voice) and Phase B (face) both work on the desk.

---

## 1. What v0 is deciding

### Keep from the PRD (do not reopen)

- Fork upstream. Add a **new board**. Do not edit `bread-compact-wifi-lcd` in place (OTA would collide).
- Do not rewrite Application, the voice WebSocket, or ESP-SR.
- Emotion **names** stay the official 21. Mapping happens in `SetEmotion`.
- Cloud is xiaozhi.me. Device-side MCP is enough for wheels.
- Unique board type / OTA channel.
- `USE_EMOTE_MESSAGE_STYLE` **off**. Do not use [xiaozhi-assets-generator](https://github.com/78/xiaozhi-assets-generator) / `assets.bin` for the face. (See §1.1.)
- **Battery hardware is on hold.** Phase A runs from **USB only**. Do not wire `AdcBatteryMonitor` / low-battery `Move()` lock until the pack is trustworthy. If a rocker is already in circuit and fights the USB 5V pin, still flash with the switch **off**; otherwise ignore the battery sentence.
- LCD RST is **GPIO39**, never GPIO45. Matches [pin-config.md](../03-hardware/hardware_doc/pin-config.md) (donor board uses 45 — we must change it).
- **Chat text is test-only.** Product is face + voice. Keep Xiaozhi’s `SetChatMessage` through Phase A / LCD bring-up so you can see the model reply without guessing the speaker. After voice is proven, override `SetChatMessage` to a no-op so the PNG is not covered. Do not ship a scrolling transcript.
- **RGB LED is onboard**, not a jumper. GPIO38 and GPIO48 on the header stay **empty**. Firmware `BUILTIN_LED_GPIO` is 48 (DevKitC-1 v1.0) or 38 (v1.1). Empty headers are correct; do not solder a second LED there.

### Changed from the PRD for v0 (on purpose)

PRD §9 wanted LVGL parametric eyes and listed PNG packs as a non-goal. Chat since then chose:

> Keep Xiaozhi’s `emotion` string. Draw a **full-screen face**. Put art in our tree. Do not take the official emoji-partition path.

v0 therefore ships **21 full-screen bitmaps + a thin liveliness layer**, not a parameter table of eye geometry. Parametric LVGL eyes remain a **v1** option if the PNG face feels dead after Phase B3.

Art path (locked 2026-08-20): you supply the design; we **generate 21 PNGs** from it, then **map** `emotion` → file. That is still “our tree”, not Xiaozhi’s emoji partition.

### 1.1 What `USE_EMOTE_MESSAGE_STYLE` / `assets.bin` actually is

Xiaozhi can draw a face two ways:

| Path | What it is | We use it? |
|---|---|---|
| **Official emoji partition** | Flash has a SPIFFS/assets slot. [xiaozhi-assets-generator](https://github.com/78/xiaozhi-assets-generator) packs wake-word models + Twemoji + fonts into `assets.bin`. Firmware `EmoteDisplay` reads that partition. Needs `USE_EMOTE_MESSAGE_STYLE` **on**. | **No.** Known failure: black screen, `Animation source not set` / `No emoji data found`. |
| **Our `SetEmotion` mapping** | Cloud still sends `"emotion": "happy"`. We override `SetEmotion` and show **our** 320×240 PNG (or LVGL `.c`). Files live in `main/assets/faces/` and are compiled in. | **Yes.** |

“Do not take the official emoji-partition path” means: leave emote/expression partition **off** in menuconfig; never flash a generator `assets.bin` as the face. You can still use the generator later for a **custom wake-word model pack** — that is a different file, after voice works.

“Parametric / asset” in this spec = **21 named files we generate from your art**, not Espressif/Xiaozhi’s partition format.

### Cheap liveliness (in scope, because it is not a second renderer)

| Layer | What | Why it is cheap |
|---|---|---|
| Crossfade | 150–200 ms opacity between two `lv_img` | No new assets |
| Idle bob | Whole face ±3–6 px X, ±2 px Y every 2–4 s | Same saccade idea as the PRD, applied to the bitmap |
| State | `listening` slightly larger / brighter; `speaking` faster bob; `idle` rarer | Reads `Application` device state, no new protocol |
| Hard cut | Forbidden | Feels like a slide deck |

Out of v0: per-eye pupils, blink, GIF, downloading faces from a URL, `EmoteDisplay`.

---

## 2. Code tree (what we add vs what we leave)

Firmware lives in a **separate git repo** (the fork), not inside this documentation repo.

```
xiaozhi-esp32/                          # your fork of 78/xiaozhi-esp32
├── main/
│   ├── boards/
│   │   ├── bread-compact-wifi-lcd/     # DONOR — copy, then leave it alone
│   │   └── desktop-robot/              # OURS
│   │       ├── desktop_robot_board.cc  # WifiBoard: pins, display, MCP, battery, motors
│   │       ├── config.h                # every GPIO + LCD geometry
│   │       ├── config.json             # type/target/16MB flash
│   │       ├── motor_driver.{h,cc}     # TB6612 PWM HAL  (Phase C)
│   │       └── README.md
│   ├── display/
│   │   ├── lcd_display.*               # upstream — do not fork unless forced
│   │   └── robot_face_display.{h,cc}   # OURS: SetEmotion → PNG + bob
│   ├── assets/faces/                   # SOURCE pngs (320×240). Not read at runtime.
│   │   ├── neutral.png
│   │   ├── happy.png
│   │   └── … (21 names, see §8.3)
│   ├── Kconfig.projbuild               # add BOARD_TYPE_DESKTOP_ROBOT
│   └── CMakeLists.txt                  # elseif → BOARD_DIR desktop-robot
└── sdkconfig                           # generated; do not hand-edit as source of truth
```

Documentation repo stays:

```
desktop_robot_documentation/
├── 02-product/prd.md
├── 03-hardware/…
├── 04-frame/…
└── 05-software/software-spec-v0.md     # this file
```

Art workflow: edit PNG in `main/assets/faces/` → conversion script (LVGL image / RGB565 `.c` or a littlefs image) → compile. The device never `fopen("happy.png")`.

---

## 3. Environment setup (do this first)

Upstream now prefers **ESP-IDF v6.0.2** ([xiaozhi-esp32 README](https://github.com/78/xiaozhi-esp32)). Use that, not a random 5.x install.

### 3.1 Tools (Windows — you)

**Do not use PlatformIO** for this firmware. `78/xiaozhi-esp32` is an **ESP-IDF CMake** tree (`idf.py`). PlatformIO can wrap IDF for other projects; it will fight this repo’s `sdkconfig` / managed components / ESP-SR. Official path: **VS Code or Cursor + Espressif IDF extension**, IDF **v6.0.2**.

`<you>` in clone URLs is a **placeholder for your GitHub username**, not a literal folder. After you fork, the URL looks like `https://github.com/aazh0/xiaozhi-esp32.git`.

**You do these yourself:**

1. Browser: open [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) → **Fork** (your account).
2. Install [ESP-IDF v6.0.2](https://github.com/espressif/esp-idf/releases/tag/v6.0.2) via VS Code / Cursor **Espressif IDF** extension (or Espressif’s Windows installer). Pick the IDF terminal, not a random PowerShell.
3. Clone **your fork** (replace `YOUR_GITHUB_USER`):
   ```text
   git clone --recursive https://github.com/YOUR_GITHUB_USER/xiaozhi-esp32.git
   cd xiaozhi-esp32
   idf.py set-target esp32s3
   ```
4. USB: DevKitC-1 = onboard USB-serial. Windows may need the [Espressif USB driver](https://dl.espressif.com/dl/idf-driver/). Device Manager shows `COM*`.
5. First flash uses the **donor board** in menuconfig (next section). Creating `desktop-robot/` comes after that build works.

Stay on Windows for this tree. Linux is faster but not required.

### 3.2 First build: donor board, not ours

Before you create `desktop-robot/`, prove the toolchain with the donor (audio pins already match ours; **LCD RST does not**).

```text
idf.py set-target esp32s3
idf.py fullclean
idf.py menuconfig
```

Menu (names drift slightly by version; look for Xiaozhi / Board):

| Path | v0 value | Why |
|---|---|---|
| Board Type | `Bread Compact WiFi + LCD` **only for the first bring-up** | Proves the toolchain. Audio pins match ours; **RST does not** (donor=45, we=39). |
| LCD Type | `ST7789, 240×320` (`CONFIG_LCD_ST7789_240X320`) | **This is the 2.8″ TFT we bought** (ST7789V, 240×320, no touch). Not ILI9341, not 2.4″. |
| If colours are inverted | try `ST7789 240×320 NO IPS` | Same panel, different invert bit. |
| Flash size | **16 MB** (N16R8) | Matches the DevKit. |
| Partition table | default 16 MB (`partitions/v2/16m.csv` if offered) | |
| Connection | **WebSocket** (not MQTT+UDP) | |
| Wake word | built-in **Hi ESP** / `wn9_hiesp` for first English bring-up | See §3.4. Not 「你好小智」 if UI language is English. |
| Language | **en-US** | UI / prompts. Conversation language is also set on xiaozhi.me. |
| Emote / expression partition | **off** | §1.1 — not our face path. |

Then:

```text
idf.py build
idf.py -p COMx flash monitor
```

Rocker switch **off** while flashing **if the battery path is connected** (USB vs `VBAT_SW` on the DevKit `5V` pin). Battery module on hold → USB-only is OK; leave the pack disconnected.

**Stop here if this build fails.** Do not add a custom board on a broken IDF install.

### 3.3 Then add our board

Copy, then retarget. Official steps: [custom-board.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/custom-board.md).

```text
main/boards/bread-compact-wifi-lcd  →  main/boards/desktop-robot
```

Must change immediately (donor is wrong for this robot):

| Item | Donor | Ours |
|---|---|---|
| `DISPLAY_RST_PIN` | GPIO **45** | GPIO **39** |
| Board `config.json` `type` / `name` | `bread-compact-wifi-lcd` | `desktop-robot` (lowercase, hyphens only) |
| Flash in `sdkconfig_append` | often 8 MB | **16 MB** |
| Motors / battery macros | absent | Motors in Phase C. **Battery ADC: hold** — do not add until pack is OK. |

Also:

1. `main/Kconfig.projbuild` → `BOARD_TYPE_DESKTOP_ROBOT`, `depends on IDF_TARGET_ESP32S3`.
2. `main/CMakeLists.txt` → `elseif(CONFIG_BOARD_TYPE_DESKTOP_ROBOT)` → `BOARD_DIR "desktop-robot"`, font `font_puhui_basic_20_4` (240×320 class).
3. `idf.py fullclean` then menuconfig → select **Desktop Robot**.
4. Or: `python scripts/build.py desktop-robot --language en-US --wake-word hiesp`

Do **not** delete other boards.

### 3.4 Wake word: “hello momo” is not a menuconfig string

You **cannot** type `hello momo` into LCD type / language and have it work. Wake is an **ESP-SR neural model**, not a prompt.

| Want | How | When |
|---|---|---|
| English, works today | Menuconfig: built-in WakeNet9 **Hi ESP** (`wn9_hiesp`) or another listed English word | **v0 / Phase A** |
| 「你好小智」 | `nihaoxiaozhi` | Only if you switch language back to zh-CN |
| **hello momo** (your own phrase) | S3 + PSRAM: Xiaozhi `USE_CUSTOM_WAKE_WORD` / MultiNet, or Espressif custom WakeNet training. English phrase, not pinyin. Threshold tuning. | **After Phase A.** Do not block first conversation on this. |

Exact wake-word flag: `python scripts/build.py --list-wake-words` after IDF is configured.

---

## 4. Keys, secrets, and where they actually live

There is **no OpenAI / Qwen API key in the firmware** for this product. ASR / LLM / TTS keys live on xiaozhi.me.

| Secret | Where it lives | In git? |
|---|---|---|
| Wi-Fi SSID / password | Device NVS, written by captive portal | **No** |
| Xiaozhi device identity | NVS after activation | **No** |
| LLM / ASR / TTS API keys | [xiaozhi.me](https://xiaozhi.me) console | **No** |
| Role prompt / persona | xiaozhi.me agent / role text | **No** |
| OTA URL | Compile default `CONFIG_OTA_URL` = official; can override in AP “advanced” | Official URL may be in sdkconfig; do not commit a private server |
| Board type string | `config.json` `"type": "desktop-robot"` | Yes — this is identity, not a key |

### 4.1 Wi-Fi (device, not the repo)

1. First boot (or hold BOOT / click during `kDeviceStateStarting`) enters AP mode. SSID like `Xiaozhi-XXXX`.
2. Phone on **2.4 GHz** (5 GHz will not work). iPhone hotspot: enable max compatibility.
3. Browser `192.168.4.1` → pick home SSID → password → save.
4. Advanced: leave OTA as official unless you self-host later.

Do not hardcode Wi-Fi in `config.h`.

### 4.2 xiaozhi.me (the only “key” ceremony)

1. Register at [xiaozhi.me](https://xiaozhi.me).
2. Device on Wi-Fi, wake it. It should **speak a 6-digit code**.
3. Console → **设备管理** → **添加设备** → enter the code.
4. Device appears online. Chat now uses the cloud models attached to your account.

If you never add the device, wake word may work on-device but conversation will not.

### 4.3 Console settings that matter for v0

Do these after the device shows up, **before** writing motor MCP:

| Setting | v0 |
|---|---|
| Model | default Qwen realtime is fine |
| Role / 人设 | desk robot; later add “you may call move tools; keep motions short” (Phase C) |
| Language | 中文 |
| MCP | leave on — device tools advertise themselves |
| OTA | default official channel. Unique `desktop-robot` type so stock breadboard firmware cannot overwrite us |

No firmware change is required for the role prompt. Do not put the persona in the repo.

---

## 5. Config cheat-sheet (ours)

### 5.1 `config.h` pin groups

Copy names from the donor audio block (they already match). Then overlay:

```text
# Audio — already correct on the donor
AUDIO_I2S_MIC_GPIO_WS    4
AUDIO_I2S_MIC_GPIO_SCK   5
AUDIO_I2S_MIC_GPIO_DIN   6
AUDIO_I2S_SPK_GPIO_DOUT  7
AUDIO_I2S_SPK_GPIO_BCLK  15
AUDIO_I2S_SPK_GPIO_LRCK  16
# Hardware: mic L/R → GND, amp SD → amp Vin. Codec = NoAudioCodecSimplex.

BOOT_BUTTON_GPIO         0
BUILTIN_LED_GPIO         48   # onboard WS2812. v1.1 DevKit = 38. Header 38/48 stay unwired.

DISPLAY_CLK_PIN          21
DISPLAY_MOSI_PIN         47
DISPLAY_CS_PIN           41
DISPLAY_DC_PIN           40
DISPLAY_RST_PIN          39   # NOT 45
DISPLAY_BACKLIGHT_PIN    42

MOTOR_PWMA               8    # left speed
MOTOR_AIN1               9
MOTOR_AIN2               10
MOTOR_PWMB               11   # right speed
MOTOR_BIN1               12
MOTOR_BIN2               13
MOTOR_STBY               14   # plus 10 kΩ to GND in hardware

BATTERY_ADC_GPIO         1    # ADC1_CH0, after 100k/100k divider
```

LCD geometry starts as donor `CONFIG_LCD_ST7789_240X320` (240×320, `SWAP_XY false`). After the first colour-bar, lock invert / mirror / swap in **our** `config.h` (PRD open item). Chassis face is landscape; expect to end at **320×240 with `DISPLAY_SWAP_XY true`**. Face PNGs are drawn in that final orientation.

### 5.2 `config.json` (sketch)

```json
{
  "type": "desktop-robot",
  "target": "esp32s3",
  "builds": [
    {
      "name": "desktop-robot",
      "sdkconfig_append": [
        "CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y",
        "CONFIG_PARTITION_TABLE_CUSTOM_FILENAME=\"partitions/v2/16m.csv\""
      ]
    }
  ]
}
```

Do not put language or wake-word in this file (upstream rule).

---

## 6. Hardware bring-up tests (one bus at a time)

Follow solder order in [pin-config.md](../03-hardware/hardware_doc/pin-config.md) § Solder order. Meter checks there **before** first power-on. C1 must exist before any motor spin.

Pass/fail is serial log + one human observation. Do not write a test framework.

### T0 — Power, wheels must be dead

- Switch on, firmware **not** driving motors (or not flashed yet).
- 3V3 stable (note AMS1117 headroom: if 3V3 < ~3.2 V, see power-design).
- **Nothing twitches.** A twitch means R3 is missing.

### T1 — USB serial + LED

- `idf.py flash monitor`, BOOT button logs clicks.
- Look at the **tiny square RGB on the DevKit PCB** (near the ESP32 / USB), not at header 38/48. Those pins have no jumper on purpose.
- If that square never changes colour, swap `BUILTIN_LED_GPIO` 48 ↔ 38. Do not rewire. A clone with no WS2812 can skip this test.

### T2 — LCD

- Stock `SpiLcdDisplay` from the donor class is enough.
- Expect a Xiaozhi status / default face.
- Failures: black → RST/BL polarity, `CONFIG_LCD_ST7789_240X320` vs `_NO_IPS`, RST still on 45 by mistake.
- Tune `INVERT_COLOR` / `MIRROR_*` / `SWAP_XY` until a known colour and text are upright. **Write the locked values into this spec when you know them** (question Q1).

### T3 — Speaker

- Wake word or boot prompt should be audible.
- Silence + perfect I2S on a scope → amp `SD` not tied to `Vin`.
- Too quiet is expected (~0.6–0.8 W at 3.3 V). Enclosure later; v0 only needs “heard across a desk”.

### T4 — Mic

- Wake **Hi ESP**. Serial should show wake.
- Wake never fires: `L/R` not grounded (right-channel silence), or WS/SCK/SD swapped.

### T5 — Wi-Fi + xiaozhi.me (Phase A gate)

- Provision Wi-Fi (§4.1).
- Wake → 6-digit code → add device on xiaozhi.me.
- Hold a 20-second conversation. Log should show `emotion=` on replies.
- **This is the first software milestone.** Face is still upstream default. Motors still unused.

### T6 — Battery ADC (**HOLD** — skip until pack is trusted)

- Do not block Phase A/B/C on this.
- Later: `AdcBatteryMonitor` on GPIO1. GPIO1 must not be LCD CS.

### T7 — Motors (Phase C only)

- C1 fitted. Switch on, still no twitch at idle.
- Firmware `Move(forward, 300)` — short, desk-safe.
- Backward wheel: swap `AIN1`/`AIN2` (or B) in firmware, do not resolder.

Antenna: if the module has U.FL, fit a 2.4 GHz antenna before T5. GSM-only antennas fail Wi-Fi mysteriously.

---

## 7. Development phases

```text
Phase 0  Toolchain + donor flash
Phase A  Our board pins + stock Xiaozhi voice + xiaozhi.me   ← gate
Phase B  Face module (PNG map → liveliness)
Phase C  Motor PWM HAL + MCP self.robot.move + role prompt
Phase D  Local web panel (PRD work item 6) — after C
```

Rule: **do not start the next phase’s code until the previous gate is green on hardware**, except that PNG art can be drawn in parallel during Phase A.

---

## 8. Phase B — Face module (first custom software)

### 8.1 Contract (unchanged upstream)

```text
cloud JSON  emotion: "happy"
  → Application
  → Board::GetDisplay()->SetEmotion("happy")
  → RobotFaceDisplay::SetEmotion
  → show faces/happy  (+ crossfade, start bob)
```

Synonyms in `SetEmotion` only: `smile` → `happy`, `idle` → `neutral`. Unknown → `neutral`. Never blank the screen.

Do not parse the emoji character (`😊`). The key is the English `emotion` string.

### 8.2 Class shape

```text
RobotFaceDisplay : public LcdDisplay   (or current LCD base)
  override SetEmotion(const char* emotion)
  keep SetStatus from parent (Q3 still open)
  Phase A: keep SetChatMessage (debug text on screen)
  After A: override SetChatMessage to no-op (product is face + speaker)
```

Board `InitializeDisplay()` constructs `RobotFaceDisplay` instead of `SpiLcdDisplay`.

Two `lv_img` (front / back) for crossfade. One `lv_timer` for bob. Read `Application::GetDeviceState()` for listening vs speaking.

### 8.3 The 21 files

Filenames **are** the protocol names:

`neutral` `happy` `laughing` `funny` `sad` `angry` `crying` `loving` `embarrassed` `surprised` `shocked` `thinking` `winking` `cool` `relaxed` `delicious` `kissy` `confident` `sleepy` `silly` `confused`

Canvas: **final panel orientation** (likely 320×240). Fill the active area; the glass only lights ~58×43 mm, so do not put important pupils in a fat bezel.

Flash budget: 320×240 RGB565 ≈ 150 KB/frame × 21 ≈ 3.1 MB uncompressed. 16 MB flash can hold it if we store compressed PNG and decode one frame into PSRAM (N16R8 has 8 MB). v0 implementation choice (pick in Q2): either LVGL `.c` arrays or decode-from-flash. Do not ship 21 raw RGB565 copies plus firmware plus wake models if the linker complains — then compress.

### 8.4 Bring-up inside Phase B

1. **B1** One test image (solid colour + a face doodle) via `SetEmotion("neutral")` from a BOOT long-press or a temporary `SetEmotion` in `InitializeDisplay`. Proves SPI + orientation.
2. **B2** Map all 21; cycle them from serial or a stub. Confirm cloud `emotion=` hits the right file.
3. **B3** Crossfade + idle bob + listening/speaking. If bob fights SPI bandwidth, drop bob first, keep crossfade.

### 8.5 Explicit non-goals for B

- `assets.bin` / assets-generator / `EmoteDisplay`
- GIF
- Closing the status bar (unless it covers the pupils — then shrink, do not rewrite LVGL)

---

## 9. Phase C — PWM + MCP (plan only)

Do not implement until B2 works.

### 9.1 HAL (`motor_driver`)

One function the rest of the world calls:

```text
Move(direction, duration_ms)
  direction: forward | backward | left | right | spin
  duration_ms: default 500, min 100, max 3000  — hard stop even if the model asks for more
```

- LEDC PWM on GPIO8 / 11. Direction pins 9/10 and 12/13. `STBY` high only while moving.
- Mutex. Last command wins. Listening state **blocks** motion (PRD).
- Pack voltage &lt; ~3.50 V (GPIO1 ~1.75 V) → refuse Move, optional `sleepy` face. **Skip this check while battery is on hold.**
- Conservative duty in v0 (open item: exact %). Start low enough that it cannot leave the desk.
- Do not `Move` while Type-C is charging (product rule; if we cannot detect charge, document “switch off to charge”).

### 9.2 MCP

Register in `desktop_robot_board.cc` `InitializeTools()`, not in Application. See [mcp-usage.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/mcp-usage.md).

```text
name: self.robot.move
description: Short desk-safe motion. Expression, not navigation.
properties:
  direction: string  forward|backward|left|right|spin
  duration_ms: int   100–3000, default 500
callback: MotorDriver::Move(...)
```

Built-in tools (`self.get_device_status`, volume, brightness) stay. We add this one.

### 9.3 Make the model actually call it

Firmware does not contain the persona. After the tool exists:

1. xiaozhi.me role prompt: you have a body; short motions that fit the mood; not every sentence.
2. Fallback if the model never calls tools: `SetEmotion("happy")` → tiny `spin` / `confused` → left-right. Must be easy to disable.

### 9.4 Wiring note

If a wheel is reversed, swap that side’s IN1/IN2 in `config.h`.

---

## 10. Phase D — later (not blocking)

On-device HTTP + WebSocket panel: 21 emotion buttons, drive pad, battery %. Same `Move()` / `SetEmotion()`. LAN only. Needs PSRAM (we have it). Enable httpd WS in menuconfig when we get here.

---

## 11. Risks that affect software

| Risk | Software response |
|---|---|
| Donor RST = 45 | Our board uses 39 from day one |
| `EmoteDisplay` black screen | Emote style off; our `lv_img` path |
| OTA overwrites custom firmware | Unique `desktop-robot` type |
| RAM: voice + LVGL + later HTTP | N16R8 PSRAM; one decoded face in PSRAM |
| Motor brown-out | No PWM until C1; split VM; cap duration and duty |
| GPIO14 float at boot | Hardware R3; firmware only raises STBY in Move |
| USB vs battery on 5V pin | Flash switch-off; run USB-unplugged |

---

## 12. Questions to refine this spec (answer these next)

Reply with numbers. Skip any that are still unknown; they stay open items.

**Q1. LCD geometry after T2.** Invert? SWAP_XY? Mirror X/Y? (This locks PNG size.)

**Q2. Face storage.** **Locked (a) for first bring-up:** 21 LVGL C arrays / compiled-in images generated from your art. (b) littlefs later if flash is tight.

**Q3. Status bar.** Keep Xiaozhi’s top bar on the face, or hide it so the PNG is truly full-bleed?

**Q4. Chat text on screen.** **Locked:** product = face + voice, no transcript. Keep Xiaozhi chat text **only while testing** Phase A / LCD orientation. Then disable `SetChatMessage`.

**Q5. First wake word.** **Locked:** v0 = built-in **Hi ESP**. Custom **hello momo** after Phase A.

**Q6. Motor v0 duty.** e.g. 30 / 40 / 50 %? Max duration 1000 vs 3000 ms?

**Q7. Emotion → motion fallback.** Want it in v0, or role-prompt only until we see the model’s tool use?

**Q8. RGB LED pin.** **Locked as “onboard, headers empty”.** You did not miss a wire. GPIO38 and GPIO48 on the pin header stay unused. The WS2812 is already on the DevKit; firmware drives 48 (v1.0) or 38 (v1.1). Do not treat empty 38/48 as a soldering error. If the square LED never lights after T1, only then swap the macro. Some clones have no RGB — then skip.

**Q9. Repo name / GitHub visibility.** Fork only, or also a second repo that submodules the fork + this documentation?

**Q10. Face art source.** **Locked:** you send the design; we generate 21 PNGs + mapping. Parametric LVGL eyes = v1.

---

## 13. Definition of done (v0)

1. `desktop-robot` board builds, flashes, unique OTA type.
2. Wake → xiaozhi.me conversation, 20 s, on our pins (RST 39, simplex I2S).
3. Cloud `emotion` changes the full-screen face; unknown names → `neutral`.
4. Idle face is not a frozen poster (bob or crossfade visible).
5. `self.robot.move` exists, hard-capped, desk-safe; role prompt mentions it.
6. Wheels do not move at power-on.
7. No API keys in the git tree.

When this list is true, open v0.1 for the LAN panel and duty-cycle tuning — not before.
