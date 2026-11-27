"""
Minimize the largest rigid translation over a two-coordinate halfspace region.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import combinations
from typing import Callable

from cable_bundler.routing.geometry import Vector3, dot, magnitude

Point = tuple[float, float]
Halfspace = tuple[float, float, float]
Translation = tuple[Vector3, Vector3]
ZERO = Vector3(0, 0, 0)


@dataclass(frozen=True)
class MovementBound:
    """
    Limit every supplied rigid translation to the same physical displacement.
    """

    translations: tuple[Translation, ...]
    maximum_mm: float

    def __post_init__(self) -> None:
        """
        Require a finite nonnegative bound centered at the original route.
        """
        if not self.translations or not math.isfinite(self.maximum_mm) or self.maximum_mm < 0:
            raise ValueError("Use a finite nonnegative movement bound")


def _roots(square: float, linear: float, constant: float) -> tuple[float, ...]:
    """
    Return finite real crossings, preserving the smaller root when possible.
    """
    scale = max(abs(square), abs(linear), abs(constant))
    if scale == 0:
        return ()
    square, linear, constant = square / scale, linear / scale, constant / scale
    if abs(square) <= 1e-14:
        return (-constant / linear,) if abs(linear) > 1e-14 else ()
    discriminant = linear**2 - 4 * square * constant
    if discriminant < -1e-14:
        return ()
    split = -0.5 * (linear + math.copysign(math.sqrt(max(0.0, discriminant)), linear))
    return (split / square, constant / split) if split else (-linear / (2 * square),)


def score(point: Point, translations: tuple[Translation, ...]) -> float:
    """
    Return the maximum Euclidean bend shift in millimeters.
    """
    return max(
        magnitude(ZERO.translated(a, point[0]).translated(b, point[1])) for a, b in translations
    )


def minimum(
    rows: tuple[Halfspace, ...],
    translations: tuple[Translation, ...],
    travel: Point,
    checkpoint: Callable[[], None],
    *,
    movement_bound: MovementBound | None = None,
) -> tuple[Point | None, int]:
    """
    Solve the small numeric model without angle or length sampling.

    The origin is the original route and the norm grows linearly along each
    ray. If zero violates a row, a nearer feasible point lies at a boundary
    of an initially violated row. Clip each such line, then check its
    endpoints, stationary quadratic terms and pairwise quadratic crossings.
    The row tolerance only cushions floating arithmetic; final model checks
    still apply to returned candidates.
    A centered movement bound clips the same lines with quadratic inequalities;
    it contains the origin and therefore adds no new radial arrival boundaries.
    """
    if not translations or not all(math.isfinite(v) for row in rows for v in row):
        raise ValueError("Use finite halfspaces and at least one material translation")
    required = tuple(row for row in rows if row[2] > 0)
    if not required:
        return (0.0, 0.0), 0
    best: tuple[float, float, Point] | None = None
    lines = 0
    for normal_x, normal_y, offset in required:
        checkpoint()
        lines += 1
        length = math.hypot(normal_x, normal_y)
        if length <= 1e-12:
            continue
        along = (-normal_y / length, normal_x / length)
        base = (normal_x / length * offset / length, normal_y / length * offset / length)
        low, high = -math.inf, math.inf
        for ax, ay, bound in rows:
            rate = ax * along[0] + ay * along[1]
            residual = bound - ax * base[0] - ay * base[1]
            if abs(rate) <= 1e-12:
                if residual > 1e-9:
                    low, high = 1, 0
                    break
            elif rate > 0:
                low = max(low, residual / rate)
            else:
                high = min(high, residual / rate)
        if low > high:
            continue
        if movement_bound is not None:
            for first_shift, second_shift in movement_bound.translations:
                start = ZERO.translated(first_shift, base[0]).translated(second_shift, base[1])
                motion = ZERO.translated(first_shift, along[0]).translated(second_shift, along[1])
                square = dot(motion, motion)
                linear = 2 * dot(start, motion)
                residual = dot(start, start) - movement_bound.maximum_mm**2
                if square <= 1e-24:
                    if residual > 1e-9:
                        low, high = 1, 0
                        break
                    continue
                discriminant = linear**2 - 4 * square * residual
                if discriminant < -1e-10:
                    low, high = 1, 0
                    break
                roots = _roots(square, linear, residual)
                if not roots and discriminant < 0:
                    roots = (-linear / (2 * square),)
                if not roots:
                    low, high = 1, 0
                    break
                low, high = max(low, min(roots)), min(high, max(roots))
            if low > high:
                continue
        quadratic = []
        for a, b in translations:
            start = ZERO.translated(a, base[0]).translated(b, base[1])
            motion = ZERO.translated(a, along[0]).translated(b, along[1])
            quadratic.append((dot(motion, motion), 2 * dot(motion, start), dot(start, start)))
        parameters = [low, high, min(high, max(low, 0.0))]
        parameters.extend(-linear / (2 * square) for square, linear, _ in quadratic if square > 0)
        for first, second in combinations(quadratic, 2):
            parameters.extend(_roots(*(a - b for a, b in zip(first, second))))
        for t in parameters:
            if not math.isfinite(t) or not low - 1e-9 <= t <= high + 1e-9:
                continue
            point = (base[0] + t * along[0], base[1] + t * along[1])
            if any(ax * point[0] + ay * point[1] < bound - 1e-8 for ax, ay, bound in rows):
                continue
            if movement_bound is not None and (
                score(point, movement_bound.translations) > movement_bound.maximum_mm + 1e-9
            ):
                continue
            candidate = (
                score(point, translations),
                travel[0] * point[0] + travel[1] * point[1],
                point,
            )
            if best is None or candidate < best:
                best = candidate
    return (best[2] if best is not None else None), lines
