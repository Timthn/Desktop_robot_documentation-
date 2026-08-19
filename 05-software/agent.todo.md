# Agent todo — firmware only

Source of truth: [software-spec-v0.md](software-spec-v0.md). Bring-up: [developer.todo.md](developer.todo.md) (`[agent]` / `[you]` / `[both]`). Do not duplicate product debate. Work in **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)**, not this documentation repo.

**T5 passed 2026-08-20** (hotspot + xiaozhi.me + English chat on LCD/serial; speaker T3 HOLD). Phase A is unblocked: copy donor → `desktop-robot/`. That folder is a **firmware GPIO table**, not a new PCB. Stop at each later gate until the matching T-test is green.

Working copy: you may duplicate this file into the firmware repo while another agent codes. **Sync ticks back here before push.** Git rules: spec §14.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi / API keys; rewrite Application / voice WebSocket / ESP-SR
- Generate final 21 face PNGs (blocked on spec **Q1**)
- Battery ADC / `AdcBatteryMonitor` (hold)
- Motor PWM before Phase A **and** B2 are green, and before C1 is fitted
- Hide status bar or `SetChatMessage` until face art ships (Q3 / Q4)

## Phase 0 — toolchain + donor flash

Agent may run git clone, `idf.py build/flash/monitor`, and sdkconfig (see developer.todo `[agent]` / `[both]` rows). Phase 0 donor flash is done. **T5 passed 2026-08-20.**

After `idf.py` fetches `78/esp-ml307`, re-apply spec **§4.4** (`git apply patches/esp-ml307-skip-hostname.patch`) or OTA/MQTT to `api.tenclass.net` will fail hostname check (`-0x2700`) even with a working hotspot.

## Phase A — our board (gate = T5)

- [ ] Copy `main/boards/bread-compact-wifi-lcd` → `desktop-robot/`
- [ ] `DISPLAY_RST_PIN` **39** (not 45). Pins as spec §5.1. `config.json` type `desktop-robot`, flash **16 MB**
- [ ] Kconfig + CMake `BOARD_TYPE_DESKTOP_ROBOT`. Language en-US, wake hiesp, WebSocket, emote off
- [ ] No motor driver yet. No battery monitor. Keep stock display + chat text + status bar

## Phase B — face (after T5; placeholders only until Q1)

- [ ] `RobotFaceDisplay`: `SetEmotion` from cloud JSON `emotion` → named image. Unknown → `neutral`. Missing field → keep current face
- [ ] B1 one solid/placeholder frame. B2 map 21 names (placeholders OK). B3 crossfade + bob
- [ ] Keep `SetStatus` / `SetChatMessage` (Q3/Q4)

## Phase C — motors (after B2 + C1)

- [ ] `Move(direction, duration_ms)` cap 100–3000 ms. Conservative duty (Q6 still open — start low, e.g. ~30%)
- [ ] `Stop()` immediate PWM 0 + STBY low. Listening / new wake calls Stop
- [ ] MCP `self.robot.move` + `self.robot.stop`
- [ ] Emotion fallback on (happy→short spin, confused→left-right; sad/sleepy/angry→none). Flag to disable. Stop beats fallback

## Phase D — later

LAN panel. Not v0.
