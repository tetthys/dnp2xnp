# dnp2xnp/mapping.py

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import yaml

from .utils import MappingError


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class MacroDefinition:
    """Macro definition loaded from YAML mapping file.

    Attributes:
        name: Macro name.
        outputs: List of XInput logical button names (e.g. "A", "B", "dpad_up").
        mode: Macro mode. For now: "simultaneous", "turbo", "sequence".
    """

    name: str
    outputs: List[str]
    mode: str = "simultaneous"


@dataclass
class MappingConfig:
    """Normalized mapping configuration.

    Attributes:
        axes: Dict mapping HID axis id -> logical axis key.
        buttons: Dict mapping HID button id -> logical button key.
        dpad: Dict mapping logical directions ("up","down","left","right")
              -> logical button key (e.g. "dpad_up").
        macros: Dict from macro name -> MacroDefinition.
        macro_bindings: Dict HID button id -> macro name.
        raw: Raw dictionary loaded from YAML, mainly for debugging.
    """

    axes: Dict[str, str] = field(default_factory=dict)
    buttons: Dict[str, str] = field(default_factory=dict)
    dpad: Dict[str, str] = field(default_factory=dict)
    macros: Dict[str, MacroDefinition] = field(default_factory=dict)
    macro_bindings: Dict[str, str] = field(default_factory=dict)
    raw: Dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def load_mapping(path: str | Path) -> MappingConfig:
    """Load a YAML mapping file from disk and build a MappingConfig.

    Args:
        path: Path to YAML mapping file.

    Returns:
        MappingConfig instance.

    Raises:
        MappingError: If YAML cannot be parsed or structure is invalid.
    """
    p = Path(path)
    if not p.exists():
        raise MappingError(f"Mapping file does not exist: {p}")

    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive
        raise MappingError(f"Failed to parse YAML mapping file: {exc}") from exc

    if not isinstance(data, dict):
        raise MappingError("Mapping YAML must contain a top-level object (dict).")

    return load_mapping_from_dict(data)


def load_mapping_from_dict(data: Dict[str, Any]) -> MappingConfig:
    """Build MappingConfig from a plain Python dict.

    This is convenient for tests and programmatic configuration.
    """
    cfg = MappingConfig(raw=data)

    # Normalize axes: keep keys as strings
    axes = data.get("axes", {}) or {}
    if not isinstance(axes, dict):
        raise MappingError("'axes' section must be a dict.")
    cfg.axes = {str(k): str(v) for k, v in axes.items()}

    # Normalize buttons: HID button id -> logical button
    buttons = data.get("buttons", {}) or {}
    if not isinstance(buttons, dict):
        raise MappingError("'buttons' section must be a dict.")
    cfg.buttons = {str(k): str(v) for k, v in buttons.items()}

    # D-pad mapping
    dpad = data.get("dpad", {}) or {}
    if not isinstance(dpad, dict):
        raise MappingError("'dpad' section must be a dict if present.")
    cfg.dpad = {str(k): str(v) for k, v in dpad.items()}

    # Macros definition
    macros = data.get("macros", {}) or {}
    if not isinstance(macros, dict):
        raise MappingError("'macros' section must be a dict if present.")

    cfg.macros = {}
    for name, macro_def in macros.items():
        if not isinstance(macro_def, dict):
            raise MappingError(f"Macro '{name}' must be an object.")
        outputs = macro_def.get("outputs", [])
        mode = macro_def.get("mode", "simultaneous")
        if not isinstance(outputs, list):
            raise MappingError(f"Macro '{name}' outputs must be a list.")
        cfg.macros[str(name)] = MacroDefinition(
            name=str(name),
            outputs=[str(o) for o in outputs],
            mode=str(mode),
        )

    # Macro bindings: HID button id -> macro name
    mapping_section = data.get("mapping", {}) or {}
    if not isinstance(mapping_section, dict):
        raise MappingError("'mapping' section must be a dict if present.")

    cfg.macro_bindings = {str(k): str(v) for k, v in mapping_section.items()}

    # Basic validation
    _validate_macros(cfg)
    return cfg


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _validate_macros(cfg: MappingConfig) -> None:
    """Validate internal macro relationships."""
    for hid_button, macro_name in cfg.macro_bindings.items():
        if macro_name not in cfg.macros:
            raise MappingError(
                f"Macro binding refers to undefined macro "
                f"'{macro_name}' for HID button '{hid_button}'."
            )
