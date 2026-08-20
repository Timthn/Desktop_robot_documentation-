# Agent todo — firmware only

Source of truth: [software-spec-v0.md](software-spec-v0.md). Bring-up: [developer.todo.md](developer.todo.md). Work in **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)**.

**Checkpoint 2026-08-20 evening.** Phase A is on the desk. T3 speaker **pass**. Face v0 shipped early. Motor/battery **code** is in; PWM and ADC enable wait on hardware. MCP has `move` / `stop` / `quiet` / `standby`. Next is C1 + T0 + paste role prompt + T7 — not a new board folder.

Working copy OK; **sync ticks back here before push.** Git: spec §14.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi / API keys; rewrite Application / voice WebSocket / ESP-SR
- Change `desktop-robot` pins to match different hardware (new variant instead)
- Turn off `DISPLAY_INVERT_COLOR` to “fix” face colours (PNGs are pre-inverted for the panel)
- Enable `BATTERY_MONITOR_ENABLE` on a floating GPIO1
- PWM before C1 and non-twitch idle (T0)
- Face MCP (`self.robot.emote` etc.) — wheels use `self.robot.move` + `stop`; cut TTS is `self.robot.quiet`; session exit is `self.robot.standby` (spec §9.0). Face stays on WebSocket `type: llm`.
- Hide status bar / chat text until we drop them together (Q3/Q4)
- Expose raw PWM 0–255 to the LLM
- Swap MAX98357A for a PAM8403 (would need a different codec)

## Phase 0 — done

Donor flash + T5 (LCD/serial). Re-apply spec **§4.4** TLS patch after `esp-ml307` refresh.

## Phase A — board folder + landscape — **done on desk**

- [x] Copy `bread-compact-wifi-lcd` → `desktop-robot/`
- [x] RST **39**, type `desktop-robot`, flash **16 MB**, motor pins §5.1
- [x] Kconfig + CMake `BOARD_TYPE_DESKTOP_ROBOT`
- [x] Landscape Q1: `SWAP_XY true`, `MIRROR_X true`, `MIRROR_Y false`, `INVERT_COLOR true`, 320×240
- [x] Keep chat + status bar (Q3/Q4)

## Phase C — motors — **code done, T7 not run**

- [x] `motor_driver`: Move/Queue/Stop; duty **35%**; command cap **4000 ms**; gesture cap **1500 ms**; STBY only while moving
- [x] Queue max 3 steps; `sequence` string `spin_left:800,forward:1500`
- [x] MCP `self.robot.move` + `self.robot.stop` (descriptions include §9.4 times)
- [x] MCP `self.robot.standby` — stop wheels, close audio channel, return to wake-word idle
- [x] MCP `self.robot.quiet` — abort TTS, stay listening (not standby)
- [x] Emotion fallback table §9.5; flag to disable; Stop / listen still wins
- [ ] Human pastes updated §9.6 prompt on xiaozhi.me (includes quiet + standby)
- [ ] T7: measure real 90° ms → update spec §9.4 + firmware constants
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

## Phase D — later

LAN panel. Not v0.
