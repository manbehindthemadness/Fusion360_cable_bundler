"""
Choose the smallest fixed-angle bend shift for a witnessed straight versus box.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from cable_bundler.routing.geometry import Vector3, cross, dot
from experiments.experiment_ribbon_bend_reduction.closure import affine_projection
from experiments.experiment_ribbon_fold_route.contact_bounds import Cell, Span, projection
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, PlacedPiece, Straight
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_terminal_hardware.model import Box

from .envelopes import axes
from .planar_minimum import Halfspace, MovementBound, Translation, minimum, score


@dataclass(frozen=True)
class StraightProtection:
    """
    Preserve one certified-reference straight's conservative separation from a second box.
    """

    prior_piece: int
    reference: PlacedPiece
    box: Box


@dataclass(frozen=True)
class FeatureFocus:
    """
    Minimize movement of the offending run while limiting the other bends.
    """

    maximum_bend_mm: float
    protection: StraightProtection | None = None
    retained_side: str | None = None


@dataclass(frozen=True)
class Shift:
    """
    Carry one enclosure solution for independent whole-route certification.
    """

    maximum_mm: float
    lengths: tuple[float, ...]
    separation: str
    local_mm: float


def _kernel(rows: list[list[float]], size: int) -> tuple[list[float], ...]:
    """
    Project each coordinate basis vector into closure and choose orthogonal directions.
    """
    basis: list[list[float]] = []
    for axis in range(size):
        constraints = rows + basis
        projected = affine_projection(
            constraints, [0.0] * len(constraints), [float(i == axis) for i in range(size)]
        )
        if projected is None:
            raise ArithmeticError("Homogeneous closure must admit the origin")
        length = math.sqrt(math.fsum(value**2 for value in projected))
        if length > 1e-10:
            basis.append([value / length for value in projected])
    return tuple(basis)


def _project_caps(
    straight: PlacedPiece, axis: Vector3, width: float, half: float
) -> tuple[Span, Span]:
    """
    Enclose both complete cross-sections of one straight on the shared axis.
    """
    across, height = Span(-width, width), Span(-half, half)
    return (
        projection(straight, Cell(0, Span(0, 0), across, height), axis),
        projection(straight, Cell(0, Span(1, 1), across, height), axis),
    )


def _directions(straight: PlacedPiece, box: Box) -> tuple[Vector3, ...]:
    """
    Use the standard finite-box separating directions in a stable frame.
    """
    pose = straight.pose
    return axes((pose.tangent, pose.width, cross(pose.tangent, pose.width)), box.axes)


def _side(
    intervals: tuple[Span, Span],
    offsets: tuple[Translation, ...],
    axis: Vector3,
    sign: int,
    required: float,
) -> tuple[Halfspace, ...]:
    """
    Constrain both cap enclosures to the same side of one finite-box projection.
    """
    return tuple(
        (
            sign * dot(shift_x, axis),
            sign * dot(shift_y, axis),
            required - (interval.low if sign > 0 else -interval.high),
        )
        for (shift_x, shift_y), interval in zip(offsets, intervals)
    )


def _protected_side(
    original: PlacedPiece,
    reference: PlacedPiece,
    box: Box,
    offsets: tuple[Translation, ...],
    width: float,
    half: float,
    margin: float,
) -> tuple[Halfspace, ...] | None:
    """
    Select an already satisfied separator from the verified route, without trying new geometry.
    """
    corners = box.corners()
    best: tuple[float, tuple[Halfspace, ...]] | None = None
    for axis in _directions(original, box):
        reference_spans = _project_caps(reference, axis, width, half)
        for sign in (-1, 1):
            required = max(sign * dot(corner, axis) for corner in corners) + margin
            gap = min(span.low if sign > 0 else -span.high for span in reference_spans) - required
            if gap >= -1e-9 and (best is None or gap > best[0]):
                best = (
                    gap,
                    _side(
                        _project_caps(original, axis, width, half), offsets, axis, sign, required
                    ),
                )
    return best[1] if best is not None else None


def shifts(
    original: FoldRoute,
    model: Model,
    ordinal: int,
    box: Box,
    clearance_mm: float,
    checkpoint: Callable[[], None],
    *,
    focus: FeatureFocus | None = None,
    maximum_lines: int = 61,
) -> tuple[tuple[Shift, ...], int, int]:
    """
    Solve the two free cap-preserving lengths against the finite box SAT axes.

    The straight's rectangular enclosure is conservative for the lobed
    material. Minimize max rigid-bend displacement within each separating
    halfspace pair; the absent-slot case is included. Other pieces and the
    actual material require a fresh audit. No physical global minimum is
    implied when an enclosure is conservative or an audited optimum fails.
    Feature focus instead minimizes displacement at the two ends of the
    witnessed run, with an independently supplied whole-route bend bound.
    When protecting a second straight, keep one satisfied reference separator
    active simultaneously with the original side. Unsupported protection
    returns no move; callers retain their previously verified route.
    """
    if not 0 <= ordinal < len(original.pieces) or clearance_mm < 0 or maximum_lines < 0:
        raise ValueError("Use a witnessed piece and nonnegative clearance")
    straight = original.pieces[ordinal]
    if not isinstance(straight.geometry, Straight):
        raise ValueError("Use a witnessed straight")
    target = model.source.targets
    if original.targets != target:
        raise ValueError("Use the unchanged ordered targets")
    diameter = target.diameter_mm
    count = len(model.topology.folds) + 1
    if (
        not 2 <= count <= 7
        or tuple(
            piece.geometry for piece in original.pieces if not isinstance(piece.geometry, Straight)
        )
        != model.topology.folds
    ):
        raise ValueError("Keep the original bounded bend sequence")
    lengths = [0.0] * count
    slot = 0
    for index, piece in enumerate(original.pieces):
        if index == ordinal:
            slot = sum(not isinstance(p.geometry, Straight) for p in original.pieces[:index])
        if isinstance(piece.geometry, Straight):
            lengths[sum(not isinstance(p.geometry, Straight) for p in original.pieces[:index])] = (
                piece.geometry.material_length_mm / diameter
            )
    columns, rhs = model.straight_equations()
    if any(
        abs(math.fsum(a * b for a, b in zip(row, lengths)) - value) > 1e-9
        for row, value in zip(zip(*columns), rhs)
    ):
        raise ValueError("The original lengths must close at the exact fixed frame")
    null = _kernel([list(row) for row in zip(*columns)], count)
    if len(null) != 2:
        raise ValueError("This diagnostic requires exactly two free straight coordinates")
    first, second = null
    coefficients = [(first[i], second[i], -value) for i, value in enumerate(lengths)]

    def displacement(stop: int, basis: list[float]) -> Vector3:
        """
        Sum the physical translation from preceding straight slots.
        """
        vector = Vector3(0, 0, 0)
        for direction, amount in zip(columns[:stop], basis[:stop]):
            vector = vector.translated(Vector3(*direction), amount * diameter)
        return vector

    movements: tuple[Translation, ...] = tuple(
        (displacement(i, first), displacement(i, second)) for i in range(1, count)
    )
    offsets = tuple((displacement(i, first), displacement(i, second)) for i in (slot, slot + 1))
    objective = offsets if focus is not None else movements
    movement_bound = MovementBound(movements, focus.maximum_bend_mm) if focus else None
    travel = (math.fsum(first), math.fsum(second))
    half = diameter / 2
    protected_rows: tuple[Halfspace, ...] = ()
    if focus is not None and focus.protection is not None:
        protection = focus.protection
        if not 0 <= protection.prior_piece < len(original.pieces):
            raise ValueError("Use a valid original straight for the second connector")
        earlier = original.pieces[protection.prior_piece]
        if not isinstance(earlier.geometry, Straight) or not isinstance(
            protection.reference.geometry, Straight
        ):
            raise ValueError("The protected slot must be a straight in both routes")
        protected_slot = sum(
            not isinstance(piece.geometry, Straight)
            for piece in original.pieces[: protection.prior_piece]
        )
        protected_offsets = tuple(
            (displacement(i, first), displacement(i, second))
            for i in (protected_slot, protected_slot + 1)
        )
        rows = _protected_side(
            earlier,
            protection.reference,
            protection.box,
            protected_offsets,
            original.half_width_mm,
            half,
            clearance_mm,
        )
        if rows is None:
            return (), 0, 0
        protected_rows = rows
    choices: list[tuple[str, tuple[Halfspace, ...]]] = [
        ("absent", ((-first[slot], -second[slot], lengths[slot]),))
    ]
    corners = box.corners()
    for number, axis in enumerate(_directions(straight, box)):
        checkpoint()
        intervals = _project_caps(straight, axis, original.half_width_mm, half)
        projected = tuple(dot(corner, axis) for corner in corners)
        for sign in (-1, 1):
            required = max(sign * value for value in projected) + clearance_mm
            rows = _side(intervals, offsets, axis, sign, required)
            choices.append((f"axis {number + 1}, side {sign:+d}", rows))
    if focus is not None and focus.retained_side is not None:
        choices = [choice for choice in choices if choice[0] == focus.retained_side]
    results = []
    lines = 0
    for description, rows in choices:
        checkpoint()
        active_rows = tuple(coefficients) + rows + protected_rows
        if lines + sum(row[2] > 0 for row in active_rows) > maximum_lines:
            break
        point, checked = minimum(
            active_rows,
            objective,
            travel,
            checkpoint,
            movement_bound=movement_bound,
        )
        lines += checked
        if point is None:
            continue
        values = tuple(
            value + a * point[0] + b * point[1] for value, a, b in zip(lengths, first, second)
        )
        if min(values) < -1e-9:
            continue
        results.append(
            Shift(
                score(point, movements),
                tuple(max(0, v) for v in values),
                description,
                score(point, offsets),
            )
        )
    ordered = sorted(
        results,
        key=lambda choice: (
            choice.local_mm if focus else choice.maximum_mm,
            math.fsum(choice.lengths),
        ),
    )
    return tuple(ordered), len(choices), lines
