# dnp2xnp/output.py

from __future__ import annotations

from typing import Dict

import vgamepad as vg

from .core import VirtualState


# ---------------------------------------------------------------------------
# XInput logical button -> vgamepad constants mapping
# ---------------------------------------------------------------------------


XINPUT_BUTTON_MAP: Dict[str, vg.XUSB_BUTTON] = {
    "A": vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
    "B": vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
    "X": vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
    "Y": vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
    "left_shoulder": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
    "right_shoulder": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
    "back": vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
    "start": vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
    "left_thumb": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
    "right_thumb": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
    "dpad_up": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
    "dpad_down": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
    "dpad_left": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
    "dpad_right": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
}


class X360GamepadWrapper:
    """Thin wrapper around vgamepad.VX360Gamepad.

    This wrapper provides a simple `apply_state` method that consumes
    a VirtualState and sends it to the underlying virtual gamepad.
    """

    def __init__(self) -> None:
        # Creates a new virtual XBox 360 gamepad via ViGEmBus.
        self._pad = vg.VX360Gamepad()

    def apply_state(self, state: VirtualState) -> None:
        """Apply the given VirtualState to the virtual gamepad.

        Strategy:
            - Reset the device to a neutral state.
            - Press any buttons present in state.buttons.
            - Set joysticks and triggers from state.axes.
            - Call update().
        """
        # Reset to neutral to avoid stale button/axis states.
        self._pad.reset()

        # Buttons
        for logical, button_const in XINPUT_BUTTON_MAP.items():
            if logical in state.buttons:
                self._pad.press_button(button=button_const)

        # Sticks and triggers (float in [-1,1] or [0,1])
        lx = float(state.axes.get("left_stick_x", 0.0))
        ly = float(state.axes.get("left_stick_y", 0.0))
        rx = float(state.axes.get("right_stick_x", 0.0))
        ry = float(state.axes.get("right_stick_y", 0.0))
        lt = float(state.axes.get("left_trigger", 0.0))
        rt = float(state.axes.get("right_trigger", 0.0))

        # Joysticks
        # vgamepad uses -1.0..1.0 range for float APIs
        self._pad.left_joystick_float(
            x_value_float=lx,
            y_value_float=ly,
        )
        self._pad.right_joystick_float(
            x_value_float=rx,
            y_value_float=ry,
        )

        # Triggers
        # vgamepad uses 0.0..1.0 range for float APIs
        self._pad.left_trigger_float(value_float=lt)
        self._pad.right_trigger_float(value_float=rt)

        # Send the report to the system
        self._pad.update()

    def close(self) -> None:
        """Close the wrapper.

        VX360Gamepad does not provide an explicit close, the object
        being garbage-collected is enough. This method exists for
        symmetry and future extensions.
        """
        # Nothing to do here for now.
        return


def send_to_vigem(state: VirtualState, gamepad: X360GamepadWrapper) -> None:
    """Send a VirtualState to a given X360GamepadWrapper."""
    gamepad.apply_state(state)
