# dnp2xnp/hid_input.py

from __future__ import annotations

from typing import Any, Dict, Union


def parse_hid_report(report: Union[bytes, Dict[str, Any]]) -> Dict[str, Any]:
    """Normalize a HID report into an internal dict shape.

    This library focuses on the mapping stage rather than device-specific
    HID parsing. For convenience:

        - If `report` is already a dict with keys like "axes"/"buttons"/"dpad",
          the dict is returned unchanged.
        - If `report` is raw bytes, a NotImplementedError is raised, and the
          user is expected to implement their own HID parser.

    Args:
        report: Raw bytes or pre-parsed dict.

    Returns:
        A dict usable by `map_input_to_output`.

    Raises:
        NotImplementedError: If raw bytes are provided.
    """
    if isinstance(report, dict):
        return report

    raise NotImplementedError(
        "Raw HID report parsing is device-specific. "
        "Provide a dict or implement your own parser on top of this helper."
    )
