"""
Check the witness-based exit-heading prediction in an analytical frame.
"""

import pytest

from cable_bundler.routing.geometry import Vector3, dot
from experiments.experiment_ribbon_constrained_construction.exit_steering import steer
from experiments.experiment_ribbon_fold_route.geometry import PlacedPiece, Pose, Straight
from experiments.experiment_ribbon_terminal_hardware.model import Box, Dimensions, Terminal


def test_steering_reaches_the_selected_face_at_the_same_run_station() -> None:
    """
    The predicted transverse shift equals the calculated face deficit.
    """
    tangent, width = Vector3(1, 0, 0), Vector3(0, 1, 0)
    straight = PlacedPiece(Pose(Vector3(0, 0, 0), tangent, width), Straight(10), "test run")
    box = Box(Terminal.START, Pose(Vector3(8, 0, 0), tangent, width), Dimensions(2, 2, 6))
    direction = steer(straight, 0.5, box, 0.6, 0.5)
    if direction is None:
        raise AssertionError("Expected a supported turn to a hardware face.")
    normal = box.axes[direction.face]
    assert direction.angle_rad > 0
    assert dot(direction.frame.tangent, direction.frame.width) == pytest.approx(0)
    displacement = direction.frame.tangent.translated(tangent, -1)
    assert dot(displacement, normal) * direction.sign * 5 == pytest.approx(
        direction.displacement_mm
    )
