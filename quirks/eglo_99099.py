"""ZHA quirk for the EGLO connect.z remote 99099 (AwoX ERCU_3groups_Zm).

Every button press becomes one `zha_event`:

    command: eglo_button
    args: {button: red, press: short, group: 2}

`group` is the lamp selected with the 1/2/3 buttons. Those buttons send nothing
themselves: they change the Zigbee group that the next button press is sent to.
"""

import time

from zhaquirks.builder import QuirkBuilder
from zhaquirks.clusters import CustomCluster
from zhaquirks.device import CustomZigpyDevice
import zigpy.types as t
from zigpy.zcl import ClusterType
from zigpy.zcl.clusters.general import LevelControl, OnOff, Scenes
from zigpy.zcl.clusters.lighting import Color

# Buttons 1, 2 and 3 address groups 32778, 32779 and 32780
GROUP_BASE = 32777

# The remote sends an extra "on" right after most color buttons
EXTRA_ON_WINDOW = 0.5

SHORT = "short"
LONG = "long"

HUES = {254: "red", 255: "red", 84: "green", 85: "green", 169: "blue", 170: "blue"}


def decode(cluster_id, command_id, args):
    """Return (button, press) for a command, or None if it is not a button."""
    if isinstance(args, bytes):
        # AwoX commands that are not part of the Zigbee standard
        if cluster_id == Color.cluster_id and command_id == 0x30 and len(args) >= 2:
            button = HUES.get(args[1])
            return (button, SHORT) if button else None
        if cluster_id == LevelControl.cluster_id and command_id == 0x10:
            if len(args) >= 2 and args[1] in (1, 2):
                return "loop", SHORT if args[1] == 1 else LONG
        return None

    if cluster_id == OnOff.cluster_id:
        return {0x00: ("off", SHORT), 0x01: ("on", SHORT)}.get(command_id)

    if cluster_id == LevelControl.cluster_id:
        if command_id in (0x02, 0x06):  # step
            return "dim_down" if args.step_mode == 1 else "dim_up", SHORT
        if command_id in (0x00, 0x04):  # move to level
            return "dim_down" if args.level <= 1 else "dim_up", LONG

    if cluster_id == Scenes.cluster_id and command_id in (0x04, 0x05):
        if args.scene_id in (1, 2):
            return f"fav{args.scene_id}", LONG if command_id == 0x04 else SHORT

    if cluster_id == Color.cluster_id:
        if command_id == 0x06:  # move to hue and saturation
            button = HUES.get(args.hue)
            return (button, LONG) if button else None
        if command_id == 0x41:  # enhanced move hue
            return "wheel", SHORT if args.move_mode == 1 else LONG
        if command_id == 0x4C:  # step color temperature
            return "warm" if args.step_mode == 1 else "cold", SHORT
        if command_id == 0x0A:  # move to color temperature
            return "warm" if args.color_temp_mireds > 300 else "cold", LONG

    return None


class EgloRemote(CustomZigpyDevice):
    """Remote that remembers which group the current packet was sent to."""

    eglo_group = 1
    eglo_last_button = float("-inf")

    def packet_received(self, packet):
        """Note the group before the packet is decoded."""
        self.eglo_group = 1
        if packet.dst is not None and packet.dst.addr_mode == t.AddrMode.Group:
            group = int(packet.dst.address) - GROUP_BASE
            if group in (1, 2, 3):
                self.eglo_group = group
        super().packet_received(packet)


class ButtonCluster(CustomCluster):
    """Replace the standard events with `eglo_button`."""

    def handle_message(self, hdr, args):
        """Turn a button command into a single event."""
        pressed = (
            decode(self.cluster_id, hdr.command_id, args)
            if hdr.frame_control.is_cluster
            else None
        )
        if pressed is None:
            super().handle_message(hdr, args)
            return

        self.handle_cluster_request(hdr, args)

        device = self.endpoint.device
        now = time.monotonic()
        button, press = pressed
        if button == "on" and now - device.eglo_last_button < EXTRA_ON_WINDOW:
            return
        if button != "on":
            device.eglo_last_button = now

        self.listener_event(
            "zha_send_event",
            "eglo_button",
            {"button": button, "press": press, "group": device.eglo_group},
        )


class EgloOnOff(ButtonCluster, OnOff):
    """On and off."""


class EgloLevel(ButtonCluster, LevelControl):
    """Brightness and loop."""


class EgloScenes(ButtonCluster, Scenes):
    """Favorites."""


class EgloColor(ButtonCluster, Color):
    """Colors and color temperature."""


(
    QuirkBuilder("AwoX", "ERCU_3groups_Zm")
    .zigpy_device_class(EgloRemote)
    .replaces(EgloOnOff, cluster_type=ClusterType.Client)
    .replaces(EgloLevel, cluster_type=ClusterType.Client)
    .replaces(EgloScenes, cluster_type=ClusterType.Client)
    .replaces(EgloColor, cluster_type=ClusterType.Client)
    .add_to_registry()
)
