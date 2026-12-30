# EGLO 99099 remote blueprint (ZHA)

Home Assistant automation blueprint for the EGLO connect.z remote 99099 (AwoX `ERCU_3groups_Zm`), plus an optional ZHA quirk. This repo is public and other people import the blueprint from `main`.

## Files

- `blueprints/automation/eglo_remote_99099_zha.yaml`: the blueprint. The README import button and `source_url` point to this path, so do not move or rename it.
- `quirks/eglo_99099.py`: the optional quirk.
- `README.md`: user documentation. Update its button table when behavior changes.
- `commands.txt`: `zha_event` recordings from the real remote, local only. It contains the remote's hardware address: do not commit it as is. One label is wrong: the second "press off event 2" is the ON event.

## How the remote works

- Buttons 1/2/3 send nothing. They select the Zigbee group for the next button: 32778, 32779 or 32780. ZHA drops the group from `zha_event`, so a blueprint alone cannot tell the lamps apart.
- A short press on red/green/blue sends non-standard command 0x30 on cluster 0x0300, and ⟲ sends 0x10 on cluster 0x0008. ZHA cannot decode them, so without the quirk a short color press looks exactly like ON.
- Color, wheel, warm and cold presses are followed by an extra `on`. The blueprint skips an `on` within 1 s of a lamp change; the quirk drops one within 0.5 s.
- `step_color_temp`: `step_mode` 1 is warmer, 3 is colder.

## Design

- The quirk replaces the standard events with `command: eglo_button`, `args: {button, press, group}`. The blueprint accepts both kinds and turns them into one `button` variable, such as `red_short`. Without the quirk the group is always 1.
- Required inputs: the remote and lamp 1. Lamps 2 and 3 are optional. If the selected number has no lamp, use lamp 1: the remote stays on the last number pressed, so doing nothing makes it look broken.
- The remote selector filters on the exact model, because EGLO lamps are also made by AwoX.
- The wheel always moves to a random hue at least 60 degrees away.
- Warm/cold: a press moves 64 mireds. Holding, or pressing again at the lamp's limit, switches to an adjustable RGB shade beyond the white range (`extra_white`).
- Favorites: save/recall color, or custom actions, chosen separately for each. Colors go in an `input_text` helper if one is set, otherwise in a `scene.create` scene that is lost on restart.
- Double press exists only for favorites, as part of `action` mode. There is no separate option for it (user's choice): an empty double press action means no double press and no delay. To detect that, the blueprint sends the action to itself in an `eglo_99099_double_press_check` event. Do not load it into a variable instead: a template error in the user's action then stops the run, even with `continue_on_error`. It is done in the blueprint, not the quirk, so it works without the quirk. The first press waits 500 ms for the second. The second press also queues its own run, so the first run creates a temporary `scene.<automation>_double_press` to tell that run to do nothing; that run deletes it.
- ⟲ moves the hue by 30 degrees. EGLO's intended function is unknown, so this was our choice.

## Testing

Test every change against real Home Assistant code, outside this repo:

- Python 3.14 environment with `homeassistant`, and the `zha` and `zha-quirks` versions from that release's `components/zha/manifest.json`. Last used: 2026.12.4, 2.5.2, 2.5.1. `uv` can install Python 3.14.
- Blueprint: start a `HomeAssistant` instance with fake light entities, create an automation from the blueprint, fire `zha_event` and check the light calls. Cover both event kinds.
- Quirk: use `tests/common.py` and `tests/conftest.py` from the matching `zigpy/zha` tag, and send raw packets through `packet_received` for groups 1 to 3. On Windows, use `WindowsSelectorEventLoopPolicy`, or the tests hang.

After a push, users must re-import the blueprint in Home Assistant (Settings > Automations & scenes > Blueprints > ⋮ > Re-import). Quirk changes need the file copied again and a restart.

## History

- 2026-12-30: First version of the blueprint, quirk and README.
- 2026-12-30: After the first try in Home Assistant: the remote list no longer shows lamps, and warm and cold go further.
- 2026-12-30: With the quirk installed on the real remote, only favorites with custom actions worked. Cause: 2 or 3 was selected without a lamp set. Confirmed by the user: after pressing 1, red and the other buttons worked. An unset lamp now falls back to lamp 1.
- 2026-12-30: The user confirmed on the real remote that 2 and 3 fall back to lamp 1 when only one lamp is set, and that the rest looks good.
- 2026-12-30: The user tested separate lamps on 2 and 3 with the real remote: a `ZB-CL01` (eWeLight) and an `LCT012` (Signify Netherlands B.V.). A favorite with custom actions also controlled a `TS130F` shutter (`_TZ3210_dwytrmda`), with both press and hold.
- 2026-12-30: Added a double press action for favorites 1 and 2, at the user's request. Tested with simulated presses 20 to 450 ms apart, with both event kinds.
- 2026-12-30: Removed the separate "Custom action with double press" option at the user's request. Double press is now part of "Custom action" and is off when left empty.
- 2026-12-30: The user confirmed that double press works on the real remote, with the 500 ms window.
- 2026-12-30: Published release v1.0.0 on GitHub (commit `a919497`). Users still import from `main`; releases only mark stable versions and announce changes.

## Open points

- None.
