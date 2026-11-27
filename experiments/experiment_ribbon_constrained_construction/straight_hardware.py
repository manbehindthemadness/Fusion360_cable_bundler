"""
Reallocate straight lengths around a witnessed connector intrusion.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from cable_bundler.routing.geometry import dot
from experiments.experiment_ribbon_fold_route.contact_bounds import Cell, Span, projection
from experiments.experiment_ribbon_fold_route.geometry import PlacedPiece, Pose, Straight
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_terminal_hardware.model import Box

from .linear import Problem, Row, minimize
from .support import Support, outside_box


@dataclass(frozen=True)
class Reallocation:
    """
    Hold only length vectors satisfying closure and a declared hardware exclusion.

    Empty results from these sufficient separations cannot rule out every physical
    routing alternative. A returned point still needs complete independent audits.
    """

    options: tuple[tuple[float, ...], ...]
    vertices: int
    dispositions: tuple[tuple[str, str], ...]


def alternatives(
    model: Model,
    slot: int,
    box: Box,
    checkpoint: Callable[[], None],
    *,
    maximum_vertices: int = 128,
) -> Reallocation:
    """
    Solve for an absent straight or one whole-prism separation along a box axis.

    Straight cap translations are affine in preceding lengths at fixed bends.
    Requiring both prism caps on the same outside side is sufficient along that
    axis. The cap inequalities guide the solve; the final native and material
    proof contracts do not change. Try only the three actual hardware axes.
    """
    source = model.source
    count = len(model.topology.folds) + 1
    if type(slot) is not int or not 0 <= slot < count:
        raise ValueError("Use a logical straight slot in the fixed bend sequence")
    if type(maximum_vertices) is not int or maximum_vertices < 1:
        raise ValueError("Use a positive finite shared vertex allowance")
    target = source.targets
    folds = model.pieces((0.0,) * model.size)
    end = (
        folds[-1].end_pose()
        if folds
        else Pose(target.start, target.start_tangent, target.start_width)
    )
    poses = tuple(piece.pose for piece in folds) + (end,)
    slab = PlacedPiece(poses[slot], Straight(1), "Untranslated straight cap")
    half = target.diameter_mm / 2
    cell = Cell(0, Span(0, 0), Span(-source.half_width_mm, source.half_width_mm), Span(-half, half))
    columns, rhs = model.straight_equations()
    equalities = tuple(
        Row(f"closure {axis}", coefficients, value)
        for axis, coefficients, value in zip("xyz", zip(*columns), rhs)
    )
    absent = Row("zero straight length", tuple(float(i == slot) for i in range(count)), 0.0)
    problems: list[tuple[str, Problem]] = [
        ("absent", Problem((1.0,) * count, equalities + (absent,), ()))
    ]
    for index, axis in enumerate(box.axes):
        checkpoint()
        bound = projection(slab, cell, axis)
        translations = tuple(dot(pose.tangent, axis) * target.diameter_mm for pose in poses)
        before = tuple(value if i < slot else 0.0 for i, value in enumerate(translations))
        after = tuple(value if i <= slot else 0.0 for i, value in enumerate(translations))
        first, last = (
            outside_box(Support(bound.low, bound.high, shift, axis), box)
            for shift in (before, after)
        )
        for side in range(2):
            problems.append(
                (
                    f"box axis {index + 1} side {side + 1}",
                    Problem((1.0,) * count, equalities, (first[side], last[side])),
                )
            )
    checked = 0
    results: set[tuple[float, ...]] = set()
    dispositions = []
    for name, problem in problems:
        checkpoint()
        if checked >= maximum_vertices:
            dispositions.append((name, "unattempted_vertex_limit"))
            continue
        result = minimize(problem, checkpoint, maximum_vertices=maximum_vertices - checked)
        checked += result.vertices_checked
        dispositions.append((name, result.status))
        if result.values is not None:
            results.add(result.values)
    options = tuple(sorted(results, key=lambda values: (math.fsum(values), values)))
    return Reallocation(options, checked, tuple(dispositions))
