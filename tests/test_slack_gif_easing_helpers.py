import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
EASING_PATH = ROOT / "slack-gif-creator" / "core" / "easing.py"


def load_easing_module():
    spec = importlib.util.spec_from_file_location("slack_gif_easing", EASING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


easing = load_easing_module()


def test_get_easing_returns_named_functions_and_linear_fallback():
    assert easing.get_easing("bounce") is easing.ease_in_out_bounce
    assert easing.get_easing("anticipate") is easing.ease_back_in
    assert easing.get_easing("unknown-easing") is easing.linear


def test_interpolate_uses_selected_easing_and_fallback():
    assert easing.interpolate(10, 20, 0.5, "linear") == pytest.approx(15)
    assert easing.interpolate(10, 20, 0.5, "ease_in") == pytest.approx(12.5)
    assert easing.interpolate(10, 20, 0.25, "missing") == pytest.approx(12.5)


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        ("vertical", (1.25, 0.75)),
        ("horizontal", (0.75, 1.25)),
        ("both", (0.85, 0.85)),
        ("none", (1.0, 1.0)),
    ],
)
def test_apply_squash_stretch_handles_each_direction(direction, expected):
    result = easing.apply_squash_stretch((1.0, 1.0), 0.5, direction)
    assert result == pytest.approx(expected)


def test_calculate_arc_motion_preserves_endpoints_and_midpoint_peak():
    assert easing.calculate_arc_motion((0, 0), (10, 0), 5, 0) == pytest.approx(
        (0, 0)
    )
    assert easing.calculate_arc_motion((0, 0), (10, 0), 5, 1) == pytest.approx(
        (10, 0)
    )
    assert easing.calculate_arc_motion((0, 0), (10, 0), 5, 0.5) == pytest.approx(
        (5, -5)
    )


def test_bounce_and_elastic_helpers_preserve_boundary_values():
    for func_name in (
        "bounce_in",
        "bounce_out",
        "bounce",
        "elastic_in",
        "elastic_out",
        "elastic",
    ):
        func = easing.get_easing(func_name)
        assert func(0) == pytest.approx(0)
        assert func(1) == pytest.approx(1)
