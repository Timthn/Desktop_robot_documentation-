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

## What “now” means (after the 2026-08-20 evening checkpoint)

Phase 0 / T5 voice is **done**. **T3 speaker pass.** Phase A (`desktop-robot/`, RST 39, Q1 landscape) is **on the desk**. Face v0 PNGs follow cloud `emotion`. Motor MCP is **in firmware**. Cut TTS is `self.robot.quiet`. Session exit is `self.robot.standby` (plus BOOT).

Do this order:

1. **Human:** paste updated `xiaozhi-role-prompt.md` on xiaozhi.me (includes quiet + standby). Without a re-paste the model will not call the new tools.
2. **T0 + C1:** wheels dead at idle; 1000 µF on VM. Then T7.
3. **Phase C hardware:** time a 90° spin; write ms into spec §9.4 + firmware constants.
4. **T6:** after the battery divider is soldered, `BATTERY_MONITOR_ENABLE 1`. Do not enable on floating GPIO1.
5. **Do not** hide chat/status (Q3/Q4) or start Phase D.

Need C1 fitted and T0 before first PWM. Human watches the desk.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face
- Face MCP (`self.robot.emote` etc.) — face uses WebSocket `type: llm`; wheels use one `move` + `style=command|gesture`; cut TTS is `quiet`; session exit is `standby`
- Hardcode Wi-Fi / API keys
- Rewrite Application / voice WebSocket / ESP-SR
- Forget spec **§4.4**: re-apply `patches/esp-ml307-skip-hostname.patch` after `78/esp-ml307` fetch (`managed_components/` is gitignored)

## Git

Work in `Desktop_AI_buddy`. Push firmware when landscape works, then when T7 stop/move works on the desk — not after the first compile. Sync todo ticks back to the documentation repo before doc push (spec §14).

Start by confirming the xiaozhi tree, then create `desktop-robot/` if missing, then landscape, then motors. Ask the human before spinning wheels.
