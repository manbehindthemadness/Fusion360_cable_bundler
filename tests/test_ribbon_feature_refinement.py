"""
Test simultaneous box clearance and exact retention of an audited incumbent.
"""

from __future__ import annotations

import math

from cable_bundler.routing.geometry import Vector3
from experiments.experiment_ribbon_constrained_construction.clearance_commitment import (
    Assessment,
    Gate,
    Limits,
    Work,
)
from experiments.experiment_ribbon_constrained_construction.feature_refinement import (
    VerifiedShift,
    refine,
)
from experiments.experiment_ribbon_constrained_construction.frame_reachability import route
from experiments.experiment_ribbon_constrained_construction.minimum_displacement import (
    FeatureFocus,
    Shift,
    StraightProtection,
    shifts,
)
from experiments.experiment_ribbon_fold_route.contact import ContactResult
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, Pose, Straight
from experiments.experiment_ribbon_fold_route.primitives import fold
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_joint_route.frames import Topology
from experiments.experiment_ribbon_terminal_hardware.check import Report
from experiments.experiment_ribbon_terminal_hardware.model import (
    Box,
    Dimensions,
    Hardware,
    Terminal,
)
from tests.test_ribbon_aesthetic import _route
from tests.test_ribbon_waypoint_kinematics import checkpoint


def fixture() -> tuple[FoldRoute, Model]:
    """
    Create a fixed-target route with two independent straight allocations.
    """
    up, down = fold(4, 1.2, math.pi / 2, 0, 0), fold(4, 1.2, -math.pi / 2, 0, 0)
    original = _route((Straight(5), up, Straight(5), down, Straight(5), up, Straight(5)))
    return original, Model(
        Boundary(original.targets, 4), Topology("analytical", (up, down, up), None)
    )


def test_second_box_is_enforced_without_reopening_first_box() -> None:
    """
    An S1 move can clear box A and enter B; both constraints push it farther.
    """
    original, model = fixture()
    forward, across = Vector3(1, 0, 0), Vector3(0, 1, 0)
    first = Box(Terminal.START, Pose(Vector3(9.2, 0, 6), forward, across), Dimensions(2, 2, 0.7))
    second = Box(Terminal.END, Pose(Vector3(10.15, 0, 6), forward, across), Dimensions(2, 2, 0.3))
    choices, _, _ = shifts(original, model, 2, first, 0.01, checkpoint)
    single = choices[0]
    single_x = route(model, single.lengths).pieces[2].pose.origin.x
    assert 9.7 < single_x < 10.15
    reference = route(model, (7, 5, 3, 5)).pieces[2]
    protected = StraightProtection(2, reference, second)
    joint, _, _ = shifts(
        original,
        model,
        2,
        first,
        0.01,
        checkpoint,
        focus=FeatureFocus(2, protected, single.separation),
    )
    joint_x = route(model, joint[0].lengths).pieces[2].pose.origin.x
    assert joint_x >= 10.65


def test_no_local_gain_retains_exact_incumbent_without_new_audit() -> None:
    """
    A stub certificate isolates retention; it grants no new geometry credit.
    """
    original, model = fixture()
    hardware = Hardware.create(original.targets, Dimensions.scaled(original.targets))
    audit = Assessment(ContactResult("separated", 0), Report("clear", 0))
    hold = VerifiedShift(Shift(0, (5, 5, 5, 5), "unchanged", 0), original, audit)
    work = Work()
    result = refine(
        original, model, 2, hardware.boxes[0], hold, Gate(hardware, work, Limits()), checkpoint
    )
    assert result.selected is hold and not result.improved
    assert not result.certificates and work.pairs == work.cells == 0
