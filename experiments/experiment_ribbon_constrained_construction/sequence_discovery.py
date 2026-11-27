"""
Compare prefix screening during bounded endpoint-only bend-sequence discovery.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Any, Callable

from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, PlacedPiece, Pose, Straight
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_joint_route.frames import Topology, topologies
from experiments.experiment_ribbon_spline_guide.guide import Guide
from experiments.experiment_ribbon_terminal_hardware.check import Report
from experiments.experiment_ribbon_terminal_hardware.model import Dimensions, Hardware

from .clearance_commitment import DEFAULT_LIMITS, Gate, Limits, Work
from .exit_limit import screen_exit
from .linear import Problem, Row, minimize


@dataclass(frozen=True)
class Allocation:
    """
    Retain one shortest checked affine allocation in a fixed rotation family.
    """

    topology: Topology
    lengths: tuple[float, ...]
    length_mm: float


@dataclass
class Discovery:
    """
    Keep attempted geometry and work distinct from the certified selection.
    """

    work: Work = field(default_factory=Work)
    rows: list[dict[str, Any]] = field(default_factory=list)
    roots: int = 0
    vertices: int = 0
    early_pairs: int = 0
    pruned: int = 0
    audits: int = 0
    route: FoldRoute | None = None
    inspection: FoldRoute | None = None
    inspection_reason: str | None = None
    inspection_point: tuple[float, float, float] | None = None
    straight_hardware_hit: tuple[FoldRoute, Report] | None = None
    status: str = "unattempted"


def _allocate(
    boundary: Boundary, topology: Topology, checkpoint: Callable[[], None], outcome: Discovery
) -> Allocation | None:
    """
    Close the two ordered endpoint frames with nonnegative straight travel.
    """
    columns, right = Model(boundary, topology).straight_equations()
    result = minimize(
        Problem(
            (1.0,) * len(columns),
            tuple(
                Row(f"position {axis}", row, value)
                for axis, row, value in zip("xyz", zip(*columns), right)
            ),
            (),
        ),
        checkpoint,
        maximum_vertices=128,
    )
    outcome.vertices += result.vertices_checked
    outcome.rows.append({"root": topology.identifier, "allocation": result.status})
    if result.values is None or result.cost is None:
        return None
    lengths = tuple(value * boundary.targets.diameter_mm for value in result.values)
    total = math.fsum((*lengths, *(fold.material_length_mm for fold in topology.folds)))
    return Allocation(topology, lengths, total)


def _place(
    boundary: Boundary,
    allocation: Allocation,
    outcome: Discovery,
    checkpoint: Callable[[], None],
    *,
    screen: bool,
    limits: Limits,
) -> FoldRoute | None:
    """
    Reject a verified colliding straight extent before placing its downstream pieces.
    """
    targets = boundary.targets
    pose = Pose(targets.start, targets.start_tangent, targets.start_width)
    prefix: list[PlacedPiece] = []
    folds = allocation.topology.folds
    for slot, length in enumerate(allocation.lengths):
        checkpoint()
        if length > 1e-10 * targets.diameter_mm:
            if screen and prefix:
                result = screen_exit(
                    tuple(prefix),
                    pose,
                    length,
                    targets,
                    maximum_comparisons=min(
                        32 - outcome.early_pairs, limits.pairs - outcome.work.pairs
                    ),
                    checkpoint=checkpoint,
                )
                outcome.work.pairs += result.comparisons
                outcome.early_pairs += result.comparisons
                if result.limit is not None and result.limit.witness_distance_mm < length:
                    outcome.pruned += 1
                    if outcome.inspection is None:
                        display_extent = PlacedPiece(pose, Straight(length), "Rejected extent")
                        outcome.inspection = FoldRoute(
                            targets, (*prefix, display_extent), boundary.radius_mm
                        )
                        outcome.inspection_reason = "pruned_prefix_with_query_extent"
                        witness = result.limit.point
                        outcome.inspection_point = (witness.x, witness.y, witness.z)
                    outcome.rows.append(
                        {
                            "root": allocation.topology.identifier,
                            "straight_slot": slot,
                            "required_mm": length,
                            "exit_bound": asdict(result.limit),
                        }
                    )
                    return None
            straight = PlacedPiece(pose, Straight(length), f"Straight {slot}")
            prefix.append(straight)
            pose = straight.end_pose()
        if slot < len(folds):
            bend = PlacedPiece(pose, folds[slot], f"Fold {slot + 1}")
            prefix.append(bend)
            pose = bend.end_pose()
    return FoldRoute(targets, tuple(prefix), boundary.radius_mm) if prefix else None


def discover(
    boundary: Boundary,
    outcome: Discovery,
    checkpoint: Callable[[], None],
    *,
    screen: bool,
    limits: Limits = DEFAULT_LIMITS,
) -> None:
    """
    Compare the same finite analytic rotations with or without early negative checks.

    Direct and factored rotations use both true connector frames. The guide
    provides an orientation reference only. The meeting location and all
    straight lengths are solved; no waypoint, stored route or corrective motion
    enters. A miss never prunes other allocations of the family or proves global
    infeasibility. The complete contact and terminal proxy gates are identical.
    """
    if outcome.status != "unattempted":
        raise RuntimeError("Use a fresh discovery receipt for each arm")
    outcome.status = "running"
    families = topologies(boundary, Guide.create(boundary.targets))
    allocations = []
    for topology in families:
        checkpoint()
        outcome.roots += 1
        allocation = _allocate(boundary, topology, checkpoint, outcome)
        if allocation is not None:
            allocations.append(allocation)
    allocations.sort(key=lambda candidate: (candidate.length_mm, candidate.topology.identifier))
    hardware = Hardware.create(boundary.targets, Dimensions.scaled(boundary.targets))
    gate = Gate(hardware, outcome.work, limits)
    for allocation in allocations[: limits.combinations]:
        checkpoint()
        route = _place(boundary, allocation, outcome, checkpoint, screen=screen, limits=limits)
        if route is None:
            continue
        if not ordered_mating_caps(route.pieces, boundary.targets):
            outcome.rows.append({"root": allocation.topology.identifier, "result": "cap_miss"})
            continue
        outcome.audits += 1
        assessment = gate.check(route, checkpoint)
        outcome.rows.append({"root": allocation.topology.identifier, "result": assessment.reason})
        hardware_report = assessment.hardware
        if outcome.straight_hardware_hit is None and hardware_report is not None:
            witness = hardware_report.witness
            if witness is not None and isinstance(route.pieces[witness.piece].geometry, Straight):
                outcome.straight_hardware_hit = (route, hardware_report)
        if assessment.clear:
            outcome.route = route
            outcome.status = "named_checks_pass"
            return
        if outcome.inspection is None:
            outcome.inspection = route
            outcome.inspection_reason = assessment.reason
            if assessment.contact is not None and assessment.contact.witness is not None:
                witness = assessment.contact.witness.point
                outcome.inspection_point = (witness.x, witness.y, witness.z)
    outcome.status = "unresolved"
