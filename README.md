# EGLO connect.z Remote 99099 for Home Assistant (ZHA)

A Home Assistant automation blueprint for the EGLO connect.z remote, article 99099 (AwoX `ERCU_3groups_Zm`), paired through ZHA. It controls up to three lamps.

[![Open your Home Assistant instance and show the blueprint import dialog with this blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Ffelipog%2FBlueprint_EGLO_REMOTE_99099_ZHA%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feglo_remote_99099_zha.yaml)

## Setup

1. Pair the remote with ZHA.
2. Click the button above and import the blueprint.
3. Create an automation from it. Choose the remote and lamp 1.
4. Optional: install the [quirk](#install-the-quirk) to use every button and lamps 2 and 3.

## Buttons

| Button | Press | Hold | Needs the quirk |
| --- | --- | --- | --- |
| ○ / ⏻ | Off / on | – | No |
| Red, green, blue | Set the color | Set the color | For a press; holding works without it |
| Color wheel (center) | New random color | New random color | No |
| ⟲ Loop | Next color | Previous color | Yes |
| ☀ Large / small | Brighter / dimmer | Maximum / minimum | No |
| Warm / cold (sun / snowflake) | One step warmer / colder | Warmest / coldest | No |
| ♥1, ♥2 | Use the saved color, or your action | Save the color, or your action | No |
| 1, 2, 3 | Choose the lamp the other buttons control | – | Yes |

♥1 and ♥2 can also have a [double press](#favorites) action. This does not need the quirk.

If no lamp is set for 2 or 3, that number controls lamp 1. Without the quirk, every button controls lamp 1, and a short press on red, green or blue only turns the lamp on.

## Warm and cold white

Holding warm or cold, or pressing it again at the lamp's limit, goes past the lamp's own white range by using its color LEDs. You can adjust both shades, or turn this off, under **Warm and cold white** in the automation. Some lamps are dimmer in this mode.

## Favorites

Each favorite has its own setting:

- **Save / use color**: hold to save the lamp's color and brightness, press to bring them back. Each lamp has its own saved color.
- **Custom action**: run any Home Assistant actions, with separate ones for press, hold and double press (two presses within half a second). Leave double press empty if you do not need it: when it is set, a single press reacts half a second later, because it waits for a possible second press.

Saved colors are lost when Home Assistant restarts, unless you give the favorite a storage helper. Create one under **Settings > Devices & services > Helpers > Create helper > Text**, and select it in the automation. Use a different helper for each favorite and each automation.

## Install the quirk

Buttons 1, 2 and 3 send nothing themselves. They change the Zigbee group that the next button press is sent to, and ZHA leaves that group out of its events. The quirk, a small Python file that ZHA loads, adds it back. It also decodes the button presses that ZHA does not recognize.

1. Copy [`quirks/eglo_99099.py`](quirks/eglo_99099.py) to `/config/custom_zha_quirks/` in Home Assistant.
2. Add this to `configuration.yaml`. If you already have a `zha:` section, add only the second line to it:

   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks/
   ```

3. Restart Home Assistant.
4. Open the remote's page in ZHA. Its Zigbee info should show a quirk named `eglo_99099`.

The blueprint detects the quirk by itself. With the quirk installed, the remote sends `eglo_button` events instead of the standard ones, so other automations that listen to this remote's `zha_event` need updating.

The quirk is written for Home Assistant 2026.12.

## Troubleshooting

- **Nothing happens:** go to **Developer tools > Events**, listen to `zha_event` and press a button. If no event appears, pair the remote again.
- **The remote is not in the list:** the blueprint only shows the model `ERCU_3groups_Zm` by `AwoX`. If the device page shows `TLSR82xx`, update the remote's firmware with the AwoX app and pair it again.
- **Lamps 2 and 3 do not react:** check that the quirk is loaded. Then press 2, press ⏻, and look for `group: 2` in the `zha_event`.
- **The remote seems asleep:** press any button other than 1, 2 or 3 to wake it.

## Status

Tested with simulated button presses on Home Assistant 2026.12.4 and ZHA 2.5.2. The events without the quirk match recordings from a real remote. The blueprint and quirk also work on a real remote with separate lamps on 1, 2 and 3.

Devices used with the real remote:

| Device | Model | Manufacturer | Used for |
| --- | --- | --- | --- |
| Lamp | `ZB-CL01` | eWeLight | Lamp 2 or 3 |
| Lamp | `LCT012` | Signify Netherlands B.V. | Lamp 2 or 3 |
| Shutter | `TS130F` | `_TZ3210_dwytrmda` | Favorite with custom actions, press and hold |

Double press has only been tested with simulated button presses so far.

If something does not work with your lamps, please open an issue.

## Credits

The AwoX button codes and group numbers come from [zigbee-herdsman-converters](https://github.com/Koenkk/zigbee-herdsman-converters) and [zha-device-handlers #2646](https://github.com/zigpy/zha-device-handlers/pull/2646).
