# Cold-start prompt (paste into a new Cursor chat in the firmware folder)

Copy everything below the line into the **firmware** workspace (`Desktop_AI_buddy`), not this documentation repo.

---

You are starting cold. There is no prior chat. Do not invent product decisions.

## Repos

- **Docs (source of truth):** clone or open `https://github.com/Timthn/Desktop_robot_documentation-`
- **Firmware (this folder):** `https://github.com/Timthn/Desktop_AI_buddy` — must contain the [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) tree. If empty, seed it with `git clone --recursive` from upstream, remotes: `origin` = Desktop_AI_buddy, `upstream` = 78/xiaozhi-esp32.
- Cursor GitHub MCP login may be `Timthngan`. If push to `Timthn/Desktop_AI_buddy` fails, ask the human to add `Timthngan` as collaborator.

## Read first (in this order)

1. `05-software/software-spec-v0.md` — **wins** all product/firmware arguments (including §14 git)
2. `05-software/agent.todo.md` — your coding order
3. `05-software/developer.todo.md` — bring-up checklist; rows tagged `[agent]` / `[you]` / `[both]`. Agent runs what it can; human verifies T5+
4. `03-hardware/hardware_doc/pin-config.md` + `03-hardware/wiring.svg` (SVG wins if they disagree)

## What this product is

Desk voice companion on wheels. Fork Xiaozhi, official [xiaozhi.me](https://xiaozhi.me), English conversation, wake **Hi ESP**. Hardware is **already wired** per pin-config. “Custom board” means a **firmware folder** `main/boards/desktop-robot/` (GPIO table), **not a new PCB**. Do not ask to resolder.

## Tonight vs later

**Phase 0 first:** stock donor board `Bread Compact WiFi + LCD` must **talk** (hotspot + xiaozhi.me + ~20 s English). LCD may be **black** (donor RST=GPIO45; this robot’s RST wire is **GPIO39**). That is expected. Do **not** add `desktop-robot/` until the human confirms T5 (voice works).

After T5: Phase A = copy donor → `desktop-robot/`, RST **39**, type `desktop-robot`, 16 MB. Then B (face placeholders until Q1), then C (motors). Stop at each hardware gate.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi or API keys (Wi-Fi = phone **2.4 GHz hotspot** via `http://192.168.4.1`; keys live on xiaozhi.me)
- Forget spec **§4.4**: `managed_components/` is gitignored — re-apply `patches/esp-ml307-skip-hostname.patch` after every `78/esp-ml307` fetch, or OTA dies with `-0x2700`
- Rewrite Application / voice WebSocket / ESP-SR
- Generate final 21 face PNGs until spec Q1 (LCD invert/SWAP_XY) is locked
- Battery ADC (hold); motors before A+B2 and capacitor C1
- Hide status bar or chat text until face art ships (Q3/Q4)

## Git (spec §14)

- Push **when a phase actually passed on the desk**, not after typing files. Phase A push = T5 true, then push **both** repos.
- You may **copy** `agent.todo.md` into this firmware folder as `agent.todo.working.md` and tick it while coding. **Before push:** merge ticks (and any real spec fixes) back into the documentation repo. Do not let the working copy become a second spec.

## Locked (do not reopen)

English + Hi ESP; RST GPIO39; onboard RGB (header 38/48 empty); chat text + status bar stay until face art; emotion JSON from cloud drives the face; emotion→motion fallback on, **stop always wins**; two repos as above. Official `api.tenclass.net` TLS hostname skip: spec **§4.4** (re-apply after `managed_components` refresh).

Start by: (1) confirm this folder is a full xiaozhi tree, (2) tell the human what they must do from developer.todo (IDF 6.0.2, donor flash, hotspot, bind), (3) wait for T5 before creating `desktop-robot/`.
