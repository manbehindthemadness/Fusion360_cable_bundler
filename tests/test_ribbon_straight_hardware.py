"""
Check whole-run clearance reallocation for fixed caps and folds.
"""

import math

from cable_bundler.routing.geometry import Vector3
from experiments.experiment_ribbon_constrained_construction.frame_reachability import route
from experiments.experiment_ribbon_constrained_construction.straight_hardware import alternatives
from experiments.experiment_ribbon_fold_route.geometry import Pose, Straight
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_fold_route.primitives import fold
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_joint_route.frames import Topology
from experiments.experiment_ribbon_terminal_hardware.model import Box, Dimensions, Terminal
from tests.test_ribbon_aesthetic import _route
from tests.test_ribbon_waypoint_kinematics import checkpoint


def test_moves_a_whole_vertical_run_outside_the_box_at_fixed_caps() -> None:
    """
    Two parallel end slots can trade travel to translate the middle run sideways.
    """
    up, down = fold(4, 1.2, math.pi / 2, 0, 0), fold(4, 1.2, -math.pi / 2, 0, 0)
    original = _route((Straight(5), up, Straight(6), down, Straight(5)))
    topology = Topology("parallel end slots", (up, down), None)
    model = Model(Boundary(original.targets, 4), topology)
    box = Box(
        Terminal.START,
        Pose(Vector3(10, 0, 6), Vector3(1, 0, 0), Vector3(0, 1, 0)),
        Dimensions(2, 2, 2),
    )
    proposal = alternatives(model, 1, box, checkpoint)
    assert len(proposal.options) >= 2
    assert proposal.vertices <= 128
    for lengths in proposal.options:
        candidate = route(model, lengths)
        assert ordered_mating_caps(candidate.pieces, original.targets)
        x = lengths[0] + 4
        assert x + 0.5 <= 8.000000001 or x - 0.5 >= 9.999999999
