# Desktop Robot — Documentation

Design docs, hardware wiring, printable chassis, and software spec for a **desk voice companion on wheels** (Xiaozhi / ESP32-S3).

This documentation repo is the product + hardware + mechanical **source of truth**. Firmware is in a separate repo.

<p align="center">
  <img src="media/desktop_robot_photo.jpg" alt="Desktop AI Buddy on the desk" width="420">
</p>

**Demo video (~44 s):** [Watch on Google Drive](https://drive.google.com/file/d/1nBvJBAVfND-i_Tvr9Yp2zcVKm53141Sx/view?usp=sharing)

## Related repositories

| Repo | Role |
|---|---|
| **Full documentation (this repo)** — [Timthn/Desktop_robot_documentation-](https://github.com/Timthn/Desktop_robot_documentation-) | PRD, pins, power, wiring, chassis, software spec, todos |
| **Firmware** — [Timthn/Desktop_AI_buddy](https://github.com/Timthn/Desktop_AI_buddy) | ESP-IDF / Xiaozhi fork · board `desktop-robot` |

## Start here

| Doc | What |
|---|---|
| [Product requirements](02-product/prd.md) | Goals, scope, face + voice + motion |
| [Software spec v0](05-software/software-spec-v0.md) | Firmware phases, board config, bring-up tests (**Q1 locked; T7 pass 2026-08-24**) |
| [Developer todo](05-software/developer.todo.md) | Bring-up checklist — `[agent]` / `[you]` / `[both]` per step |
| [Agent todo](05-software/agent.todo.md) | Firmware coding order in the xiaozhi fork (stop at hardware gates) |
| [Xiaozhi role prompt](05-software/xiaozhi-role-prompt.md) | Paste into xiaozhi.me (50% duty, 8 s cap, L/R mirror, short greeting) |
| [Demo knowledge base](05-software/demo-knowledge-base-vietnam.md) | Vietnam / Hanoi / VinUni / Vingroup — **uploaded** to xiaozhi KB |
| [Phase 2 start prompt](05-software/phase2-start-prompt.md) | New firmware chat: T6 / pack-only LCD flicker, not a new board folder |
| [Cold-start prompt](05-software/cold-start-prompt.md) | Paste into a new firmware-folder chat |
| [Pin config](03-hardware/hardware_doc/pin-config.md) | GPIO map and wiring rules |
| [Hardware spec](03-hardware/hardware_doc/hardware-spec.md) | Parts and electrical limits |
| [Power design](03-hardware/power-design.md) | Product 18650 + **desk dual 5 V** (USB + rewired Type-C; pack-only flickers LCD) |
| [Wiring diagram](03-hardware/wiring.svg) | Physical solder reference (SVG wins over text) |
| [Chassis / STL](04-frame/README.md) | OpenSCAD → printable box + lid |

## Folder layout

```
01-brainstorming/   early mindmaps
02-product/         PRD
03-hardware/        wiring, power, pin-config, Wokwi, review notes
04-frame/           OpenSCAD chassis + exported STLs
05-software/        software spec (no firmware source here)
```

## Conventions

- Units: **mm**. Body origin at floor centre; **+Y forward** (screen), **+X right**, **+Z up**.
- If `pin-config.md` and `wiring.svg` disagree, **fix the markdown** — the SVG is authoritative.
- LCD reset is **GPIO39** (never GPIO45). Onboard RGB LED is **GPIO48 or 38** depending on DevKit revision — header pins stay empty.
- Git: firmware in `Desktop_AI_buddy`, docs here. Push when a **phase actually passed** on hardware. Another agent may copy `05-software/agent.todo.md` as a working checklist — merge it back before push. Details in [software spec §14](05-software/software-spec-v0.md).

## Regenerate helpers

```bash
python 03-hardware/_check_wiring.py    # validate wiring.svg netlist
python _gen_pdf.py                     # export hardware PDFs (if configured)
```
