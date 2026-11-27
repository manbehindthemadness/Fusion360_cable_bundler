"""
Verify waypoint-first bend derivation without archived layouts or native dependencies.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from cable_bundler.routing.geometry import Vector3, difference, magnitude
from experiments.experiment_ribbon_constrained_construction.guide_waypoint import GuideWaypoint
from experiments.experiment_ribbon_constrained_construction.waypoint_construction import (
    construct,
    travel_frame,
)
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from tests.test_ribbon_frame_reachability import checkpoint
from tests.test_ribbon_reduced_joints import _example


def test_waypoint_changes_bend_inventory_without_changing_intermediate_orientation() -> None:
    """
    Moving only the positional guide changes derived angular construction before length allocation.
    """
    joint, orientation, _ = _example()
    original = replace(orientation)
    events: list[dict[str, object]] = []
    guide = GuideWaypoint(Vector3(5, 4, 3))
    first = construct(joint.boundary, orientation, guide, checkpoint, events.append)
    second = construct(
        joint.boundary, orientation, GuideWaypoint(Vector3(5, 4, 5)), checkpoint, lambda event: None
    )
    assert orientation == original
    assert first.model.source.targets == joint.boundary.targets
    assert first.selected[0].chain.targets.end == guide.position
    assert first.selected[1].chain.targets.start == guide.position
    incoming, outgoing = (c.chain.targets for c in first.selected)
    assert incoming.end_tangent == outgoing.start_tangent == orientation.tangent
    assert incoming.end_width == outgoing.start_width == orientation.width
    assert first.model.topology.folds != second.model.topology.folds
    assert 0 < first.branches <= 8 and first.supports <= 260
    assert len(first.model.topology.folds) <= 8
    assert len(events) == first.branches + 2
    for a, b in zip(first.fitted.diagnostic_route.pieces, first.fitted.diagnostic_route.pieces[1:]):
        assert magnitude(difference(a.end_pose().origin, b.pose.origin)) < 1e-10


def test_stage_heading_is_derived_from_displacement_not_reference_origin() -> None:
    """
    A stage chord supplies its direction before any bend branch is frozen.
    """
    joint, _, _ = _example()
    frame = travel_frame(joint.boundary)
    delta = difference(joint.boundary.targets.end, joint.boundary.targets.start)
    assert (
        magnitude(
            difference(
                frame.tangent,
                Vector3(
                    delta.x / magnitude(delta),
                    delta.y / magnitude(delta),
                    delta.z / magnitude(delta),
                ),
            )
        )
        < 1e-10
    )
    bad = Boundary(
        replace(joint.boundary.targets, end=joint.boundary.targets.start), joint.boundary.radius_mm
    )
    with pytest.raises(ValueError, match="Coincident"):
        travel_frame(bad)


def test_external_stop_precedes_inventory_or_projection() -> None:
    """
    Cancellation remains a hard stop rather than an alternative construction attempt.
    """
    joint, orientation, _ = _example()

    def stopped() -> None:
        """
        Model a resource or source cancellation.
        """
        raise TimeoutError("cancelled")

    with pytest.raises(TimeoutError, match="cancelled"):
        construct(
            joint.boundary,
            orientation,
            GuideWaypoint(Vector3(5, 4, 3)),
            stopped,
            lambda event: None,
        )
