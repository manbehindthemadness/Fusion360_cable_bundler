"""
Keep infeasible planning iterates separate from independently checked ribbon output.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from experiments.experiment_ribbon_contraction.runner import snapshot
from experiments.experiment_ribbon_fold_relaxation.steps import advance, step_limit
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps

from .clearance_planes import Guidance, select
from .overlap_motion import OverlapMotion


@dataclass
class Work:
    """
    Debit finite planning work while exposing no unqualified state as a candidate.
    """

    status: str = "unattempted"
    actions: int = 0
    corrections: int = 0
    proposals: int = 0
    selections: int = 0
    progressed: int = 0
    values: tuple[float, ...] | None = None
    candidate: FoldRoute | None = None

    def correction(self) -> None:
        """
        Debit a correction before work without renewing its shared twenty-four allowance.
        """
        if self.corrections >= 24:
            raise RuntimeError("Planning correction pool exhausted")
        self.corrections += 1


def deficit(motion: OverlapMotion, values: tuple[float, ...]) -> float:
    """
    Measure worst selected envelope overlap, never infer physical penetration from it.
    """
    return max((max(0.0, -p.gap_mm(values)) for p in motion.planes), default=0.0)


def run(
    motion: OverlapMotion,
    work: Work,
    certify: Callable[[FoldRoute], bool],
    checkpoint: Callable[[], None],
    record: Callable[[dict[str, Any]], None],
) -> None:
    """
    Test four coupled actions on one complete, possibly intersecting, uncommitted chain.

    Angles, banks and nonnegative travel may change; radius and ordered events do
    not. The experimental waypoint is not imposed here. Only actual ordered-cap
    restoration and improvement of the freshly selected worst bound may update
    numerical state. That state remains unqualified until the caller's full
    certificate succeeds. Omitted and neighboring relations remain audit duties.
    This is local feasibility restoration, not initial route discovery or a
    continuous collision-free motion certificate.
    """
    if work.status != "unattempted":
        raise RuntimeError("Planning restoration cannot be replayed or renewed")
    model = motion.objective.model
    values = model.initial
    initial = model.route(values)
    if initial is None or not ordered_mating_caps(initial.pieces, initial.targets):
        raise ValueError("Planning needs a complete ordered-cap proposal")
    work.values, work.status = values, "running"
    for action in range(4):
        checkpoint()
        if work.selections >= 9:
            work.status = "selection_limit"
            return
        work.actions += 1
        work.selections += 1
        delta = motion.direction(values, checkpoint)
        before = deficit(motion, values)
        if delta is None:
            work.status = "joint_projection_declined"
            return
        step = step_limit(model, values, delta, 1.0)
        for halving in range(2):
            checkpoint()
            if work.corrections >= 24 or work.selections >= 9:
                work.status = "correction_or_selection_limit"
                return
            work.proposals += 1
            proposed = advance(model, values, delta, step * 0.5**halving)
            route = model.route(proposed)
            record(
                {
                    "status": "raw_uncommitted_proposal",
                    "action": action,
                    "halving": halving,
                    "values": proposed,
                    "route": snapshot(route) if route else None,
                }
            )
            closed = motion.restore(
                proposed, checkpoint, min(6, 24 - work.corrections), work.correction
            )
            if closed is None:
                record(
                    {
                        "status": "nonlinear_restoration_declined",
                        "action": action,
                        "halving": halving,
                    }
                )
                continue
            route = model.route(closed)
            if route is None or not ordered_mating_caps(route.pieces, route.targets):
                raise ArithmeticError("Restoration lost the complete ordered-cap chain")
            work.selections += 1
            refreshed = select(model, motion.hardware, closed, checkpoint, policy=Guidance.RESTORE)
            after = max((max(0.0, -p.gap_mm(closed)) for p in refreshed.planes), default=0.0)
            record(
                {
                    "status": "closed_uncommitted_proposal",
                    "action": action,
                    "halving": halving,
                    "values": closed,
                    "route": snapshot(route),
                    "before_worst_bound_overlap_mm": before,
                    "after_worst_bound_overlap_mm": after,
                    "omitted": refreshed.capacity_omitted,
                }
            )
            if after >= before and after > 1e-8:
                continue
            # This tighter guard concerns agreement of conservative support bounds;
            # physical acceptance is exclusively the independent caller certificate.
            if after <= 1e-8 and certify(route):
                work.candidate, work.values, work.status = route, closed, "qualified_named_checks"
                record({"status": "planning_committed", "route": snapshot(route)})
                return
            if after >= before:
                continue
            values, work.values = closed, closed
            work.progressed += 1
            record(
                {
                    "status": "numerical_progress_only",
                    "values": closed,
                    "route": snapshot(route),
                    "physically_qualified": False,
                }
            )
            break
        else:
            work.status = "no_improving_closed_step"
            return
    work.status = "action_limit"
