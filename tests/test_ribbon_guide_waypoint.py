"""
Check positional guide separation, exact chain reachability and honest rejection.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from cable_bundler.routing.geometry import Vector3, difference, magnitude
from experiments.experiment_ribbon_constrained_construction.frame_reachability import route
from experiments.experiment_ribbon_constrained_construction.guide_waypoint import (
    GuideWaypoint,
    fit,
    normal_guide,
)
from experiments.experiment_ribbon_contraction.contract import cap_error
from experiments.experiment_ribbon_fold_route.geometry import Pose
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.frames import Topology
from tests.test_ribbon_frame_reachability import checkpoint
from tests.test_ribbon_reduced_joints import _example


def test_normal_guide_is_distinct_and_preserves_orientation_reference() -> None:
    """
    Opposite endpoint heights require the known minimum shift and half-width margin.
    """
    joint, _, _ = _example()
    frame = Pose(Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0))
    targets = replace(joint.boundary.targets, start=Vector3(-5, 0, -2), end=Vector3(5, 0, 2))
    placed = normal_guide(frame, targets, 1.0)
    assert placed.guide.position == Vector3(0, 0, 3)
    assert placed.offset_mm == 3
    assert placed.signed_distances_mm == (-5, -1)
    assert frame.origin == Vector3(0, 0, 0)
    assert frame.tangent == Vector3(1, 0, 0) and frame.width == Vector3(0, 1, 0)
    # An already cleared frame needs no further translation.
    shifted = replace(frame, origin=placed.guide.position)
    assert normal_guide(shifted, targets, 1.0).offset_mm == 0


def test_reachable_guide_lies_on_one_continuous_unchanged_bend_chain() -> None:
    """
    A known material point inside central travel is reached without a pose reset or fold edits.
    """
    joint, frame, _ = _example()
    model = joint.model(frame)
    assert model is not None
    original = route(model, (2.0, 3.0, 4.0, 5.0, 6.0))
    central = original.pieces[4]
    wanted = central.pose.origin.translated(central.pose.tangent, 2)
    result = fit(model, GuideWaypoint(wanted), checkpoint)
    assert result.closed_for_audit
    assert result.waypoint_error_mm < 1e-10 and result.onward_projection_error_mm < 1e-10
    assert magnitude(difference(result.actual_waypoint, wanted)) < 1e-10
    assert cap_error(result.diagnostic_route) < 1e-10
    assert result.diagnostic_route.targets == original.targets
    for before, after in zip(result.diagnostic_route.pieces, result.diagnostic_route.pieces[1:]):
        assert magnitude(difference(before.end_pose().origin, after.pose.origin)) < 1e-10
    folds = tuple(
        p.geometry for p in result.diagnostic_route.pieces if hasattr(p.geometry, "angle_radians")
    )
    assert folds == model.topology.folds


def test_unreachable_guide_is_not_snapped_or_counted_closed() -> None:
    """
    A point outside a fixed group's travel cone remains explicitly rejected.
    """
    joint, frame, _ = _example()
    model = joint.model(frame)
    assert model is not None
    prefix = Model(model.source, Topology("prefix", model.topology.folds[:2], None))
    columns, _ = prefix.straight_equations()
    zero = prefix.endpoint((0.0,) * prefix.size).origin
    wanted = zero
    for column in columns:
        wanted = wanted.translated(Vector3(*column), -100)
    result = fit(model, GuideWaypoint(wanted), checkpoint)
    assert result.waypoint_error_mm > 0.01
    assert not result.closed_for_audit
    assert result.actual_waypoint != wanted
    assert result.first.supports_checked + result.last.supports_checked <= 52


def test_waypoint_cancel_and_nonfinite_input_remain_hard_errors() -> None:
    """
    Refuse invalid authoring and propagate cooperative cancellation before placement work.
    """
    with pytest.raises(ValueError, match="finite"):
        GuideWaypoint(Vector3(float("nan"), 0, 0))
    joint, frame, _ = _example()
    model = joint.model(frame)
    assert model is not None

    def stopped() -> None:
        """
        Model a source or resource stop.
        """
        raise TimeoutError("cancelled")

    with pytest.raises(TimeoutError, match="cancelled"):
        fit(model, GuideWaypoint(frame.origin), stopped)
