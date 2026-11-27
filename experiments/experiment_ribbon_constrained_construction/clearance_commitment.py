"""
Require full-material and actual-connector checks before committing a stage combination.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Callable

from experiments.experiment_ribbon_fold_route.contact import (
    ContactResult,
    ProbeOrder,
    inspect_contact,
)
from experiments.experiment_ribbon_fold_route.contact_cap_support import CapPolicy
from experiments.experiment_ribbon_fold_route.contact_flat_probe import FlatProbe
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, Pose
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_terminal_hardware.check import (
    Report,
)
from experiments.experiment_ribbon_terminal_hardware.check import (
    inspect as inspect_hardware,
)
from experiments.experiment_ribbon_terminal_hardware.model import Hardware

from .guide_waypoint import GuideWaypoint
from .waypoint_construction import Construction, StageChoice, combine, stage_choices


@dataclass(frozen=True)
class Limits:
    """
    Freeze one shared planning certificate pool and a complete-combination action ceiling.
    """

    pairs: int = 2048
    cells: int = 512
    combinations: int = 4

    def __post_init__(self) -> None:
        """
        Reject missing, boolean or unbounded work allowances.
        """
        if any(type(v) is not int or v <= 0 for v in (self.pairs, self.cells, self.combinations)):
            raise ValueError("Planning clearance needs positive finite integer limits")


@dataclass(frozen=True)
class Assessment:
    """
    Distinguish demonstrated blockage, certified named checks and unresolved measurement.
    """

    contact: ContactResult | None = None
    hardware: Report | None = None
    reason: str = ""

    @property
    def clear(self) -> bool:
        """
        Require both named certificates; missing or unresolved evidence never qualifies.
        """
        return (
            self.contact is not None
            and self.contact.status == "separated"
            and self.hardware is not None
            and self.hardware.status == "clear"
        )


DEFAULT_LIMITS = Limits()


@dataclass
class Work:
    """
    Keep uncommitted inspection geometry separate from a fully checked planning choice.
    """

    status: str = "unattempted"
    pairs: int = 0
    cells: int = 0
    combinations: int = 0
    stage_checks: int = 0
    supports: int = 0
    candidate: Construction | None = None
    inspection: Construction | None = None


class Gate:
    """
    Charge every stage and complete-route check to the same finite planning pools.

    Stage memoization belongs only to this immutable inventory and exact allocated
    proposal. It is not a root-wide or saved-layout failure catalogue. Both real
    terminal proxies remain authoritative; no hardware is invented at the guide.
    """

    def __init__(self, hardware: Hardware, work: Work, limits: Limits) -> None:
        """
        Bind fixed hardware and caller-owned counters without geometry evaluation.
        """
        self.hardware, self.work, self.limits = hardware, work, limits
        self._stages: dict[tuple[int, tuple[int, int]], tuple[StageChoice, Assessment]] = {}

    def check(self, route: FoldRoute, checkpoint: Callable[[], None]) -> Assessment:
        """
        Check actual occupied material and both global proxies before permitting commitment.

        For a partial placed stage, global targets are used only for hardware
        attachment classification. The actual pose must match a real mating face
        to receive its cap-side exemption; the guide receives none. Geometry,
        dimensions and material coordinates stay unchanged.
        """
        checkpoint()
        target = self.hardware.targets
        if route.targets.lines != target.lines or route.targets.diameter_mm != target.diameter_mm:
            raise ValueError("Placed stage must retain the original material profile")
        if self.work.pairs >= self.limits.pairs:
            return Assessment(reason="planning_pair_pool_exhausted")
        contact = inspect_contact(
            route,
            maximum_pairs=self.limits.pairs - self.work.pairs,
            checkpoint=checkpoint,
            cap_policy=CapPolicy.ANALYTIC_SUPPORT,
            witness_probe=FlatProbe(),
            probe_order=ProbeOrder.MATERIAL_CELLS,
        )
        self.work.pairs += contact.pairs_checked
        if contact.status != "separated":
            return Assessment(contact=contact, reason="self_contact_" + contact.status)
        if self.work.cells >= self.limits.cells:
            return Assessment(contact=contact, reason="planning_cell_pool_exhausted")
        placed = FoldRoute(target, route.pieces, route.radius_mm)
        hardware = inspect_hardware(
            placed,
            self.hardware,
            maximum_cells=self.limits.cells - self.work.cells,
            checkpoint=checkpoint,
        )
        self.work.cells += hardware.cells_checked
        return Assessment(
            contact,
            hardware,
            "clear" if hardware.status == "clear" else "hardware_" + hardware.status,
        )

    def stage(
        self, index: int, choice: StageChoice, checkpoint: Callable[[], None]
    ) -> tuple[Assessment, bool]:
        """
        Certify an exact allocated stage once; decline identity reuse with different geometry.
        """
        key = (index, choice.roots)
        if key in self._stages:
            original, report = self._stages[key]
            if original is not choice:
                raise RuntimeError("Planning stage cache identity changed")
            return report, False
        report = self.check(choice.chain, checkpoint)
        self._stages[key] = (choice, report)
        self.work.stage_checks += 1
        return report, True


def run(
    boundary: Boundary,
    orientation: Pose,
    guide: GuideWaypoint,
    hardware: Hardware,
    work: Work,
    checkpoint: Callable[[], None],
    record: Callable[[dict[str, Any]], None],
    *,
    limits: Limits = DEFAULT_LIMITS,
) -> None:
    """
    Isolate clearance-at-commitment order while leaving waypoint policy and bend angles fixed.

    At most eight allocated algebraic branches form sixteen possible stage pairs.
    Known failed allocated stages are ineligible. At most four complete pairs
    receive combined fitting and clearance checks, all sharing the same pair/cell
    pools. A candidate is exposed only after every named planning check passes.
    Conservative or unresolved stage rejection is not a proof that its entire
    bend root, alternative length allocations or the layout are infeasible.
    This implements selection enforcement, not continuous clearance-guided motion.
    """
    if work.status != "unattempted":
        raise RuntimeError("Planning commitment work cannot be replayed or renewed")
    if hardware.targets != boundary.targets:
        raise ValueError("Planning requires the original fixed connector targets")
    work.status = "running"
    inventory = tuple(stage_choices(boundary, orientation, guide, checkpoint, record))
    frames = (inventory[0][0], inventory[1][0])
    groups = (inventory[0][1], inventory[1][1])
    branches = sum(len(group) for group in groups)
    work.supports = sum(c.projection.supports_checked for group in groups for c in group)
    gate = Gate(hardware, work, limits)
    pairs = sorted(
        product(*(tuple(c for c in group if c.closed) for group in groups)),
        key=lambda option: (
            sum(c.chain.material_length_mm for c in option),
            option[0].roots,
            option[1].roots,
        ),
    )
    for pair in pairs:
        checkpoint()
        eligible = True
        for index, choice in enumerate(pair):
            report, fresh = gate.stage(index, choice, checkpoint)
            if fresh:
                record(
                    {
                        "decision": "stage_checked",
                        "stage": index,
                        "choice": choice,
                        "assessment": report,
                    }
                )
            if not report.clear:
                eligible = False
                break
        if not eligible:
            if work.pairs >= limits.pairs or work.cells >= limits.cells:
                work.status = "planning_measurement_pool_exhausted"
                break
            continue
        if work.combinations == limits.combinations:
            work.status = "combination_action_limit"
            break
        work.combinations += 1
        current = combine(boundary, guide, frames, pair, branches, work.supports, checkpoint)
        work.supports = current.supports
        work.inspection = current
        report = (
            gate.check(current.fitted.diagnostic_route, checkpoint)
            if current.fitted.closed_for_audit
            else Assessment(reason="combined_positional_rejection")
        )
        record({"decision": "combination_checked", "construction": current, "assessment": report})
        if report.clear:
            work.candidate, work.status = current, "ready_for_independent_audit"
            record(
                {"decision": "planning_committed", "construction": current, "assessment": report}
            )
            return
    else:
        work.status = "no_clearance_qualified_combination"
    if work.inspection is None:
        selected = tuple(
            min(
                group,
                key=lambda c: (
                    not c.closed,
                    c.projection.squared_gap,
                    c.chain.material_length_mm,
                    c.roots,
                ),
            )
            for group in groups
        )
        current = combine(
            boundary, guide, frames, (selected[0], selected[1]), branches, work.supports, checkpoint
        )
        work.inspection, work.supports = current, current.supports
        record({"decision": "uncommitted_inspection_only", "construction": current})
