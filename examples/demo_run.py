# examples/demo_run.py

"""Small demo script for dnp2xnp.

This script shows how to:
    - load a mapping,
    - build an input_state,
    - map to VirtualState,
    - send to vgamepad.
"""

from pathlib import Path

from dnp2xnp import (
    X360GamepadWrapper,
    load_mapping,
    map_input_to_output,
)


def main() -> None:
    mapping_path = Path(__file__).with_name("example_mapping.yaml")
    cfg = load_mapping(mapping_path)

    # Fake "input" (for a real app, you would parse HID reports)
    input_state = {
        "axes": {
            "X": 0.5,
            "Y": -0.2,
        },
        "buttons": {
            "1": True,   # A
            "11": True,  # macro comboAB => A+B
        },
        "dpad": {
            "up": True,
        },
    }

    vs = map_input_to_output(input_state, cfg)

    gamepad = X360GamepadWrapper()
    try:
        # Apply the state once.
        # In a real loop you would call this repeatedly at some frequency.
        from dnp2xnp.output import send_to_vigem

        send_to_vigem(vs, gamepad)
    finally:
        gamepad.close()


if __name__ == "__main__":
    main()
