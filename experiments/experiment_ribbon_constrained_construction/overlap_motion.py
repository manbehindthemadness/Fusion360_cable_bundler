"""
Guide uncommitted joint geometry from overlapping bounds toward material separation.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Callable

from experiments.experiment_ribbon_terminal_hardware.active_projection import (
    UnfinishedProjection,
    active_step,
)
from experiments.experiment_ribbon_terminal_hardware.joint_derivatives import jacobian

from .clearance_motion import ClearanceMotion
from .clearance_planes import Guidance, select


class OverlapMotion(ClearanceMotion):
    """
    Restore half of current conservative overlap without a competing shortening objective.

    Selected inequalities remain fixed through the inherited nonlinear restoration.
    A negative target is an intermediate numerical goal, not a permitted output gap.
    No direction or restored result is physically certified by this strategy.
    """

    def direction(
        self, values: tuple[float, ...], checkpoint: Callable[[], None]
    ) -> tuple[float, ...] | None:
        """
        Couple cap equations and overlap targets in one bounded least-norm projection.
        """
        selection = select(
            self.objective.model, self.hardware, values, checkpoint, policy=Guidance.RESTORE
        )
        self.planes = selection.planes
        self.record(
            {
                "status": "overlap_guidance_selected",
                "represented": selection.represented,
                "unsupported": selection.unsupported,
                "capacity_omitted": selection.capacity_omitted,
                "planes": [
                    {
                        "name": p.name,
                        "gap_mm": p.gap_mm(values),
                        "target_mm": p.minimum_mm,
                        "axis": asdict(p.axis),
                    }
                    for p in self.planes
                ],
            }
        )
        if not self.planes:
            return None
        terms = self.constraints(values)
        rows = jacobian(
            self.objective.model, values, self.constraints, len(terms), frozenset(), checkpoint
        )
        self.record(
            {
                "status": "joint_linearization",
                "values": values,
                "rows": rows,
                "terms": terms,
                "bounds": [
                    self.objective.model.bounds(i)
                    if i not in self.objective.model.straight_indices
                    else (0.0, None)
                    for i in range(len(values))
                ],
            }
        )
        unfinished = UnfinishedProjection()
        delta = active_step(
            self.objective.model, values, rows, terms, checkpoint, unfinished=unfinished
        )
        self.record(
            {
                "status": "overlap_projection_completed"
                if delta is not None
                else "overlap_projection_declined",
                "unfinished": asdict(unfinished),
                "delta": delta,
            }
        )
        return delta
