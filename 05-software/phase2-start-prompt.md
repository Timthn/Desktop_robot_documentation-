# Phase 2 start prompt (firmware agent — read GitHub)

Paste into a **new chat** in the `Desktop_AI_buddy` firmware folder after docs are pushed.

---

You are starting a new session. Read GitHub. Do not use memory from other chats. Do not invent product decisions.

## Repos (read these first)

1. Documentation (source of truth): `https://github.com/Timthn/Desktop_robot_documentation-`
   - `05-software/software-spec-v0.md` — **wins** (phases §7, motors/MCP §9, collaboration §14)
   - `05-software/agent.todo.md` — your coding order
   - `05-software/developer.todo.md` — human-in-the-loop (`[agent]` / `[you]` / `[both]`)
   - `05-software/xiaozhi-role-prompt.md` — MCP `AddTool` text + xiaozhi.me persona (human pastes persona later)
   - `03-hardware/hardware_doc/pin-config.md` + `03-hardware/wiring.svg` (SVG wins if they disagree)
2. This firmware repo: `https://github.com/Timthn/Desktop_AI_buddy`

If docs and this chat disagree, **docs win**. Pull/clone docs if they are not in the workspace.

## What “now” means (after the 2026-08-24 evening checkpoint)

Phase 0 / T5 voice is **done**. **T3 speaker pass.** Phase A (`desktop-robot/`, RST 39, Q1 landscape) is **on the desk**. Face v0 PNGs follow cloud `emotion`. **T7 motors done:** F/B OK; turns / `turn_around` desk-accepted at 50% (800 / 1600 ms). Local firmware: duty **50%**, `duty_percent` 25–80, cap **8000 ms**, `quiet`/`standby` present, emotion fallback **off**. User “turn left” → `spin_right` (prompt only — do not SWAP_LR). Role prompt **pasted**. Vietnam KB **uploaded**. Desk power = **USB (logic/LCD, stay plugged)** + **Type-C re-soldered as 5 V motor inlet** — pack-only **flickers the LCD**.

Do this order:

1. **T6:** after the battery divider is soldered, `BATTERY_MONITOR_ENABLE 1`. Do not enable on floating GPIO1. Pack-only still flickers LCD — T6 is ADC, not “run from the 18650”.
2. **Do not** hide chat/status (Q3/Q4), add a ceremony MCP, series 18650s, firmware-swap L/R, or start Phase D.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face
- Face MCP / ceremony MCP — face uses WebSocket `type: llm`; wheels use `move`; ceremony speech = KB + prompt
- Hardcode Wi-Fi / API keys
- Rewrite Application / voice WebSocket / ESP-SR
- Forget spec **§4.4**: re-apply `patches/esp-ml307-skip-hostname.patch` after `78/esp-ml307` fetch (`managed_components/` is gitignored)

## Git

Work in `Desktop_AI_buddy`. Push firmware when a phase gate is true on the desk — not after the first compile. Sync todo ticks back to the documentation repo before doc push (spec §14).

Do **not** recreate `desktop-robot/` or edit the donor folder. Ask the human before spinning wheels.
