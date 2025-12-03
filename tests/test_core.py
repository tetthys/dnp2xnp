# tests/test_core.py

from dnp2xnp.core import map_input_to_output
from dnp2xnp.mapping import load_mapping_from_dict


def test_map_input_to_output_buttons_and_axes():
    cfg = load_mapping_from_dict(
        {
            "axes": {"X": "left_stick_x"},
            "buttons": {"1": "A"},
        }
    )

    input_state = {
        "axes": {"X": 0.5},
        "buttons": {"1": True},
        "dpad": {},
    }

    vs = map_input_to_output(input_state, cfg)

    assert vs.axes["left_stick_x"] == 0.5
    assert "A" in vs.buttons


def test_map_input_to_output_with_macro():
    cfg = load_mapping_from_dict(
        {
            "axes": {},
            "buttons": {"1": "A"},
            "macros": {
                "comboAB": {
                    "outputs": ["A", "B"],
                    "mode": "simultaneous",
                }
            },
            "mapping": {
                "2": "comboAB",
            },
        }
    )

    # Press button 1 (A) and button 2 (macro -> A+B)
    input_state = {
        "axes": {},
        "buttons": {"1": True, "2": True},
        "dpad": {},
    }

    vs = map_input_to_output(input_state, cfg)

    # A comes from direct mapping, B from macro
    assert "A" in vs.buttons
    assert "B" in vs.buttons
