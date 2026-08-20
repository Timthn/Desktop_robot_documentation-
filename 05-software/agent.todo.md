# Agent todo — firmware only

Source of truth: [software-spec-v0.md](software-spec-v0.md). Bring-up: [developer.todo.md](developer.todo.md). Work in **[Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy)**.

**T5 passed 2026-08-20.** Next order: **`desktop-robot/` → landscape LCD → motors.** Face PNGs wait. `desktop-robot/` is a GPIO table, not a new PCB.

Working copy OK; **sync ticks back here before push.** Git: spec §14.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi / API keys; rewrite Application / voice WebSocket / ESP-SR
- Generate 21 face PNGs (Q1 + Phase B later)
- Battery ADC (hold)
- PWM before C1 and non-twitch idle (T0)
- Second MCP for “emotion drive” — one `self.robot.move` + `self.robot.stop` only (spec §9.0)
- Hide status bar / chat text until face art (Q3/Q4)
- Expose raw PWM 0–255 to the LLM

## Phase 0 — done

Donor flash + T5 (LCD/serial). T3 speaker HOLD. Re-apply spec **§4.4** TLS patch after `esp-ml307` refresh.

## Phase A — board folder + landscape (**now**)

- [ ] Copy `bread-compact-wifi-lcd` → `desktop-robot/`
- [ ] RST **39**, type `desktop-robot`, flash **16 MB**, motor pins §5.1
- [ ] Kconfig + CMake `BOARD_TYPE_DESKTOP_ROBOT`
- [ ] Landscape: `DISPLAY_SWAP_XY true` (then invert/mirror). Human confirms text upright → write **Q1** into spec
- [ ] Keep stock display + chat + status bar (no RobotFaceDisplay yet)

## Phase C — motors (**after landscape**, before face)

- [ ] `motor_driver`: Move/Queue/Stop; duty **35%**; command cap **4000 ms**; gesture cap **1500 ms**; STBY only while moving
- [ ] Queue max 3 steps; `sequence` string `spin_left:800,forward:1500`
- [ ] MCP `self.robot.move` + `self.robot.stop` (descriptions include §9.4 times)
- [ ] Emotion fallback table §9.5; flag to disable; Stop / listen wins
- [ ] Human pastes §9.6 prompt on xiaozhi.me
- [ ] T7: measure real 90° ms → update spec §9.4 + firmware constants

## Phase B — face (**later**)

- [ ] `RobotFaceDisplay` after wheels demo. Placeholders until Q1 locked.

## Phase D — later

LAN panel. Not v0.
