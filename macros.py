# dnp2xnp/macros.py

from __future__ import annotations

from typing import Any, Dict, Optional

from .core import VirtualState
from .mapping import MappingConfig


def apply_macros(
    state: VirtualState,
    input_state: Dict[str, Any],
    config: MappingConfig,
    *,
    tick: Optional[int] = None,
) -> VirtualState:
    """Apply macro rules defined in MappingConfig.

    The function is pure: it returns a new VirtualState.

    Args:
        state: Base VirtualState coming from direct button/axis mapping.
        input_state: Parsed HID-like state (with "buttons" dict).
        config: Mapping configuration.
        tick: Optional logical tick index, which can be used by
              advanced turbo/sequence implementations in the future.

    For now:
        - "simultaneous": simply adds the macro outputs to the button set.
        - "turbo": same as simultaneous in this minimal implementation.
        - "sequence": same as simultaneous in this minimal implementation.
    """
    new_state = VirtualState(
        buttons=set(state.buttons),
        axes=dict(state.axes),
    )

    buttons_state = input_state.get("buttons", {}) or {}
    if not isinstance(buttons_state, dict):
        return new_state

    for hid_button, pressed in buttons_state.items():
        if not pressed:
            continue

        macro_name = config.macro_bindings.get(str(hid_button))
        if not macro_name:
            continue

        macro = config.macros.get(macro_name)
        if not macro:
            continue

        mode = macro.mode or "simultaneous"

        # For now, all modes behave the same: add outputs if macro button is pressed.
        # Users can extend this function to have time-based behavior.
        if mode in ("simultaneous", "turbo", "sequence"):
            for out_button in macro.outputs:
                new_state.buttons.add(out_button)

    return new_state
