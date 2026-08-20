# Developer todo — human-in-the-loop

Bring-up checklist. Firmware: [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy). Spec: [software-spec-v0.md](software-spec-v0.md). Coding order: [agent.todo.md](agent.todo.md). Do not put Wi-Fi or API keys in git.

**Roles:** agent runs commands and reads serial; **you** operate phone/USB/browser and confirm with eyes/ears. Many rows are **[both]**.

| Tag | Who |
|---|---|
| **[agent]** | Can run in terminal / git (needs repo access + IDF env) |
| **[you]** | Phone, account, physical bench, pass/fail judgment |
| **[both]** | Agent runs; you must be present to verify or click |

**Phase 0 / T5 (2026-08-20):** donor flashed, hotspot `TimTHN`, xiaozhi.me bound, English chat on LCD + serial. Speaker **T3 HOLD**. **Next:** Phase A `desktop-robot/` + **landscape**, then **motors** (not faces).

After **T5** is true: push both repos (spec §14).

---

## 0. Toolchain

- [x] **[agent]** Seed [Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) from [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) if empty (`git clone --recursive`, `origin` = buddy)
- [x] **[both]** Install **ESP-IDF v6.0.2** (Espressif extension). Agent gives steps; you approve installs / reboot if needed. Not PlatformIO → spec §3.1
- [ ] **[agent]** Clone: `git clone --recursive https://github.com/Timthn/Desktop_AI_buddy.git` — after this T5 push, origin is no longer empty
- [x] **[both]** USB: DevKit on `COM*` ([driver](https://dl.espressif.com/dl/idf-driver/) if missing). You plug cable; agent uses the port in flash commands
- [x] **[both]** `idf.py set-target esp32s3` + menuconfig / sdkconfig: **Bread Compact WiFi + LCD**, **ST7789 240×320**, **WebSocket**, **en-US**, **Hi ESP**, emote **off** → spec §3.2
- [x] **[both]** `idf.py build` + `idf.py -p COMx flash monitor`. Agent runs; you watch board. Donor LCD worked on RST 45 this unit.

## 1. Wi-Fi = phone hotspot (not school net)

Two radios: phone = hotspot, laptop configures the board.

- [x] **[you]** Phone hotspot **2.4 GHz** (iPhone: Maximize Compatibility). ASCII SSID `TimTHN` → spec §4.1
- [x] **[you]** Skip campus / eduroam (enterprise, captive portal, often 5 GHz only)
- [x] **[both]** Board AP `Xiaozhi-F1F5` on first boot. Agent reads serial; you see the SSID on the phone/laptop Wi-Fi list
- [x] **[you]** Laptop joins `Xiaozhi-XXXX` → **http://192.168.4.1** → select hotspot → password → save. OTA = official. (Agent browser automation is unreliable while Wi-Fi is switched — you do this.)
- [ ] — Wi-Fi not in `config.h`. Password in device NVS only

Re-enter AP: BOOT on boot, fill form again.

## 2. xiaozhi.me (no firmware API key)

→ [xiaozhi.me](https://xiaozhi.me) · spec §4.2

- [x] **[you]** Register. Console language **English**
- [x] **[both]** Wake **Hi ESP** → 6-digit code `524026` in serial (speaker T3 HOLD)
- [x] **[you]** Console → add device → paste code
- [x] **[agent]** TLS hostname skip for official `api.tenclass.net` (ZeroSSL cert is `mqtt.tenclass.net` only, 2026-08-20). Spec **§4.4**. Patch: firmware `patches/esp-ml307-skip-hostname.patch`. Re-apply after Component Manager refresh — `managed_components/` is gitignored
- [x] **[both]** ~20 s English chat (Hanoi weather). LCD + serial `>>` / `<<`. Speaker T3 HOLD. **T5 gate 2026-08-20**

## 3. Bench tests

Meter checks before first power: [pin-config.md](../03-hardware/hardware_doc/pin-config.md). Rocker **off** if battery wired. C1 before motors → spec §6

| Test | Tag | Pass = |
|---|---|---|
| **T0** Wheels dead at idle | **[you]** | No twitch (R3 missing if twitch) |
| **T1** Serial + BOOT | **[both]** | Agent: monitor; you: press BOOT, see RGB square on PCB (not header 38/48) |
| **T2** LCD | **[both]** | You: image upright; agent: note config. After our board RST **39**. Lock Q1 |
| **T3** Speaker | **[you]** | **HOLD** — first MAX98357A had no IC. Until a real MAX98357A/B: LCD subtitles + serial. Then: heard across desk; silent = amp `SD` → `Vin` |
| **T4** Mic / wake | **[both]** | You say Hi ESP; agent sees wake in log |
| **T5** Cloud | **[both]** | §1 + §2 done — **Phase 0/1 voice gate** |
| **T6** Battery ADC | — | **Skip** (hold) |
| **T7** Motors | **[both]** | After **landscape** + C1 (not after face). Agent: Move; you: motion + **stop**. Time a 90° spin → spec §9.4 |

## 4. After agent adds `desktop-robot/`

- [ ] **[both]** Flash `desktop-robot`; LCD **landscape**; RST 39; write **Q1**
- [ ] **[both]** Motors T7 (C1 first). Paste spec §9.6 on xiaozhi.me
- [ ] **[agent]** No face PNGs until after motor demo + Q1
- [ ] **[agent]** Keep status bar + chat (Q3/Q4)
