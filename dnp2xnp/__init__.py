# dnp2xnp/__init__.py

"""dnp2xnp - Map HID-style input to XInput (vgamepad/ViGEm) virtual gamepad."""

from .mapping import (
    MappingConfig,
    MacroDefinition,
    load_mapping,
    load_mapping_from_dict,
)
from .core import VirtualState, map_input_to_output
from .hid_input import parse_hid_report
from .output import X360GamepadWrapper, send_to_vigem

__all__ = [
    "MappingConfig",
    "MacroDefinition",
    "VirtualState",
    "load_mapping",
    "load_mapping_from_dict",
    "parse_hid_report",
    "map_input_to_output",
    "X360GamepadWrapper",
    "send_to_vigem",
]
