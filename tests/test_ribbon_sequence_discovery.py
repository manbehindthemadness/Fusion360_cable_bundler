"""
Verify unseeded sequence discovery preserves a direct closure under prefix screening.
"""

from __future__ import annotations

import math

from experiments.experiment_ribbon_constrained_construction.sequence_discovery import (
    Discovery,
    discover,
)
from experiments.experiment_ribbon_fold_route.geometry import Straight
from experiments.experiment_ribbon_fold_route.primitives import fold
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from tests.test_ribbon_aesthetic import _route
from tests.test_ribbon_waypoint_kinematics import checkpoint


def test_sequence_discovery_uses_only_fixed_caps_and_dimensions() -> None:
    """
    Recover matching ordered caps and named clearance with either screen policy.
    """
    reference = _route((Straight(5), fold(4, 1.2, -math.pi / 2, 0, 0), Straight(5)))
    boundary = Boundary(reference.targets, 4)
    baseline, early = Discovery(), Discovery()
    discover(boundary, baseline, checkpoint, screen=False)
    discover(boundary, early, checkpoint, screen=True)
    assert baseline.status == early.status == "named_checks_pass"
    route = early.route
    if route is None:
        raise AssertionError("The early-screen arm did not retain a clear route.")
    assert route == baseline.route
    assert early.roots == baseline.roots and early.audits == baseline.audits == 1
    assert early.pruned == baseline.pruned == 0
    assert early.work.pairs - early.early_pairs == baseline.work.pairs
