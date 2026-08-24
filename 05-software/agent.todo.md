# Agent todo — firmware only

Source of truth: [software-spec-v0.md](software-spec-v0.md). Bring-up: [developer.todo.md](developer.todo.md). Work in **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)**.

**Checkpoint 2026-08-24.** Phase A + face v0 + T3 + **T7** done. Turns / `turn_around` desk-accepted at 50% (keep 800 / 1600 ms). Role prompt **pasted**. Vietnam KB **uploaded**. Battery flags still **0**. Emotion fallback **off**. L/R is **prompt-only** — do not firmware-swap the two wheel channels. Desk power = **USB (logic/LCD, stay plugged)** + **Type-C re-soldered as 5 V motor inlet** (pack-only flickers the LCD). Next: T6 after divider.

Working copy OK; **sync ticks back here before push.** Git: spec §14.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi / API keys; rewrite Application / voice WebSocket / ESP-SR
- Change `desktop-robot` pins to match different hardware (new variant instead)
- Turn off `DISPLAY_INVERT_COLOR` to “fix” face colours (PNGs are pre-inverted for the panel)
- Enable `BATTERY_MONITOR_ENABLE` on a floating GPIO1
- Expose raw PWM 0–1023 to the LLM (`duty_percent` 25–80 only)
- Add a ceremony / speech MCP — closing remarks = prompt + knowledge base only
- Swap MAX98357A for a PAM8403 (would need a different codec)
- Hide status bar / chat text until we drop them together (Q3/Q4)
- Series two 18650s into the TP4056
- Re-enable `MOTOR_SWAP_LR` / swap PWMA↔PWMB in software (desk stopped moving)
- Unplug DevKit USB during the demo (LCD flicker on pack-only)

## Phase 0 — done

Donor flash + T5 (LCD/serial). Re-apply spec **§4.4** TLS patch after `esp-ml307` refresh.

## Phase A — board folder + landscape — **done on desk**

- [x] Copy `bread-compact-wifi-lcd` → `desktop-robot/`
- [x] RST **39**, type `desktop-robot`, flash **16 MB**, motor pins §5.1
- [x] Kconfig + CMake `BOARD_TYPE_DESKTOP_ROBOT`
- [x] Landscape Q1: `SWAP_XY true`, `MIRROR_X true`, `MIRROR_Y false`, `INVERT_COLOR true`, 320×240
- [x] Keep chat + status bar (Q3/Q4)

## Phase C — motors — **T7 done 2026-08-24**

Local firmware (`motor_driver.h` / `config.h`): duty default **50%** (MCP **25–80**); command cap **8000 ms**; gesture **1500 ms**; forward default **3000**; backward **2000**; 90° **800**; `turn_around` **1600**. Invert: `MOTOR_LEFT_INVERT 1`, `MOTOR_CHASSIS_INVERT 1`, `MOTOR_RIGHT_INVERT 0`.

- [x] `motor_driver`: Move/Queue/Stop; STBY only while moving; queue max 3
- [x] MCP `self.robot.move` (`duty_percent` too) + `stop` + `quiet` + `standby` on the desk flash
- [x] `MOTOR_EMOTION_FALLBACK_ENABLE 0` (was 1; caused random motion)
- [x] Desk: wheels move under voice / MCP; F/B match the screen after invert flags
- [x] Desk power: USB + rewired Type-C (not a 2S pack; pack-only flickers LCD)
- [x] Human pasted [xiaozhi-role-prompt.md](xiaozhi-role-prompt.md) (50% / 8 s / L/R map / “Hey, I'm here.”)
- [x] T7: turns and `turn_around` desk-accepted at **50%**; keep firmware 800 / 1600 ms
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

## Demo / ceremony — **KB on cloud**

- [x] Knowledge base draft: [demo-knowledge-base-vietnam.md](demo-knowledge-base-vietnam.md) (Vietnam / Hanoi / VinUni / Vingroup / Vietnamese greetings)
- [x] Human uploaded KB to xiaozhi.me
- [ ] Optional: add short HKUST–VinUni closing speech into KB + role prompt (no MCP)

## Phase D — later

LAN panel. Not v0.
