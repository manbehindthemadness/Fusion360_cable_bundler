"""
Refine a fixed-angle route without discarding its verified incumbent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, PlacedPiece, Straight
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_terminal_hardware.check import Witness
from experiments.experiment_ribbon_terminal_hardware.model import Box

from .clearance_commitment import Assessment, Gate
from .frame_reachability import route
from .minimum_displacement import FeatureFocus, Shift, StraightProtection, shifts


@dataclass(frozen=True)
class VerifiedShift:
    """
    Keep the already audited route and the objective values from its allocation.
    """

    choice: Shift
    route: FoldRoute
    assessment: Assessment

    def __post_init__(self) -> None:
        """
        Refuse an unqualified starting route.
        """
        if not self.assessment.clear or not ordered_mating_caps(
            self.route.pieces, self.route.targets
        ):
            raise ValueError("Feature refinement requires a verified incumbent")


@dataclass(frozen=True)
class Refinement:
    """
    Distinguish a verified improvement from retention of the original certificate.
    """

    selected: VerifiedShift
    improved: bool
    certificates: tuple[str, ...]
    sides: int
    lines: int
    options: int
    retained_other_connector: bool


def _slot(pieces: tuple[PlacedPiece, ...], ordinal: int) -> int:
    """
    Count preceding ordered folds, independent of any disappearing straight run.
    """
    return sum(not isinstance(piece.geometry, Straight) for piece in pieces[:ordinal])


def _straight_at(route_: FoldRoute, slot: int) -> tuple[int, PlacedPiece] | None:
    """
    Resolve the same logical straight slot on an immutable route.
    """
    for index, piece in enumerate(route_.pieces):
        if isinstance(piece.geometry, Straight) and _slot(route_.pieces, index) == slot:
            return index, piece
    return None


def _protect(
    original: FoldRoute,
    candidate: FoldRoute,
    incumbent: FoldRoute,
    witness: Witness,
    first_box: Box,
    gate: Gate,
) -> StraightProtection | None:
    """
    Bind the hit straight on the opposite connector to its verified incumbent peer.
    """
    if witness.terminal == first_box.terminal.value or not isinstance(
        candidate.pieces[witness.piece].geometry, Straight
    ):
        return None
    logical = _slot(candidate.pieces, witness.piece)
    prior = _straight_at(original, logical)
    reference = _straight_at(incumbent, logical)
    if prior is None or reference is None:
        return None
    box = next(item for item in gate.hardware.boxes if item.terminal.value == witness.terminal)
    return StraightProtection(prior[0], reference[1], box)


def refine(
    original: FoldRoute,
    model: Model,
    ordinal: int,
    box: Box,
    incumbent: VerifiedShift,
    gate: Gate,
    checkpoint: Callable[[], None],
) -> Refinement:
    """
    Improve the local shift or retain the exact already checked route.

    On a witnessed hit at the other connector, try one concurrent exclusion
    using that run's verified reference separator and the trial's original
    separating side. No re-audit of the incumbent or enlarged work pool.
    """
    if incumbent.route.targets != original.targets:
        raise ValueError("Use the same ordered targets in the incumbent and source")
    bound = incumbent.choice.maximum_mm
    pending, sides, lines = shifts(
        original, model, ordinal, box, 0.01, checkpoint, focus=FeatureFocus(bound)
    )
    certificates = []
    selected = incumbent
    options = len(pending)
    coupled = False
    attempted: set[tuple[float, ...]] = set()
    while pending and len(certificates) < 4:
        checkpoint()
        choice, pending = pending[0], pending[1:]
        if (
            choice.local_mm >= selected.choice.local_mm - 1e-9
            or choice.lengths in attempted
            or choice.maximum_mm > bound + 1e-9
        ):
            continue
        attempted.add(choice.lengths)
        candidate = route(model, choice.lengths)
        if not ordered_mating_caps(candidate.pieces, original.targets):
            certificates.append("cap_miss")
            continue
        assessment = gate.check(candidate, checkpoint)
        certificates.append(assessment.reason)
        if assessment.clear:
            selected = VerifiedShift(choice, candidate, assessment)
            break
        hardware = assessment.hardware
        witness = hardware.witness if hardware is not None else None
        if coupled or witness is None or lines >= 61 or len(certificates) >= 4:
            continue
        protection = _protect(original, candidate, incumbent.route, witness, box, gate)
        if protection is None:
            continue
        coupled = True
        extra, added_sides, added_lines = shifts(
            original,
            model,
            ordinal,
            box,
            0.01,
            checkpoint,
            focus=FeatureFocus(bound, protection, choice.separation),
            maximum_lines=61 - lines,
        )
        sides += added_sides
        lines += added_lines
        options += len(extra)
        pending = tuple(sorted((*extra, *pending), key=lambda item: item.local_mm))
    return Refinement(
        selected, selected is not incumbent, tuple(certificates), sides, lines, options, coupled
    )
