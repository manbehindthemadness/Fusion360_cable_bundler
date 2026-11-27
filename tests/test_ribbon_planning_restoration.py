"""
Verify overlap guidance and uncommitted planning control flow on analytical material.
"""

from __future__ import annotations

import math
from typing import Any, Callable

import pytest

from experiments.experiment_ribbon_constrained_construction.clearance_motion import ClearanceMotion
from experiments.experiment_ribbon_constrained_construction.clearance_planes import (
    Guidance,
    Selection,
    select,
)
from experiments.experiment_ribbon_constrained_construction.overlap_motion import OverlapMotion
from experiments.experiment_ribbon_constrained_construction.planning_restoration import Work, run
from experiments.experiment_ribbon_constrained_construction.waypoints import Hinges, Objective
from experiments.experiment_ribbon_fold_route.geometry import Straight
from experiments.experiment_ribbon_fold_route.primitives import fold
from experiments.experiment_ribbon_terminal_hardware.model import Dimensions, Hardware
from tests.test_ribbon_aesthetic import _route
from tests.test_ribbon_waypoint_kinematics import checkpoint, objective


def crossing(repeats: int = 2) -> Objective:
    """
    Author two repeated planar loops with coincident occupied material and exact caps.
    """
    pieces = (
        Straight(5),
        fold(1, 1.2, math.pi, 0, 0),
        Straight(2),
        fold(1, 1.2, math.pi, 0, 0),
    ) * repeats + (Straight(5),)
    return Objective(Hinges(_route(pieces)), ())


def motion_for(problem: Objective) -> OverlapMotion:
    """
    Bind declared hardware without running a planning action.
    """
    targets = problem.model.original.targets
    hardware = Hardware.create(targets, Dimensions.scaled(targets))
    return OverlapMotion(problem, hardware, lambda event: None)


def test_restoration_retains_overlaps_that_preservation_cannot_guide() -> None:
    """
    Negative conservative gaps enter numerical targets, never masquerading as separation.
    """
    problem = crossing()
    motion = motion_for(problem)
    values = problem.model.initial
    old = select(problem.model, motion.hardware, values, checkpoint)
    new = select(problem.model, motion.hardware, values, checkpoint, policy=Guidance.RESTORE)
    overlaps = [p for p in new.planes if p.gap_mm(values) < -1e-8]
    assert overlaps and any(p.name in old.unsupported for p in overlaps)
    assert all(p.minimum_mm == pytest.approx(p.gap_mm(values) / 2) for p in overlaps)
    assert all(p.residual(values) > 0 for p in overlaps)
    assert new.represented == len(new.planes) + len(new.capacity_omitted)
    assert not new.unsupported and len(new.planes) <= 13
    roundoff = [p for p in new.planes if -1e-8 <= p.gap_mm(values) < 0]
    assert roundoff
    assert all(p.minimum_mm == p.gap_mm(values) for p in roundoff)


def test_overlap_projection_contains_caps_and_violated_clearance_together(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Observe the shared linear system with a stub kernel, granting no physical coverage.
    """
    problem = crossing()
    motion = motion_for(problem)
    calls: list[tuple[float, ...]] = []

    def project(
        model: Hinges,
        values: tuple[float, ...],
        rows: list[list[float]],
        terms: tuple[float, ...],
        check: Callable[[], None],
        **_kwargs: Any,
    ) -> tuple[float, ...]:
        """
        Confirm real geometry-derived rows reach one projection invocation.
        """
        check()
        assert model is problem.model and len(rows) == len(terms)
        assert len(terms) == 6 + len(motion.planes)
        assert max(abs(t) for t in terms[:6]) < 1e-10
        assert max(terms[6:]) > 0
        calls.append(terms)
        return (0.0,) * len(values)

    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.overlap_motion.active_step", project
    )
    assert motion.direction(problem.model.initial, checkpoint) is not None
    assert len(calls) == 1


def test_eight_hinges_require_explicit_restoration_policy() -> None:
    """
    Extend only the new diagnostic policy while preserving the old six-hinge boundary.
    """
    problem = crossing(4)
    motion = motion_for(problem)
    values = problem.model.initial
    assert len(problem.model.folds) == 8
    with pytest.raises(ValueError, match="hinge count"):
        select(problem.model, motion.hardware, values, checkpoint)
    result = select(problem.model, motion.hardware, values, checkpoint, policy=Guidance.RESTORE)
    assert len(result.planes) == 13 and not result.unsupported


def test_preservation_still_accepts_a_straight_chain() -> None:
    """
    Preserve the historical zero-hinge guidance domain as well as its six-hinge ceiling.
    """
    problem = Objective(Hinges(_route((Straight(5),))), ())
    motion = motion_for(problem)
    result = select(problem.model, motion.hardware, problem.model.initial, checkpoint)
    assert result.represented + len(result.unsupported) == 2


@pytest.mark.parametrize("permit", (False, True))
def test_complete_output_needs_certificate_even_when_guidance_passes(
    monkeypatch: pytest.MonkeyPatch, permit: bool
) -> None:
    """
    Controlled guidance and certificate stubs isolate commitment from numerical eligibility.
    """
    problem = objective()
    motion = motion_for(problem)
    plane = next(
        p
        for p in select(problem.model, motion.hardware, problem.model.initial, checkpoint).planes
        if p.gap_mm(problem.model.initial) >= 0
    )

    def direction(values: tuple[float, ...], check: Callable[[], None]) -> tuple[float, ...]:
        """
        Hold real geometry while controlling planning guidance only.
        """
        check()
        motion.planes = (plane,)
        return (0.0,) * len(values)

    def restored_values(
        self: ClearanceMotion,
        values: tuple[float, ...],
        check: Callable[[], None],
        maximum: int,
        debit: Callable[[], None],
    ) -> tuple[float, ...]:
        """
        Return the already closed analytical chain without granting clearance.
        """
        del self, maximum, debit
        check()
        return values

    monkeypatch.setattr(motion, "direction", direction)
    monkeypatch.setattr(ClearanceMotion, "restore", restored_values)
    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.planning_restoration.select",
        lambda *args, **kwargs: Selection((plane,), 1, (), ()),
    )
    work = Work()
    calls: list[bool] = []

    def certify(route: Any) -> bool:
        """
        Deliberately stub physical evidence and retain the actual fixed targets.
        """
        assert route.targets == problem.model.original.targets
        calls.append(permit)
        return permit

    run(motion, work, certify, checkpoint, lambda event: None)
    assert calls and (work.candidate is not None) is permit
    assert work.progressed == 0 and work.values == problem.model.initial
    assert work.actions == 1 and work.selections <= 3 and work.proposals <= 2


def test_external_stop_is_not_accepted_or_replayed() -> None:
    """
    Preserve unqualified initial state and propagate cancellation without granting another attempt.
    """
    motion = motion_for(objective())
    work = Work()

    def stopped() -> None:
        """
        Model the caller's hard resource stop before any action.
        """
        raise TimeoutError("cancelled")

    with pytest.raises(TimeoutError, match="cancelled"):
        run(motion, work, lambda route: True, stopped, lambda event: None)
    assert work.candidate is None and work.actions == 0
    with pytest.raises(RuntimeError, match="replayed"):
        run(motion, work, lambda route: True, checkpoint, lambda event: None)
