# Developer todo — agent cannot do these

Hands-on only. Firmware: [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy). Spec: [software-spec-v0.md](software-spec-v0.md). Pins: [pin-config.md](../03-hardware/hardware_doc/pin-config.md). Do not put Wi-Fi or API keys in git.

**Tonight:** get **stock Xiaozhi** talking (toolchain → hotspot → xiaozhi.me bind → 20 s chat). LCD may be black (donor RST=45, your wire is 39) — that is expected; do not resolder. Firmware folder `desktop-robot/` / face / motors = tomorrow (software pin table only; hardware is already done).

After T5 is true on the desk: push **both** repos (spec §14). Copying this file for another agent is OK; sync ticks back here before that push.

## 0. Toolchain

- [ ] Seed [Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) with [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) if the repo is empty (`git clone --recursive` upstream, `origin` = buddy)
- [ ] Install **ESP-IDF v6.0.2** (VS Code / Cursor Espressif extension). Not PlatformIO. → spec §3.1
- [ ] Clone: `git clone --recursive https://github.com/Timthn/Desktop_AI_buddy.git`
- [ ] USB: DevKit shows `COM*` ([driver](https://dl.espressif.com/dl/idf-driver/) if needed)
- [ ] `idf.py set-target esp32s3` → menuconfig: board **Bread Compact WiFi + LCD**, LCD **ST7789 240×320**, Connection **WebSocket**, language **en-US**, wake **Hi ESP**, emote partition **off** → spec §3.2
- [ ] `idf.py build` then `idf.py -p COMx flash monitor` — donor RST=45 may black-screen the panel; that only proves the toolchain

## 1. Wi-Fi = phone hotspot (not school net)

Need **two radios**: phone = hotspot, laptop = configure the board. One phone cannot be hotspot and join `Xiaozhi-XXXX` at the same time.

- [ ] Phone hotspot **2.4 GHz** (iPhone: Maximize Compatibility). SSID ASCII only, e.g. `TimHotspot`. → spec §4.1
- [ ] Do **not** use campus / eduroam (enterprise + captive portal + often 5 GHz). ESP32 is 2.4 GHz only
- [ ] Board AP: first boot (or BOOT during start) → Wi-Fi name like `Xiaozhi-XXXX`
- [ ] Laptop joins `Xiaozhi-XXXX` → browser **http://192.168.4.1** → pick `TimHotspot` → password → save. OTA leave official
- [ ] Not in `config.h` / menuconfig. Password stays in device NVS

Re-enter AP: BOOT on boot, fill the form again.

## 2. xiaozhi.me (no firmware API key)

Official cloud; personal accounts currently get free Qwen realtime — not guaranteed forever. → [xiaozhi.me](https://xiaozhi.me) · spec §4.2

- [ ] Register. Console language **English**
- [ ] Wake **Hi ESP** → device speaks a **6-digit code**
- [ ] Console → add device → paste code
- [ ] 20 s English chat. Serial should log `emotion=` → **T5 / Phase A gate**

No OpenAI key in the repo. Keys live on the cloud account.

## 3. Bench tests (eyes / ears / meter)

Before power: [pin-config.md](../03-hardware/hardware_doc/pin-config.md) meter list. Flash with rocker **off** if battery is wired. C1 before any motor. → spec §6 · [power-design.md](../03-hardware/power-design.md)

- [ ] **T0** Wheels dead at idle (twitch = missing R3)
- [ ] **T1** Serial + BOOT click. RGB = tiny square on PCB, not header 38/48
- [ ] **T2** LCD image. If black after our board: RST must be **GPIO39**. Lock invert / SWAP_XY → spec **Q1**
- [ ] **T3** Speaker audible. Silence = amp `SD` not tied to `Vin`
- [ ] **T4** Hi ESP wakes (mic `L/R` to GND)
- [ ] **T5** Hotspot + bind + 20 s talk (above)
- [ ] **T6** Battery ADC — **skip** (hold)
- [ ] **T7** Motors only after Phase B2 + C1. `Move` short; say **stop** must stop

## 4. After agent has a board folder (still human)

- [ ] Confirm `desktop-robot` flashes; LCD RST is 39; write T2 geometry into spec **Q1**
- [ ] Keep status bar + chat text until you actually ship face art → Q3 / Q4
- [ ] Do not gen 21 face PNGs until Q1 is locked
