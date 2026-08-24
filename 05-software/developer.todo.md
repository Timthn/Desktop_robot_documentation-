# Developer todo — human-in-the-loop

Bring-up checklist. Firmware: [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy). Spec: [software-spec-v0.md](software-spec-v0.md). Coding order: [agent.todo.md](agent.todo.md). Do not put Wi-Fi or API keys in git.

**Roles:** agent runs commands and reads serial; **you** operate phone/USB/browser and confirm with eyes/ears. Many rows are **[both]**.

| Tag | Who |
|---|---|
| **[agent]** | Can run in terminal / git (needs repo access + IDF env) |
| **[you]** | Phone, account, physical bench, pass/fail judgment |
| **[both]** | Agent runs; you must be present to verify or click |

**Checkpoint 2026-08-24:** Phase 0/T5 + T3 + Phase A + face v0 + **T7** done. Turns / `turn_around` desk-accepted at 50%. Role prompt **pasted**. Vietnam KB **uploaded**. Battery ADC flags still **0**. Desk power = **USB (logic/LCD, stay plugged)** + **Type-C re-soldered as 5 V motor inlet** — pack-only **flickers the LCD**. **Next:** T6 after the battery divider. Do not unplug DevKit USB during the demo.

---

## 0. Toolchain

- [x] **[agent]** Seed [Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) from [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) if empty (`git clone --recursive`, `origin` = buddy)
- [x] **[both]** Install **ESP-IDF v6.0.2** (Espressif extension). Agent gives steps; you approve installs / reboot if needed. Not PlatformIO → spec §3.1
- [x] **[agent]** Firmware remote is [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) (no longer empty)
- [x] **[both]** USB: DevKit on `COM*` ([driver](https://dl.espressif.com/dl/idf-driver/) if missing). You plug cable; agent uses the port in flash commands. This unit: **COM5**, `--before usb-reset`, app-only at `0x20000` after Wi-Fi is in NVS
- [x] **[both]** Target `esp32s3` + **Desktop Robot**, **ST7789 240×320**, **WebSocket**, **en-US**, **Hi ESP**, emote **off** → spec §3.2
- [x] **[both]** `idf.py build` + flash. Donor LCD worked on RST 45; production board uses RST **39**

## 1. Wi-Fi = phone hotspot (not school net)

Two radios: phone = hotspot, laptop configures the board.

- [x] **[you]** Phone hotspot **2.4 GHz** (iPhone: Maximize Compatibility). ASCII SSID `TimTHN` → spec §4.1
- [x] **[you]** Skip campus / eduroam (enterprise, captive portal, often 5 GHz only)
- [x] **[both]** Board AP `Xiaozhi-F1F5` on first boot. Agent reads serial; you see the SSID on the phone/laptop Wi-Fi list
- [x] **[you]** Laptop joins `Xiaozhi-XXXX` → **http://192.168.4.1** → select hotspot → password → save. OTA = official. (Agent browser automation is unreliable while Wi-Fi is switched — you do this.)
- [ ] — Wi-Fi not in `config.h`. Password in device NVS only

Re-enter AP: BOOT on boot, fill form again. Later flashes: **app partition only** so NVS/Wi-Fi stays.

## 2. xiaozhi.me (no firmware API key)

→ [xiaozhi.me](https://xiaozhi.me) · spec §4.2

- [x] **[you]** Register. Console language **English**
- [x] **[both]** Wake **Hi ESP** → 6-digit code `524026` in serial (speaker was T3 HOLD that day)
- [x] **[you]** Console → add device → paste code
- [x] **[agent]** TLS hostname skip for official `api.tenclass.net` (ZeroSSL cert is `mqtt.tenclass.net` only, 2026-08-20). Spec **§4.4**. Patch: firmware `patches/esp-ml307-skip-hostname.patch`. Re-apply after Component Manager refresh — `managed_components/` is gitignored
- [x] **[both]** ~20 s English chat (Hanoi weather). LCD + serial `>>` / `<<`. **T5 gate 2026-08-20**
- [x] **[you]** Role Customize on **phone** (desktop switch can stick). Pasted [xiaozhi-role-prompt.md](xiaozhi-role-prompt.md) — duty **50%**, cap **8000 ms**, L/R mirror map, greeting **Hey, I'm here.**
- [x] **[you]** Uploaded [demo-knowledge-base-vietnam.md](demo-knowledge-base-vietnam.md) to agent Knowledge Base
- [ ] **[you]** Optional: HKUST–VinUni closing-speech paragraph in KB + prompt (no MCP)
- [ ] **[you]** Re-paste role prompt after any **future** motor-time / tool change (model will not pick up doc-only edits)

## 3. Bench tests

Meter checks before first power: [pin-config.md](../03-hardware/hardware_doc/pin-config.md). Rocker **off** if battery wired. C1 before motors → spec §6. **Demo power:** DevKit USB **plugged** + Type-C **rewired 5 V** — see [power-design.md](../03-hardware/power-design.md) Bench power.

| Test | Tag | Pass = |
|---|---|---|
| **T0** Wheels dead at idle | **[you]** | No twitch (R3 missing if twitch). **Required before first PWM** |
| **T1** Serial + BOOT | **[both]** | Agent: monitor; you: press BOOT, see RGB square on PCB (not header 38/48) |
| **T2** LCD | **[both]** | **Pass 2026-08-20.** Landscape 320×240, RST 39. Q1 locked |
| **T3** Speaker | **[you]** | **Pass 2026-08-20 evening.** TTS heard. Pins stay 7/15/16. Too quiet: `GAIN`→GND (12 dB), no firmware change |
| **T4** Mic / wake | **[both]** | You say Hi ESP; agent sees wake in log |
| **T5** Cloud | **[both]** | §1 + §2 done — **Phase 0/1 voice gate** |
| **T6** Battery ADC | **[both]** | Module in hand, **not soldered**. Firmware exists; `BATTERY_MONITOR_ENABLE` / `BATTERY_LOW_MOTOR_LOCK` stay **0** until divider is on GPIO1 and GPIO1 ≈ 2.10 V at a full cell. Pack-only still flickers LCD — do not treat T6 as “run from the 18650” |
| **T7** Motors | **[both]** | **Pass 2026-08-24.** F/B OK. Turns / `turn_around` desk-accepted at 50% (800 / 1600 ms). L/R = prompt map (user left → `spin_right`). Default 50% / 8 s cap |

## 4. After `desktop-robot/` exists

- [x] **[both]** Flash `desktop-robot`; LCD **landscape**; RST 39; **Q1 written**
- [x] **[agent]** v0 face PNGs on the board. Chat + status bar still on (Q3/Q4)
- [x] **[agent]** Keep status bar + chat until a later hide-together change
- [x] **[both]** Motors T7: F/B + turns / `turn_around` on desk; prompt pasted
- [ ] **[both]** After flash: “stop talking” keeps chat; “return to standby” / “goodbye” / BOOT ends session (`quiet`/`standby` are on the current binary)
- [ ] **[you]** Ceremony demo: “closing speech” / “ceremony remarks” → English short remarks from KB (no new MCP)
