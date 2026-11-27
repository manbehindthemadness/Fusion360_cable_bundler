"""
Verify nonnegative projection and intermediate-frame residual sensitivities without saved layouts.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

from experiments.experiment_ribbon_constrained_construction.frame_reachability import (
    Projection,
    Work,
    direction,
    nearest,
    residual_at,
    run,
)
from experiments.experiment_ribbon_reduced_joints.kinematics import moved
from tests.test_ribbon_reduced_joints import _example


def checkpoint() -> None:
    """
    Supply a side-effect-free analytical checkpoint.
    """


@pytest.mark.parametrize("scale", (0.1, 1.0, 10.0))
def test_projection_respects_nonnegative_travel_and_dependent_columns(scale: float) -> None:
    """
    A negative Y target has a known closest cone point despite redundant X directions.
    """
    result = nearest(
        ((1.0, 0.0, 0.0), (2.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
        (scale, -2 * scale, 3 * scale),
        checkpoint,
    )
    assert min(result.values) >= 0
    assert result.residual == pytest.approx((0, 2 * scale, 0), abs=1e-10)
    assert result.squared_gap == pytest.approx(4 * scale**2)
    assert result.supports_checked == 15


def test_exact_frame_sensitivity_matches_finite_weighted_displacement() -> None:
    """
    Reduced motion differentiates real re-factored geometry while retaining terminal orientation.
    """
    joint, frame, _ = _example()
    values = (1.0, 2.0, 3.0, 4.0, 5.0)
    probe = Projection(values, (1.0, -2.0, 3.0), 0)
    descent = direction(joint, frame, probe, checkpoint)
    assert descent is not None
    assert math.fsum(v * v for v in descent.axis) == pytest.approx(1)
    assert 0 < descent.step_radians <= 0.2
    samples = []
    for sign in (-1, 1):
        model = joint.model(moved(frame, descent.axis, sign * 1e-6))
        assert model is not None
        residual = residual_at(model, values)
        samples.append(
            sum(a * b for a, b in zip(probe.residual, (residual.x, residual.y, residual.z)))
        )
    actual = (samples[1] - samples[0]) / 2e-6
    expected = sum(a * b for a, b in zip(descent.axis, descent.gradient))
    assert actual == pytest.approx(expected, rel=1e-6)
    assert actual < 0


def test_already_closed_route_stops_before_frame_trials_without_physical_acceptance() -> None:
    """
    Exact positional feasibility produces an audit candidate, not a clearance pass or extra trials.
    """
    joint, frame, _ = _example()
    work = Work()
    events: list[dict[str, Any]] = []
    run(joint, frame, work, checkpoint, events.append)
    assert work.status == "closed_for_independent_audit"
    assert work.candidate is not None
    assert work.actions == work.proposals == 0
    assert events[0]["physical_acceptance"] == "unattempted"
    with pytest.raises(RuntimeError, match="renewed"):
        run(joint, frame, work, checkpoint, events.append)


def test_external_stop_propagates_before_new_geometry() -> None:
    """
    A resource/cancellation stop cannot become a partial projection or a new proposal.
    """

    def stopped() -> None:
        """
        Model a hard caller cancellation.
        """
        raise TimeoutError("cancelled")

    with pytest.raises(TimeoutError, match="cancelled"):
        nearest(((1.0, 0.0, 0.0),), (1.0, 0.0, 0.0), stopped)
