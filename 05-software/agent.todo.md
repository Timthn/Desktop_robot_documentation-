# Agent todo — firmware only

Source of truth: [software-spec-v0.md](software-spec-v0.md). Bring-up: [developer.todo.md](developer.todo.md). Work in **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)**.

**Checkpoint 2026-08-21.** Phase A + face v0 + T3 done. **T7 motors in progress** on the desk. Published `config.h` / `motor_driver.h` synced into the spec. Battery flags still **0**. Next: bump `kMotorDefaultTurnAroundMs` to **3200**, re-paste role prompt, finish stop/measure, then T6.

Working copy OK; **sync ticks back here before push.** Git: spec §14.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi / API keys; rewrite Application / voice WebSocket / ESP-SR
- Change `desktop-robot` pins to match different hardware (new variant instead)
- Turn off `DISPLAY_INVERT_COLOR` to “fix” face colours (PNGs are pre-inverted for the panel)
- Enable `BATTERY_MONITOR_ENABLE` on a floating GPIO1
- Expose raw PWM 0–255 to the LLM
- Add a ceremony / speech MCP — closing remarks = prompt + knowledge base only
- Swap MAX98357A for a PAM8403 (would need a different codec)
- Hide status bar / chat text until we drop them together (Q3/Q4)

## Phase 0 — done

Donor flash + T5 (LCD/serial). Re-apply spec **§4.4** TLS patch after `esp-ml307` refresh.

## Phase A — board folder + landscape — **done on desk**

- [x] Copy `bread-compact-wifi-lcd` → `desktop-robot/`
- [x] RST **39**, type `desktop-robot`, flash **16 MB**, motor pins §5.1
- [x] Kconfig + CMake `BOARD_TYPE_DESKTOP_ROBOT`
- [x] Landscape Q1: `SWAP_XY true`, `MIRROR_X true`, `MIRROR_Y false`, `INVERT_COLOR true`, 320×240
- [x] Keep chat + status bar (Q3/Q4)

## Phase C — motors — **T7 in progress**

Published firmware constants (`motor_driver.h`): duty **35%**; command cap **4000 ms**; gesture **1500 ms**; `turn_around` default **1600** (too short).

- [x] `motor_driver`: Move/Queue/Stop; STBY only while moving; queue max 3
- [x] MCP `self.robot.move` + `self.robot.stop` on published `origin/main`
- [x] Emotion fallback `MOTOR_EMOTION_FALLBACK_ENABLE 1`; Stop / listen still wins
- [x] Desk: wheels move under voice / MCP (T7 started)
- [x] Desk: `turn_around` needs **~2×** → docs use **3200 ms** (or two 1600 ms steps)
- [ ] Firmware: set `kMotorDefaultTurnAroundMs = 3200` and reflash
- [ ] Human re-pastes [xiaozhi-role-prompt.md](xiaozhi-role-prompt.md) (3200 + L/R mirror map)
- [ ] Confirm whether flashed binary also has `self.robot.quiet` / `self.robot.standby` (docs define them; published tree at 8b3c4fd showed move/stop only — push firmware if local is ahead)
- [ ] T7 finish: stopwatch 90°; write ms into spec §9.4 + constants
- [ ] Low-battery `Move()` lock: `BATTERY_LOW_MOTOR_LOCK` after T6

## Phase B — face — **v0 on desk; liveliness later**

- [x] 21 PNGs in `main/assets/faces/`, slicer `scripts/slice_desktop_robot_faces.py`
- [x] `DesktopRobotDisplay::SetEmotion` → `InstallDesktopRobotFaces()`; aliases `smile→happy`, `idle→neutral`
- [x] ST7789 invert: firmware PNGs pre-inverted; `_preview_on_glass.png` is the on-glass look
- [x] Embed PNG (not RGB565 `.c` arrays — ~3.1 MB would blow the app partition)
- [ ] Hide status bar + `SetChatMessage` together (Q3/Q4) when we treat the face as product-final
- [ ] B3 crossfade + idle bob (spec §1 cheap liveliness)

## Battery — **code in, flags off**

- [x] `AdcBatteryMonitor` on ADC1_CH0 / GPIO1, 100 kΩ / 100 kΩ
- [x] `GetBatteryLevel` + `MotorDriver::SetMotionAllowed` + sleepy on falling edge (behind `BATTERY_LOW_MOTOR_LOCK`)
- [ ] Human solders divider; measure GPIO1 ≈ 2.10 V at 4.2 V pack
- [ ] `BATTERY_MONITOR_ENABLE 1` then flash
- [ ] T6 then `BATTERY_LOW_MOTOR_LOCK 1`

## Speaker T3 — **done 2026-08-20 evening**

TTS heard. Pins stay `NoAudioCodecSimplex` 7/15/16. Too quiet: tie amp `GAIN` to GND (12 dB), still no codec change.

## Demo / ceremony — **docs ready**

- [x] Knowledge base draft: [demo-knowledge-base-vietnam.md](demo-knowledge-base-vietnam.md) (Vietnam / Hanoi / VinUni / Vingroup / Vietnamese greetings)
- [ ] Human uploads KB to xiaozhi.me
- [ ] Optional: add short HKUST–VinUni closing speech into KB + role prompt (no MCP)

## Phase D — later

LAN panel. Not v0.
