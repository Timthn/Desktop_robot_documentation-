# Desktop Robot — Software spec v0

| Field | Value |
|---|---|
| Status | **v0 demo prep** — Phase A + face v0 + T3 + **T7 motors** done; Vietnam KB + role prompt on cloud; battery ADC still off; desk power = USB + rewired Type-C |
| Date | 2026-08-24 (synced to local `desktop-robot/` config, not necessarily `origin/main`) |
| Product | Desk voice companion on wheels |
| Firmware base | Fork [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) → [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) |
| Cloud | Official [xiaozhi.me](https://xiaozhi.me) — no self-hosted server in v0 |
| Hardware truth | [pin-config.md](../03-hardware/hardware_doc/pin-config.md) · [hardware-spec.md](../03-hardware/hardware_doc/hardware-spec.md) · [prd.md](../02-product/prd.md) |

This file is the **software** source of truth. If it disagrees with the PRD on the face renderer, this spec wins for v0 (PNG mapping + cheap motion). Hardware pins still follow `pin-config.md`; if this file and the SVG disagree, the SVG wins.

**Order locked 2026-08-20:** Phase A board folder + **landscape LCD** → **Phase C motors** → Phase B face polish.

**Checkpoint 2026-08-24 (local `Desktop_AI_buddy` `desktop-robot/` + desk):**

- **Phase A / Q1 locked** in `main/boards/desktop-robot/config.h`: RST **39**, landscape **320×240**, `SWAP_XY true`, `MIRROR_X true`, `MIRROR_Y false`, `INVERT_COLOR true`.
- **Face v0** on device; chat + status bar still on (Q3/Q4).
- **T3 speaker pass.** Audio simplex pins 4/5/6 + 7/15/16.
- **Motors on desk (T7 pass).** Forward/back OK after invert flags. Turns and `turn_around` are **good enough at 50%** for the demo (keep firmware **800 ms** / **1600 ms**). Do **not** `MOTOR_SWAP_LR` — that pairing stopped motion; L/R is a **role-prompt map** (user left → `spin_right`). Role prompt is **pasted** on xiaozhi.me.
- **Open-loop (current `motor_driver.h`):** default duty **50%** (clamp **25–80** via MCP `duty_percent`); command cap **8000 ms**; gesture cap **1500 ms**; default forward **3000 ms**, backward **2000 ms**, 90° **800 ms**, `turn_around` **1600 ms**. (2026-08-21 at **35%** needed ~3200 ms for a full circle; that is historical — do not bump constants without a new stopwatch.)
- **MCP on the flashed app:** `self.robot.move` (`action`, `duration_ms`, `duty_percent`, `style`, `sequence`), `self.robot.stop`, `self.robot.quiet`, `self.robot.standby`. Never raw PWM ticks.
- **Battery:** `BATTERY_MONITOR_ENABLE 0`, `BATTERY_LOW_MOTOR_LOCK 0` until divider on GPIO1.
- **Emotion fallback:** `MOTOR_EMOTION_FALLBACK_ENABLE 0` (random wheel twitches). Face still follows WebSocket `emotion`.
- **Desk power (not the product schematic):** pack-only **flickers the LCD**, so v0 runs on **two 5 V supplies**. DevKit **USB stays plugged** (ESP / LCD / 3V3 / audio / TB6612 `VCC`). Chassis **Type-C was re-soldered** as a **direct 5 V inlet** for motors / `VM`. Common GND. Do not tie pack `OUT+` to DevKit `5V` while USB is live. Product 18650 + TP4056 remains [power-design.md](../03-hardware/power-design.md).
- **Wake greeting:** one sentence — `Hey, I'm here.`
- **Demo content:** Vietnam KB **uploaded** to xiaozhi.me. Ceremony remarks still via **prompt + KB** (no ceremony MCP). See [demo-knowledge-base-vietnam.md](demo-knowledge-base-vietnam.md).

**Next on the bench:** T6 after the battery divider (do not enable ADC on a floating GPIO1). Do not 2S-series the 18650s. Do not unplug DevKit USB during the demo (LCD flicker). Product pack-only stays blocked until a better cell or 5 V boost.

---

## 1. What v0 is deciding

### Keep from the PRD (do not reopen)

- Fork upstream. Add a **new firmware board folder**. That is a software pin table, **not a new PCB**. Hardware is already wired per [pin-config.md](../03-hardware/hardware_doc/pin-config.md) — do not resolder for “custom board”. Do not edit `bread-compact-wifi-lcd` in place (OTA would collide).
- Do not rewrite Application, the voice WebSocket, or ESP-SR.
- Emotion **names** stay the official 21. The cloud JSON field `emotion` **is** the display contract: every voice reply that includes it must change the face on this board. Mapping happens in `SetEmotion`. Do not invent a second emotion channel.
- Cloud is xiaozhi.me. Device-side MCP is enough for wheels.
- Unique board type / OTA channel.
- `USE_EMOTE_MESSAGE_STYLE` **off**. Do not use [xiaozhi-assets-generator](https://github.com/78/xiaozhi-assets-generator) / `assets.bin` for the face. (See §1.1.)
- **Battery hardware is in hand, not trusted yet.** Pack-only **flickers the LCD**, so the desk demo uses **USB (logic/screen, stay plugged)** + **Type-C rewired as 5 V motor inlet**. Firmware has `AdcBatteryMonitor` behind `BATTERY_MONITOR_ENABLE` (default 0) and a low-battery `Move()` lock behind `BATTERY_LOW_MOTOR_LOCK` (default 0). Do not turn those on until the 100 kΩ / 100 kΩ divider is soldered and GPIO1 reads ~2.10 V at a full cell. Never series two 18650s into the TP4056.
- LCD RST is **GPIO39**, never GPIO45. Matches [pin-config.md](../03-hardware/hardware_doc/pin-config.md) (donor board uses 45 — we must change it). This unit’s donor LCD happened to image on RST 45 (2026-08-20); **still copy to `desktop-robot/`** before motors / landscape — do not keep developing on the donor folder.
- **Chat text and status bar stay through bring-up.** Product is still face + voice (no transcript). Keep Xiaozhi `SetChatMessage` **and** the top status bar until face art ships. Then hide both together so the PNG is not covered. Do not ship a scrolling transcript.
- **Speak English.** Firmware UI language **en-US**, wake **Hi ESP**, xiaozhi.me conversation language **English**. Role prompt in English.
- **RGB LED is onboard**, not a jumper. GPIO38 and GPIO48 on the header stay **empty**. Firmware `BUILTIN_LED_GPIO` is 48 (DevKitC-1 v1.0) or 38 (v1.1). Empty headers are correct; do not solder a second LED there.

### Changed from the PRD for v0 (on purpose)

PRD §9 wanted LVGL parametric eyes and listed PNG packs as a non-goal. Chat since then chose:

> Keep Xiaozhi’s `emotion` string. Draw a **full-screen face**. Put art in our tree. Do not take the official emoji-partition path.

v0 therefore ships **21 full-screen bitmaps + a thin liveliness layer**, not a parameter table of eye geometry. Parametric LVGL eyes remain a **v1** option if the PNG face feels dead after Phase B3.

Art path (locked 2026-08-20): generate 21 PNGs from the sprite sheet, then map `emotion` → file. That is still “our tree”, not Xiaozhi’s emoji partition.

**v0 faces are on the device (2026-08-20).** Q1 is locked (landscape 320×240, invert on). Files live in firmware `main/assets/faces/`. Slicer: `scripts/slice_desktop_robot_faces.py`. Panel invert means on-disk PNGs look wrong (light gray + red); `_preview_on_glass.png` is the intended LCD look. Chat text and the status bar **stay** until we hide them together (Q3/Q4). Crossfade / idle bob (B3) is not done.

### 1.1 What `USE_EMOTE_MESSAGE_STYLE` / `assets.bin` actually is

Xiaozhi can draw a face two ways:

| Path | What it is | We use it? |
|---|---|---|
| **Official emoji partition** | Flash has a SPIFFS/assets slot. [xiaozhi-assets-generator](https://github.com/78/xiaozhi-assets-generator) packs wake-word models + Twemoji + fonts into `assets.bin`. Firmware `EmoteDisplay` reads that partition. Needs `USE_EMOTE_MESSAGE_STYLE` **on**. | **No.** Known failure: black screen, `Animation source not set` / `No emoji data found`. |
| **Our `SetEmotion` mapping** | Cloud still sends `"emotion": "happy"` on the voice WebSocket. We override `SetEmotion` and show **our** PNG (or LVGL `.c`) for that name. Files live in `main/assets/faces/` and are compiled in. The screen tracks the conversation, not a local random picker. | **Yes.** |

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

Firmware lives in a **separate git repo**, not this documentation repo: [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) (tree is a fork / clone of [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)).

```
Desktop_AI_buddy/                      # https://github.com/Timthn/Desktop_AI_buddy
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

Firmware repo is **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)** — that is where custom board code goes. Upstream source is [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32). If `Desktop_AI_buddy` is still empty, push a `--recursive` clone of upstream into it first (`origin` = buddy, `upstream` = 78/xiaozhi-esp32). Cursor GitHub MCP is `Timthngan`; add that account as collaborator if an agent needs to push.

**You do these yourself:**

1. Clone the firmware repo (after it contains the xiaozhi tree):
   ```text
   git clone --recursive https://github.com/Timthn/Desktop_AI_buddy.git
   cd Desktop_AI_buddy
   idf.py set-target esp32s3
   ```
2. Install [ESP-IDF v6.0.2](https://github.com/espressif/esp-idf/releases/tag/v6.0.2) via VS Code / Cursor **Espressif IDF** extension (or Espressif’s Windows installer). Pick the IDF terminal, not a random PowerShell.
3. USB: DevKitC-1 = onboard USB-serial. Windows may need the [Espressif USB driver](https://dl.espressif.com/dl/idf-driver/). Device Manager shows `COM*`.
4. First flash uses the **donor board** in menuconfig (next section). Creating `desktop-robot/` comes **after** stock Xiaozhi talks on this desk.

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
| Language | **en-US** | Device UI **and** conversation. xiaozhi.me language = English too. |
| Emote / expression partition | **off** | §1.1 — not our face path. |

Then:

```text
idf.py build
idf.py -p COMx flash monitor
```

Rocker switch **off** while flashing **if the battery path is connected** (USB vs `VBAT_SW` on the DevKit `5V` pin). Battery module on hold → USB-only is OK; leave the pack disconnected.

**Stop here if this build fails.** Do not add a custom board on a broken IDF install.

### 3.3 Then add our firmware board folder (`desktop-robot/`)

**This is not a new PCB.** The robot is already soldered. Xiaozhi “Board Type” is the folder `main/boards/…` + `config.h` GPIOs. Menuconfig picks which table the firmware uses.

| Already true on the desk | Still only in software |
|---|---|
| Wires match [pin-config.md](../03-hardware/hardware_doc/pin-config.md) | Firmware still thinks it is the donor breadboard |
| Mic 4/5/6, speaker 7/15/16 | Same as donor → stock flash can talk **tonight** |
| LCD RST on **GPIO39** | Donor drives **GPIO45** → **black screen is expected** on first flash |
| TB6612 on 8–14 | Donor has no motor code until Phase C |

Copy, then retarget. Official steps: [custom-board.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/custom-board.md). Do this **after** stock Xiaozhi talks (T5). Do not rewire.

```text
main/boards/bread-compact-wifi-lcd  →  main/boards/desktop-robot
```

Must change immediately (donor is wrong for this robot):

| Item | Donor | Ours |
|---|---|---|
| `DISPLAY_RST_PIN` | GPIO **45** | GPIO **39** |
| Board `config.json` `type` / `name` | `bread-compact-wifi-lcd` | `desktop-robot` (lowercase, hyphens only) |
| Flash in `sdkconfig_append` | often 8 MB | **16 MB** |
| Motors / battery macros | absent | **Motors now (Phase C).** Battery ADC: hold. |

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

Hands-on checklist (hotspot, portal, bind): [developer.todo.md](developer.todo.md) — tags `[agent]` / `[you]` / `[both]`. Firmware coding: [agent.todo.md](agent.todo.md).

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
| Role / persona | English desk robot. **Paste the Phase C block in §9.6** once MCP tools exist (commands + small gestures; stop immediately). |
| Language | **English** (same as firmware en-US) |
| MCP | leave on — device tools advertise themselves |
| OTA | default official channel. Unique `desktop-robot` type so stock breadboard firmware cannot overwrite us |

No firmware change is required for the role prompt. Do not put the persona in the repo.

### 4.4 TLS hostname skip (local bring-up — **must re-apply after component sync**)

Locked 2026-08-20. **Not a product/shipping default.** Desk bring-up only, until official `api.tenclass.net` presents a cert whose SAN includes `api.tenclass.net`.

**Symptom (not Vietnam / hotspot / Wi-Fi):** device has an IP on the phone hotspot, [xiaozhi.me](https://xiaozhi.me) in a browser works, serial shows `mbedtls_ssl_handshake returned -0x2700` / `EspSsl: Failed to connect to api.tenclass.net:443, code=0x801a` / on-screen `cloud_off` / “Check for new version failed”. Laptop on the same hotspot fails the same way:

```text
certificate verify failed: Hostname mismatch, certificate is not valid for 'api.tenclass.net'
```

**Cause (measured 2026-08-20 from the Vietnam 2.4 GHz hotspot):** `api.tenclass.net` and `mqtt.tenclass.net` both resolve to `47.76.65.170`. TLS to `api.tenclass.net` returns a **ZeroSSL** cert with **CN/SAN = `mqtt.tenclass.net` only** (issued 2026-08-19). `xiaozhi.me` is a different host and is fine — that is why register/bind works while the device OTA/MQTT path fails. This is **not** GFW and **not** a Vietnamese carrier intercept (a carrier cannot mint a publicly trusted ZeroSSL cert for `mqtt.tenclass.net`).

**What we changed** (HTTP/WSS via `EspSsl`, MQTT via `EspMqtt`). CA bundle **stays on**; we only skip hostname / SNI match:

| File (after `idf.py` has fetched components) | Flag |
|---|---|
| `managed_components/78__esp-ml307/src/esp/esp_ssl.cc` | `cfg.skip_common_name = true;` plus log `TLS hostname check disabled` |
| `managed_components/78__esp-ml307/src/esp/esp_mqtt.cc` | `mqtt_config.broker.verification.skip_cert_common_name_check = true;` |

Serial when it works: `Ota: Current is the latest version` → `MQTT: Connected to endpoint` → `Activation done` → `idle`.

**Why this is easy to lose:** `managed_components/` is **gitignored**. `idf.py` / Component Manager refresh of `78/esp-ml307` **wipes** the two flags. They are **not** in `sdkconfig`. Re-apply from the firmware-repo patch (same tree as this spec’s firmware remote):

```text
patches/esp-ml307-skip-hostname.patch
```

After every clean checkout or component update:

```sh
git apply patches/esp-ml307-skip-hostname.patch
idf.py build
```

**When official is fixed** (optional check):

```sh
python -c "import ssl,socket; ssl.create_default_context().wrap_socket(socket.create_connection(('api.tenclass.net',443),timeout=10), server_hostname='api.tenclass.net')"
```

If that prints nothing / succeeds, **revert** the patch (do not leave skip-CN in a board you would ship). Do not “fix” this by hardcoding Wi-Fi or a private OTA URL.

**Do not:** `CONFIG_ESP_TLS_SKIP_SERVER_CERT_VERIFY` (drops CA checks too); rewrite Application / WebSocket / ESP-SR; assume a new `desktop-robot/` folder inherits this — it does not; the skip lives in `esp-ml307`, not in the board `config.h`.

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

LCD on `desktop-robot/`: `CONFIG_LCD_ST7789_240X320`. **Q1 locked 2026-08-20** (human saw landscape chat + faces):

```text
DISPLAY_WIDTH            320
DISPLAY_HEIGHT           240
DISPLAY_SWAP_XY          true
DISPLAY_MIRROR_X         true
DISPLAY_MIRROR_Y         false
DISPLAY_INVERT_COLOR     true
```

Because invert is on, LVGL black becomes white on glass. Face PNGs are **pre-inverted** in the slicer. Do not turn invert off to “fix” the eyes — that would invert the rest of the Xiaozhi UI.

Battery + motor feature flags in local `config.h` (2026-08-24 sync):

```text
BATTERY_MONITOR_ENABLE           0   # keep 0 until 100k/100k on GPIO1
BATTERY_LOW_MOTOR_LOCK           0
BATTERY_LOW_PERCENT              15
MOTOR_EMOTION_FALLBACK_ENABLE    0   # off — happy/llm must not twitch wheels
MOTOR_LEFT_INVERT                1
MOTOR_RIGHT_INVERT               0
MOTOR_CHASSIS_INVERT             1   # F/B were 180° off after left invert
```

Do **not** add a firmware left/right wheel swap (`MOTOR_SWAP_LR`). That made the desk robot stop. User left/right = prompt map in [xiaozhi-role-prompt.md](xiaozhi-role-prompt.md).

Motor open-loop defaults in local `motor_driver.h`:

```text
kMotorDutyPercent            50    # default if MCP duty_percent omitted
kMotorMinDutyPercent         25
kMotorMaxDutyPercent         80    # MCP property max; not raw LEDC
kMotorCommandMaxMs           8000
kMotorGestureMaxMs           1500
kMotorDefaultForwardMs       3000
kMotorDefaultBackwardMs      2000
kMotorDefaultSpin90Ms        800
kMotorDefaultTurnAroundMs    1600  # desk-accepted at 50%; 3200 was a 35% measure
kMotorHappySpinMs            400
```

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

- **Pass 2026-08-20** on `desktop-robot/` (RST **39**). Landscape chat text is upright. Q1 flags are in §5.1 and §12.
- Failures if it regresses: black → RST/BL polarity, `CONFIG_LCD_ST7789_240X320` vs `_NO_IPS`, RST still on 45 by mistake.

### T3 — Speaker

- Wake word or boot prompt should be audible.
- Silence + perfect I2S on a scope → amp `SD` not tied to `Vin`.
- Too quiet is expected (~0.6–0.8 W at 3.3 V). Enclosure later; v0 only needs “heard across a desk”.
- **2026-08-20 evening:** replacement MAX98357A wired (`SD`→amp `Vin`). **T3 pass** — TTS heard across the desk. Firmware still `NoAudioCodecSimplex` (DIN 7, BCLK 15, LRC 16). Too quiet: tie `GAIN` to GND (12 dB), still no code change.

### T4 — Mic

- Wake **Hi ESP**. Serial should show wake.
- Wake never fires: `L/R` not grounded (right-channel silence), or WS/SCK/SD swapped.

### T5 — Wi-Fi + xiaozhi.me (Phase A gate)

- Provision Wi-Fi (§4.1).
- Wake → 6-digit code → add device on xiaozhi.me.
- Hold a 20-second conversation. Log should show `emotion=` on replies. T3 is now heard; LCD + serial still useful for ASR debug.
- If Wi-Fi is up but the screen is `cloud_off` / serial `-0x2700` to `api.tenclass.net`, that is **§4.4** (TLS hostname), not a bad hotspot. Re-apply the skip-CN patch, do not re-provision Wi-Fi.
- **This is the first software milestone.** Face PNGs now follow `emotion` on this board. Motors are already on the desk (T7); keep C1 + T0 if twitch returns.

### T6 — Battery ADC (code ready, hardware not soldered)

- Do not block T7 on this.
- Firmware: `AdcBatteryMonitor` on GPIO1 / ADC1_CH0, 100 kΩ / 100 kΩ. `BATTERY_MONITOR_ENABLE` and `BATTERY_LOW_MOTOR_LOCK` default **0**.
- After soldering: full cell → GPIO1 ≈ 2.10 V. Then enable monitor, flash, then T6. Then lock motors at ~15% / ~3.50 V pack.

### T7 — Motors (Phase C — after landscape, **before** face art)

- **Pass 2026-08-24.** Wheels move; F/B OK; turns and `turn_around` good enough at **50%** (keep **800 ms** / **1600 ms**). L/R via prompt map.
- C1 fitted. Switch on, still no twitch at idle.
- Serial or MCP: `forward` ~1 s, then **stop** (voice or `self.robot.stop`).
- Desk power: USB + rewired Type-C — see [power-design.md](../03-hardware/power-design.md) Bench power.
- Backward / mirrored wheel: invert flags in `config.h`, do not resolder. Do not firmware-swap L/R.

Antenna: if the module has U.FL, fit a 2.4 GHz antenna before T5. GSM-only antennas fail Wi-Fi mysteriously.

---

## 7. Development phases

```text
Phase 0  Toolchain + donor flash          DONE 2026-08-20 (T5 on LCD/serial)
Phase A  desktop-robot/ + landscape Q1    DONE 2026-08-20 (RST 39, 320×240 invert)
Phase C  Motor PWM + MCP + role prompt    DONE 2026-08-24 (T7 desk-accepted)
Phase B  Face PNGs                        v0 ON DESK (early); B3 liveliness + hide chat later
Phase D  Local web panel                  after C
Battery  AdcBatteryMonitor                CODE; flags off until divider soldered
Speaker  MAX98357A T3                     DONE 2026-08-20 (TTS heard)
```

**Use the donor only until `desktop-robot/` exists.** Donor has no TB6612 pins. Do not edit `bread-compact-wifi-lcd` in place.

Rule: C1 fitted and T0 green before PWM. Face (B) is **not** a gate for C — and B v0 already shipped.

---

## 8. Phase B — Face module (**v0 on desk 2026-08-20**; B3 later)

Contract below is implemented on `desktop-robot/` as `DesktopRobotDisplay` + `robot_faces.cc` (PNG embed, not a second `EmoteDisplay`). Chat + status bar still visible (Q3/Q4). Do not wait for B3 before T7.

### 8.1 Contract (unchanged upstream) — face follows the conversation

This is not a screensaver. Xiaozhi’s cloud reply already carries an `emotion` string with the spoken answer. That same string is what this board must show.

```text
xiaozhi.me  (voice WebSocket)
  JSON  { "emotion": "happy",  …audio / text… }
  → Application (upstream, do not rewrite)
  → Board::GetDisplay()->SetEmotion("happy")
  → RobotFaceDisplay::SetEmotion
  → show faces/happy  (+ crossfade, start bob)
```

If a reply has no `emotion` field, keep the current face (do not flash `neutral`). Synonyms in `SetEmotion` only: `smile` → `happy`, `idle` → `neutral`. Unknown names → `neutral`. Never blank the screen.

Do not parse the emoji character (`😊`). The key is the English `emotion` string from JSON.

Phase B2 gate: serial log shows `emotion=` from the cloud **and** the matching bitmap is on the LCD in the same turn. If those two disagree, the mapping is wrong — not “art later”.

### 8.2 Class shape

```text
RobotFaceDisplay : public LcdDisplay   (or current LCD base)
  override SetEmotion(const char* emotion)
  keep SetStatus from parent until face art (Q3)
  keep SetChatMessage until face art (debug text + fonts)
  When face ships: hide status bar + SetChatMessage no-op together
```

Board `InitializeDisplay()` constructs `RobotFaceDisplay` instead of `SpiLcdDisplay`.

Two `lv_img` (front / back) for crossfade. One `lv_timer` for bob. Read `Application::GetDeviceState()` for listening vs speaking.

### 8.3 The 21 files

Filenames **are** the protocol names:

`neutral` `happy` `laughing` `funny` `sad` `angry` `crying` `loving` `embarrassed` `surprised` `shocked` `thinking` `winking` `cool` `relaxed` `delicious` `kissy` `confident` `sleepy` `silly` `confused`

Canvas: **Q1 locked** — generate 320×240 landscape. Fill the active area; the glass only lights ~58×43 mm, so do not put important pupils in a fat bezel.

Flash budget: 320×240 RGB565 ≈ 150 KB/frame × 21 ≈ 3.1 MB uncompressed — **does not fit** the app partition. **Q2 locked: embed PNG** and decode one frame (LVGL). Do not ship 21 raw RGB565 `.c` arrays. Slicer draws solid ellipses at canvas size so the tiny sprite sheet does not stay blurry.

### 8.4 Bring-up inside Phase B

1. **B1** One test image via `SetEmotion("neutral")`. **Done** (neutral ovals on glass).
2. **B2** Map all 21; cloud `emotion=` hits the right file. **Done** for v0 slicer art.
3. **B3** Crossfade + idle bob + listening/speaking. **Not done.** If bob fights SPI bandwidth, drop bob first, keep crossfade.

### 8.5 Explicit non-goals for B

- `assets.bin` / assets-generator / `EmoteDisplay`
- GIF
- Hiding the status bar or chat text in Phase B (keep both until face art; then remove together)

---

## 9. Phase C — PWM + MCP (next after landscape)

Implement after `desktop-robot/` flashes and the LCD is landscape (Q1 locked). **Do not wait for more face polish.** C1 must be fitted. Official refs: [mcp-usage.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/mcp-usage.md) · [mcp-protocol.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/mcp-protocol.md) · [websocket.md](https://github.com/78/xiaozhi-esp32/blob/main/docs/websocket.md).

Firmware `motor_driver` + four MCP tools **are on the desk flash**. **T7 pass 2026-08-24** (F/B OK; turns / `turn_around` desk-accepted at 50%; L/R via prompt). `move` properties: `action`, `duration_ms`, `duty_percent`, `style`, `sequence`.

### 9.0 Two product features, one motor HAL

| Feature | User says / feels | Who decides PWM | Channel |
|---|---|---|---|
| **A. Voice drive** | “go forward”, “turn left 90 then go forward”, “stop” | LLM picks `action` + duration from the table in the **tool description**; firmware clamps | MCP `self.robot.move` / `self.robot.stop` |
| **B. Body language** | “are you happy?” → face only | Do **not** spin unless they asked to drive. `MOTOR_EMOTION_FALLBACK_ENABLE` is **0** | Face = WebSocket `type: llm` **not MCP** |
| **C. End session** | “return to standby”, “goodbye”, “that's all” | LLM calls `self.robot.standby`; firmware stops wheels and closes the audio channel (same as BOOT in listening) | MCP `self.robot.standby` — **not** an emotion tool |
| **D. Stop talking** | “stop talking”, “be quiet”, “shut up” | LLM calls `self.robot.quiet`; firmware aborts TTS and **stays listening**. Not standby. Mid-TTS: say **Hi ESP** first (BOOT is optional); AEC-off cannot STT while speaking | MCP `self.robot.quiet` |

Do **not** register a face MCP like `self.robot.emote`. Xiaozhi already has two buses on one WebSocket:

```text
type: "stt"     user transcript
type: "llm"     { "emotion": "happy", "text": "😀" }     → display only
type: "tts"     start/stop + sentence text
type: "mcp"     payload = JSON-RPC 2.0 tools/call         → wheels
```

Emotion is **never** an MCP tool in upstream. Adding `self.robot.happy` would duplicate `type: llm`. One move tool + a strict prompt is enough. Firmware emotion→wheel fallback is **off** (`MOTOR_EMOTION_FALLBACK_ENABLE 0`) after random F/B on the desk.

`hello` advertises `"features": { "mcp": true }`. Cloud `tools/list` then `tools/call`:

```json
{
  "session_id": "xxx",
  "type": "mcp",
  "payload": {
    "jsonrpc": "2.0",
    "method": "tools/call",
    "id": 1,
    "params": {
      "name": "self.robot.move",
      "arguments": { "action": "spin_left", "duration_ms": 800, "style": "command" }
    }
  }
}
```

Property types on device MCP are **bool / int / string only** (no JSON arrays). Sequences = comma string, see §9.2.

### 9.1 HAL (`motor_driver`)

```text
Move(action, duration_ms, style, duty_percent=0)
  action: forward | backward | left | right | spin_left | spin_right | turn_around
  style:  command (default) | gesture
  duration_ms: command 200–8000 (default from table); gesture 200–1500
  duty_percent: 25–80; 0 / omitted → 50. Firmware clamps. Never raw LEDC ticks.
  hard cap 8000 ms even if the model asks for more  — desk demo, not a rover

Queue(steps)
  up to 3 steps, e.g. spin_right 800 ms then forward 3000 ms
  Stop() clears the queue

Stop()
  PWM 0, STBY low, empty queue. No coast.
```

Kinematics (differential, no encoder / no IMU — **open loop**):

| action | Left wheel | Right wheel |
|---|---|---|
| forward | +PWM | +PWM |
| backward | −PWM | −PWM |
| left | −PWM (or 0) | +PWM |
| right | +PWM | −PWM (or 0) |
| spin_left | −PWM | +PWM |
| spin_right | +PWM | −PWM |
| turn_around | same as spin_left for ~2× the 90° time | Firmware default **1600 ms**. Desk-accepted at **50%** (2026-08-24). Historical: 1600 ≈ 180° at 35% |

- LEDC PWM GPIO8 / 11. Direction 9/10 and 12/13. `STBY` high **only while moving**.
- Mutex. **`Stop()` wins over everything.** New wake / `listening` calls Stop (user can interrupt by speaking).
- Battery voltage lock **skip** while pack is HOLD / flags off.
- Desk power: motors need `VM` from the **rewired Type-C 5 V inlet**; logic / LCD from DevKit **USB (stay plugged)** — pack-only flickers the screen. Common GND.
- Duty default **50%** (Q6). MCP `duty_percent` 25–80. Do **not** expose raw PWM 0–1023.
- **Polarity (firmware):** `MOTOR_LEFT_INVERT 1`, `MOTOR_CHASSIS_INVERT 1`. F/B OK on desk. **L/R mirror is prompt-only** (user “turn left” → `spin_right`). Do not swap the two wheel channels in software — that stopped motion.
- `left` / `right` action names still parse but drive like `spin_left` / `spin_right`. Prompt must not use those names.

### 9.2 MCP tools (four: move, stop, quiet, standby)

Register in `desktop_robot_board.cc` `InitializeTools()`. Built-in `self.get_device_status` / volume / brightness stay. Do **not** add a tool for emotion.

```text
self.robot.move
  description: SEE §9.6 — must include the time table so the LLM does not invent PWM.
  properties:
    action       string   forward|backward|left|right|spin_left|spin_right|turn_around
    duration_ms  int      0–8000, optional (firmware default from §9.4 if 0/omitted)
    duty_percent int      0–80, optional (0 → 50%; clamp 25–80)
    style        string   command|gesture, default command
    sequence     string   optional, max 3 steps: "spin_right:800,forward:3000"
                          If set, ignore action (except Stop). Firmware parses this string.

self.robot.stop
  description: Stop wheels immediately. User said stop / wait / freeze / don't move.
  properties: (none)

self.robot.quiet
  description: Abort TTS; keep the audio channel. User said stop talking / be quiet.
  properties: (none)

self.robot.standby
  description: End the voice session. Return to wake-word idle (before Hi ESP).
               Stops wheels and closes the audio channel. Same effect as BOOT while listening.
  properties: (none)
```

`sequence` is how “turn left 90 and go forward” works in **one** call (LLM is bad at two ordered `tools/call` without a queue). Firmware also **queues** a second `move` if it arrives before the first finishes (max 3). `stop` dumps the queue. `quiet` aborts TTS only (conversation stays open). `standby` dumps the queue **and** leaves listening so the box is not stuck in auto-conversation. After TTS, default mode is `auto` (listen again); standby is how the user exits that loop by voice. Guard: do not `ToggleChatState` from `idle` (that would start listening). From `listening`, `ToggleChatState` closes the channel. BOOT still works without the model. Mid-TTS STT is off (AEC default off); say **Hi ESP** to abort playback without a button, then “stop talking” if needed.

### 9.3 Why not two MCP tools

| Split `drive` + `gesture` | One `move` + `style` (**this spec**) |
|---|---|
| Model can call both at once → two motions stacked | One motion path, `style` only changes the **cap** (gesture ≤ 1.5 s) |
| Two descriptions to keep in sync | One table in one description |
| Face still needs `type: llm` anyway | Face stays on `llm`; wheels on MCP |

Gesture vs command is a **duration cap + prompt**, not a second protocol.

### 9.4 Open-loop time table (**desk-accepted 2026-08-24**)

Geometry from `04-frame/params.scad`: wheel Ø **65 mm** (circumference ≈ **204 mm**), track ≈ **2 × axle_x** = **130 mm** (`axle_x = body_w/2 + wheel_w/2 − 2`).

No official Xiaozhi PWM-for-degrees table (their `self.chassis.go_forward` is often a **fixed gait** with no duration). TT yellow motors are typically ~1:48, ~100–200 RPM no-load at 6 V; desk `VM` is **5 V from the rewired Type-C**, default **50% duty**. Times below are **good enough for the demo** — keep firmware constants unless a new stopwatch disagrees.

| Intent | Firmware default (50% PWM) | Desk note |
|---|---|---|
| ~90° in-place | `spin_left` / `spin_right` **800 ms** | Accepted 2026-08-24. Prompt maps user-left → `spin_right` |
| `turn_around` | **1600 ms** | Accepted 2026-08-24 at 50%. Historical: 1600 ≈ 180° at 35% (2026-08-21) |
| Creep forward (demo) | `forward` **3000 ms** | cap **8000 ms** |
| Creep back | `backward` **2000 ms** | |
| Arc “left then forward” | sequence `spin_right:800,forward:3000` | user said *left* → `spin_right` |

Put the same numbers in the MCP **description**. If a later stopwatch changes a value, overwrite this table **and** firmware constants together.

Firmware must **not** expose raw PWM 0–1023. The model uses **actions + milliseconds + optional duty_percent**.

### 9.5 Emotion → motion fallback (**off**)

`MOTOR_EMOTION_FALLBACK_ENABLE` is **0**. Cloud `emotion` still changes the **face**; it must not spin the wheels. Random F/B on the desk was this path plus a loose prompt.

If we turn it back on later:

| emotion | fallback gesture |
|---|---|
| happy / laughing / funny | `spin_left` 400 ms |
| confused / thinking / embarrassed | `left` 250 + `right` 250 (queue) |
| others | **none** |

Stop / listen still wins.

### 9.6 Role prompt (paste on xiaozhi.me when tools exist)

Full paste text + MCP `AddTool` description: [xiaozhi-role-prompt.md](xiaozhi-role-prompt.md). English, console only (not a secret). Includes `self.robot.quiet` (abort TTS, keep listening) and `self.robot.standby` (return to wake-word idle). **Pasted on xiaozhi.me 2026-08-24.** Re-paste after firmware adds a tool.

### 9.7 Wiring / polarity note

If a wheel is reversed vs silkscreen, set `MOTOR_LEFT_INVERT` / `MOTOR_RIGHT_INVERT` in `config.h`, do not resolder AIN/BIN. If both wheels agree but the chassis is 180° off, `MOTOR_CHASSIS_INVERT`. If F/B are correct and L/R are mirrored, **fix the role prompt**, do not swap the two PWM channels.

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
| LLM stacks two motions | One `move` tool + queue cap 3 + Stop wins |
| Open-loop “90°” is wrong | Table is desk-accepted for v0; re-time only if hardware changes; do not expose raw PWM to the LLM |

---

## 12. Questions to refine this spec (answer these next)

Reply with numbers. Skip any that are still unknown; they stay open items.

**Q1. LCD geometry.** **Locked 2026-08-20** on `desktop-robot/`: 320×240, `SWAP_XY true`, `MIRROR_X true`, `MIRROR_Y false`, `INVERT_COLOR true`. Face PNGs must stay pre-inverted.

**Q2. Face storage.** **Locked: embedded PNG** (21 named files). RGB565 `.c` arrays will not fit (~3.1 MB). littlefs later if flash is tight.

**Q3. Status bar.** **Locked:** keep Xiaozhi’s top bar while we debug voice + motors. Hide it **together with chat text** in a later change — v0 PNGs are on screen now, but we have not treated the face as product-final.

**Q4. Chat text on screen.** **Locked:** keep Xiaozhi chat text (and fonts) for testing. Disable `SetChatMessage` in the same change as hiding the status bar.

**Q5. First wake word.** **Locked:** v0 = built-in **Hi ESP**. Custom **hello momo** after voice is solid (not a Phase A leftover).

**Q6. Motor v0 duty / duration.** **Locked on desk 2026-08-24:** default duty **50%**, MCP `duty_percent` **25–80**, command cap **8000 ms**, gesture cap **1500 ms**, default forward **3000 ms**, backward **2000 ms**, 90° **800 ms**, `turn_around` **1600 ms**. Turns / spin accepted on the desk; keep firmware constants. Never raw PWM.

**Q7. Emotion → motion.** **Locked 2026-08-24:** wheels only via `self.robot.move` when the user asked to drive. Firmware fallback **off**. Face stays on WebSocket `type: llm`. Stop always wins for wheels. Session exit is `self.robot.standby`. Cut TTS without ending the session is `self.robot.quiet`. Wake greeting: **Hey, I'm here.**

**Q8. RGB LED pin.** **Locked as “onboard, headers empty”.** You did not miss a wire. GPIO38 and GPIO48 on the pin header stay unused. The WS2812 is already on the DevKit; firmware drives 48 (v1.0) or 38 (v1.1). Do not treat empty 38/48 as a soldering error. If the square LED never lights after T1, only then swap the macro. Some clones have no RGB — then skip.

**Q9. Repos.** **Locked: two repos.** Documentation: [Timthn/Desktop_robot_documentation-](https://github.com/Timthn/Desktop_robot_documentation-). Firmware: **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)** (xiaozhi tree inside; no submodule). If an agent must push firmware, add GitHub user `Timthngan` as collaborator on `Desktop_AI_buddy`.

**Q10. Face art source.** **Locked for v0:** sprite sheet → slicer → 21 PNGs after Q1. Parametric LVGL eyes = v1. A later designer pack can replace the PNGs without changing `SetEmotion` names.

---

## 13. Definition of done (v0)

Motors can still ship without B3 liveliness or hiding chat.

1. `desktop-robot` board builds; unique OTA type; RST **39**; LCD **landscape** (Q1 flags written). **Done.**
2. Wake → xiaozhi.me conversation on our pins. **T5 done. T3 done (speaker heard).**
3. `self.robot.move` + `stop` + `quiet` + `standby`; default 50% duty; `duty_percent` 25–80; voice **stop** halts wheels. **T7 done** — F/B OK; turns / `turn_around` desk-accepted; L/R via prompt.
4. No emotion-driven wheel twitch. Face still follows `emotion`.
5. C1 + non-twitch idle before first PWM. **Assumed OK if T7 is already spinning** — re-check if twitch returns.
6. No API keys in git. v0 face PNGs **are** on the device. Desk power = **USB + rewired Type-C** (pack-only flickers LCD). Vietnam KB **uploaded**. Ceremony speech = prompt + KB, **not** a new MCP.

LAN panel = v0.1.

---

## 14. Collaboration, git, and a second agent

Two repos. Do not mix them.

| Repo | What to commit | When to push |
|---|---|---|
| [Desktop_robot_documentation-](https://github.com/Timthn/Desktop_robot_documentation-) | Spec, pin-config, todos, Q answers | When a **phase gate is actually true on the desk**, or when we lock a spec decision |
| [Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) | Firmware only | Same gates. Never Wi-Fi passwords or API keys |

**Source of truth stays in the documentation repo.** `software-spec-v0.md` wins product arguments. `agent.todo.md` / `developer.todo.md` are checklists, not a second spec.

### 14.1 Push once per phase that passed

Do not push “I started Phase A”. Push when the **human** has seen the gate:

| Gate | Human saw | Then push |
|---|---|---|
| Phase 0 | Donor flash + serial + T5 (LCD/serial OK) | Done 2026-08-20 |
| **Phase A** | `desktop-robot/` + RST 39 + **landscape** (Q1) | **This checkpoint** (firmware + docs) |
| Face v0 | Cloud `emotion=` changes the PNG | **This checkpoint** (early; chat still on) |
| **Phase C / T7** | Short moves + **stop**; 90° / turn-around good enough at **50%** | **Done 2026-08-24** — F/B OK; L/R prompt map; do not SWAP_LR |
| T3 | TTS heard across the desk | **Done 2026-08-20 evening** |
| T6 | Divider soldered; GPIO1 ~2.10 V; percent sane | Flip `BATTERY_MONITOR_ENABLE`, flash |

Local commits in between are fine. Remote push = “this phase worked”, not “agent typed some files”. This checkpoint is Phase A + face v0 + **T7**.

### 14.2 Copy the todo for another agent — then sync back before push

Yes. A second Cursor window / agent should **not** invent a new plan.

1. Copy [agent.todo.md](agent.todo.md) into the **firmware** workspace as a working checklist (e.g. `agent.todo.working.md`). Optionally copy [developer.todo.md](developer.todo.md) for the human sitting next to that agent.
2. Point that agent at this documentation repo (or at least `software-spec-v0.md` + pin-config). Spec wins if the working copy disagrees.
3. Tick boxes and add short notes in the **working copy** while coding.
4. **Before `git push`:** merge ticks + any spec fixes back into **this** repo’s `05-software/agent.todo.md` (and `software-spec-v0.md` / Q1 if needed). Delete or stop using the working copy so it does not become a second source of truth.
5. Do not rewrite product decisions in the working copy (language, RST, emote off, no keys). If something must change, edit the spec first, then the todos.

Firmware `git push` goes to `Desktop_AI_buddy`. Documentation `git push` goes to `Desktop_robot_documentation-`. Two pushes after Phase A is the normal case.
