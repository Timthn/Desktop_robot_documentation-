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

## What “Phase 2” means here

Phase 0 / T5 voice is **done** (English chat on LCD/serial; speaker T3 HOLD — MAX98357A empty IC).

Do this order:

1. **Phase A:** copy `main/boards/bread-compact-wifi-lcd` → `desktop-robot/` (firmware GPIO table, **not a new PCB**; hardware already wired). RST **GPIO39**, type `desktop-robot`, 16 MB flash, motor pins from pin-config. Do **not** edit the donor folder.
2. **Landscape LCD:** `DISPLAY_SWAP_XY true`, then invert/mirror until text is upright. Human confirms → write Q1 into the spec.
3. **Phase C motors:** `motor_driver` + MCP `self.robot.move` and `self.robot.stop` only. Spec §9. Duty 35%. Command max 4000 ms, gesture max 1500 ms. Queue max 3; `sequence` string e.g. `spin_left:800,forward:1500`. LLM never gets raw PWM. Stop / new listen / `self.robot.stop` immediately PWM 0 + STBY low.
4. **Do not** implement custom face PNGs / `RobotFaceDisplay` in this session. Keep stock display + chat + status bar.

Need C1 fitted and T0 (wheels dead at idle) before first PWM. Human watches the desk.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face
- Second MCP for emotion (`self.robot.emote` etc.) — face uses WebSocket `type: llm`; wheels use one `move` + `style=command|gesture`
- Hardcode Wi-Fi / API keys
- Rewrite Application / voice WebSocket / ESP-SR
- Forget spec **§4.4**: re-apply `patches/esp-ml307-skip-hostname.patch` after `78/esp-ml307` fetch (`managed_components/` is gitignored)

## Git

Work in `Desktop_AI_buddy`. Push firmware when landscape works, then when T7 stop/move works on the desk — not after the first compile. Sync todo ticks back to the documentation repo before doc push (spec §14).

Start by confirming the xiaozhi tree, then create `desktop-robot/` if missing, then landscape, then motors. Ask the human before spinning wheels.
