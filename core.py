# dnp2xnp/core.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Set

from .mapping import MappingConfig


@dataclass
class VirtualState:
    """Logical XInput-like controller state.

    Attributes:
        buttons: Set of logical button names (e.g. "A", "B", "dpad_up").
        axes: Dict from logical axis keys to float values.

    Axis naming convention (example):
        - "left_stick_x", "left_stick_y"
        - "right_stick_x", "right_stick_y"
        - "left_trigger", "right_trigger"

    Axis values are expected to be floats:
        - Sticks: typically in [-1.0, 1.0]
        - Triggers: typically in [0.0, 1.0]
    """

    buttons: Set[str] = field(default_factory=set)
    axes: Dict[str, float] = field(default_factory=dict)


def map_input_to_output(
    input_state: Dict[str, Any],
    config: MappingConfig,
) -> VirtualState:
    """Map a parsed HID input state into a VirtualState.

    This function is pure: it only depends on input_state and config, and
    returns a new VirtualState without mutating any external state.

    Expected input_state shape (convention used by this library):
        {
            "axes":   { "<hid_axis>": float_value, ... },
            "buttons": { "<hid_button>": bool_pressed, ... },
            "dpad":   { "up": bool, "down": bool, "left": bool, "right": bool }
        }

    The HID shapes can be adapted by upstream HID parsers.
    """
    vs = VirtualState()

    # ---------------------------
    # Axes
    # ---------------------------
    axes_state = input_state.get("axes", {}) or {}
    if isinstance(axes_state, dict):
        for hid_axis, value in axes_state.items():
            logical_axis = config.axes.get(str(hid_axis))
            if logical_axis is None:
                continue
            if not isinstance(value, (int, float)):
                continue
            vs.axes[logical_axis] = float(value)

    # ---------------------------
    # Buttons
    # ---------------------------
    buttons_state = input_state.get("buttons", {}) or {}
    if isinstance(buttons_state, dict):
        for hid_button, pressed in buttons_state.items():
            if not pressed:
                continue
            logical_button = config.buttons.get(str(hid_button))
            if logical_button:
                vs.buttons.add(logical_button)

    # ---------------------------
    # D-Pad
    # ---------------------------
    dpad_state = input_state.get("dpad", {}) or {}
    if isinstance(dpad_state, dict):
        for direction, active in dpad_state.items():
            if not active:
                continue
            logical_button = config.dpad.get(str(direction))
            if logical_button:
                vs.buttons.add(logical_button)

    # ---------------------------
    # Macros
    # ---------------------------
    # Local import to avoid circular dependency at module import time.
    from .macros import apply_macros

    vs = apply_macros(vs, input_state, config)
    return vs
