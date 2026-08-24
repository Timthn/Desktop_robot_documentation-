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

**T5 is done. T3 speaker is done. Phase A is on the desk (Q1 locked). T7 motors are done** (F/B OK; turns / `turn_around` desk-accepted at 50%, keep 800 / 1600 ms). Face v0 PNGs follow `emotion`. Local motor defaults: duty **50%**, `duty_percent` 25–80, cap **8000 ms**. Emotion fallback **off**. Role prompt **pasted**. Vietnam KB **uploaded**. Desk power = **USB (logic/LCD, stay plugged)** + **Type-C re-soldered as 5 V motor inlet** — pack-only **flickers the LCD**.

**Next (not a new board folder):**

1. Battery: solder 100 kΩ / 100 kΩ on GPIO1, then `BATTERY_MONITOR_ENABLE 1`. Do not enable on a floating pin. T6 is ADC — do not unplug USB to “run on battery” until LCD flicker is fixed.
2. Optional: ceremony closing-speech paragraph in KB + prompt (no MCP).

Do **not** recreate `desktop-robot/` or edit the donor folder. Do **not** hide chat/status yet (Q3/Q4). Do **not** firmware-swap left/right wheels.

## Do not

- PlatformIO; `USE_EMOTE_MESSAGE_STYLE`; `assets.bin` as the face; edit `bread-compact-wifi-lcd` in place
- Hardcode Wi-Fi or API keys (Wi-Fi = phone **2.4 GHz hotspot** via `http://192.168.4.1`; keys live on xiaozhi.me)
- Forget spec **§4.4**: `managed_components/` is gitignored — re-apply `patches/esp-ml307-skip-hostname.patch` after every `78/esp-ml307` fetch, or OTA dies with `-0x2700`
- Rewrite Application / voice WebSocket / ESP-SR
- Generate a second face pack unless replacing the existing 21 names
- Battery ADC enable on floating GPIO1; PWM only after C1 + T0 (no twitch)
- Hide status bar or chat text until we drop them together (Q3/Q4)

## Git (spec §14)

- Push after landscape works, then after T7 motors, not after typing files. Spec §14.
- You may **copy** `agent.todo.md` into this firmware folder as `agent.todo.working.md` and tick it while coding. **Before push:** merge ticks (and any real spec fixes) back into the documentation repo. Do not let the working copy become a second spec.

## Locked (do not reopen)

English + Hi ESP; RST GPIO39; onboard RGB (header 38/48 empty); chat text + status bar stay until we hide them with a product-final face; emotion JSON from cloud drives the face; emotion→motion fallback **off**, **stop always wins**; two repos as above. Official `api.tenclass.net` TLS hostname skip: spec **§4.4** (re-apply after `managed_components` refresh). Q1 invert is on — do not disable it to fix eye colour. Desk demo power = USB + rewired Type-C.

Start by reading `agent.todo.md`. Wait for human T0/C1 before PWM. Speaker: wiring only.
