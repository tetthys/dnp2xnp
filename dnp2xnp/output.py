# dnp2xnp/output.py

from __future__ import annotations

import os
from typing import Dict

from .core import VirtualState

# ---------------------------------------------------------------------------
# vgamepad import with safe fallback
# ---------------------------------------------------------------------------

try:
    import vgamepad as vg  # type: ignore[import-not-found]
    _HAS_VGAMEPAD = True
except Exception:
    vg = None  # type: ignore[assignment]
    _HAS_VGAMEPAD = False

# Decide whether to force mock backend
_FORCE_MOCK = os.getenv("DNP2XNP_FORCE_MOCK_VGAMEPAD", "0") == "1"


def _create_mock_vgamepad_module():
    """Create a simple mock vgamepad-like module for testing.

    This mock is intentionally minimal: it only implements the attributes
    used by this library and does nothing on method calls.
    """

    class _MockXUSB_BUTTON:
        # Just hold attributes so that XINPUT_BUTTON_MAP can reference them.
        XUSB_GAMEPAD_A = "A"
        XUSB_GAMEPAD_B = "B"
        XUSB_GAMEPAD_X = "X"
        XUSB_GAMEPAD_Y = "Y"
        XUSB_GAMEPAD_LEFT_SHOULDER = "LEFT_SHOULDER"
        XUSB_GAMEPAD_RIGHT_SHOULDER = "RIGHT_SHOULDER"
        XUSB_GAMEPAD_BACK = "BACK"
        XUSB_GAMEPAD_START = "START"
        XUSB_GAMEPAD_LEFT_THUMB = "LEFT_THUMB"
        XUSB_GAMEPAD_RIGHT_THUMB = "RIGHT_THUMB"
        XUSB_GAMEPAD_DPAD_UP = "DPAD_UP"
        XUSB_GAMEPAD_DPAD_DOWN = "DPAD_DOWN"
        XUSB_GAMEPAD_DPAD_LEFT = "DPAD_LEFT"
        XUSB_GAMEPAD_DPAD_RIGHT = "DPAD_RIGHT"

    class _MockVX360Gamepad:
        def __init__(self) -> None:
            self._buttons = set()
            self._axes = {}

        def reset(self) -> None:
            # Reset internal state (no-op for tests)
            self._buttons.clear()
            self._axes.clear()

        def press_button(self, button) -> None:
            # Record pressed button (no side effects)
            self._buttons.add(button)

        def left_joystick_float(self, x_value_float: float, y_value_float: float) -> None:
            self._axes["left_x"] = float(x_value_float)
            self._axes["left_y"] = float(y_value_float)

        def right_joystick_float(self, x_value_float: float, y_value_float: float) -> None:
            self._axes["right_x"] = float(x_value_float)
            self._axes["right_y"] = float(y_value_float)

        def left_trigger_float(self, value_float: float) -> None:
            self._axes["lt"] = float(value_float)

        def right_trigger_float(self, value_float: float) -> None:
            self._axes["rt"] = float(value_float)

        def update(self) -> None:
            # In real vgamepad this sends the HID report; here it does nothing.
            pass

    class _MockVGModule:
        XUSB_BUTTON = _MockXUSB_BUTTON
        VX360Gamepad = _MockVX360Gamepad

    return _MockVGModule()


# If vgamepad is not available or forced mock is enabled, replace with mock.
if not _HAS_VGAMEPAD or _FORCE_MOCK:
    vg = _create_mock_vgamepad_module()  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# XInput logical button -> vgamepad constants mapping
# ---------------------------------------------------------------------------

XINPUT_BUTTON_MAP: Dict[str, object] = {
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
    """Thin wrapper around vgamepad.VX360Gamepad (or its mock).

    This wrapper provides a simple `apply_state` method that consumes
    a VirtualState and sends it to the underlying virtual gamepad.
    """

    def __init__(self) -> None:
        # Creates a new virtual XBox 360 gamepad (or mock).
        self._pad = vg.VX360Gamepad()

    def apply_state(self, state: VirtualState) -> None:
        """Apply the given VirtualState to the virtual gamepad.

        Strategy:
            - Reset the device to a neutral state.
            - Press any buttons present in state.buttons.
            - Set joysticks and triggers from state.axes.
            - Call update().
        """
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

        self._pad.left_joystick_float(x_value_float=lx, y_value_float=ly)
        self._pad.right_joystick_float(x_value_float=rx, y_value_float=ry)
        self._pad.left_trigger_float(value_float=lt)
        self._pad.right_trigger_float(value_float=rt)

        self._pad.update()

    def close(self) -> None:
        """Close the wrapper.

        VX360Gamepad does not provide an explicit close, the object
        being garbage-collected is enough. This method exists for
        symmetry and future extensions.
        """
        return


def send_to_vigem(state: VirtualState, gamepad: X360GamepadWrapper) -> None:
    """Send a VirtualState to a given X360GamepadWrapper."""
    gamepad.apply_state(state)
