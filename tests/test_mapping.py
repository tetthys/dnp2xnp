# tests/test_mapping.py

from pathlib import Path

from dnp2xnp.mapping import load_mapping, load_mapping_from_dict, MappingConfig


def test_load_mapping_from_dict_basic():
    data = {
        "axes": {"X": "left_stick_x"},
        "buttons": {"1": "A"},
        "dpad": {"up": "dpad_up"},
        "macros": {
            "comboAB": {
                "outputs": ["A", "B"],
                "mode": "simultaneous",
            }
        },
        "mapping": {
            "11": "comboAB",
        },
    }

    cfg: MappingConfig = load_mapping_from_dict(data)
    assert cfg.axes["X"] == "left_stick_x"
    assert cfg.buttons["1"] == "A"
    assert cfg.dpad["up"] == "dpad_up"
    assert "comboAB" in cfg.macros
    assert cfg.macro_bindings["11"] == "comboAB"


def test_load_mapping_from_file(tmp_path: Path):
    yaml_text = """
axes:
  X: left_stick_x
buttons:
  1: A
"""

    path = tmp_path / "mapping.yaml"
    path.write_text(yaml_text, encoding="utf-8")

    cfg = load_mapping(path)
    assert cfg.axes["X"] == "left_stick_x"
    assert cfg.buttons["1"] == "A"
