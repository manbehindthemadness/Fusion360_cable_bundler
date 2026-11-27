"""
Verify exact boundary selection for the maximum bend movement objective.
"""

import pytest

from cable_bundler.routing.geometry import Vector3
from experiments.experiment_ribbon_constrained_construction.planar_minimum import (
    MovementBound,
    minimum,
)
from tests.test_ribbon_waypoint_kinematics import checkpoint


def test_minimum_occurs_where_two_bend_movements_cross() -> None:
    """
    Move each bend one millimeter rather than moving one bend two.
    """
    zero = Vector3(0, 0, 0)
    motions = ((Vector3(1, 0, 0), zero), (zero, Vector3(0, 1, 0)))
    point, lines = minimum(((1, 1, 2), (1, 0, 0), (0, 1, 0)), motions, (1, 1), checkpoint)
    if point is None:
        raise AssertionError("Expected the two bends to share the motion.")
    assert point == pytest.approx((1, 1))
    assert lines == 1


def test_local_motion_cannot_push_another_bend_beyond_its_bound() -> None:
    """
    Enforce the remote bend limit even when it makes the local objective worse.
    """
    zero = Vector3(0, 0, 0)
    local = ((Vector3(1, 0, 0), zero),)
    remote = MovementBound(((zero, Vector3(0, 1, 0)),), 1.2)
    point, lines = minimum(
        ((1, 1, 2), (1, 0, 0), (0, 1, 0)),
        local,
        (1, 1),
        checkpoint,
        movement_bound=remote,
    )
    assert point == pytest.approx((0.8, 1.2))
    assert lines == 1
