"""
Derive a negative-only straight-length bound before committing a bend sequence.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

from cable_bundler.routing.geometry import Vector3
from devtools.ribbon_analysis.contracts import Targets
from experiments.experiment_ribbon_fold_route.contact_affine_witness import AffineWitnesses
from experiments.experiment_ribbon_fold_route.contact_bounds import Cell, Span
from experiments.experiment_ribbon_fold_route.contact_inverse import occupied_coordinates
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, PlacedPiece, Pose, Straight


@dataclass(frozen=True)
class ExitLimit:
    """
    Locate a verified interior overlap by its distance along one fixed exit ray.

    Lengths strictly beyond the witness include the overlap. This is an upper
    bound, not the first collision distance or clearance for shorter runs.
    """

    witness_distance_mm: float
    prior_piece: int
    point: Vector3


@dataclass(frozen=True)
class ExitScreen:
    """
    Account comparisons even when no length bound was obtained.
    """

    comparisons: int
    limit: ExitLimit | None


def screen_exit(
    prefix: tuple[PlacedPiece, ...],
    exit_pose: Pose,
    required_mm: float,
    targets: Targets,
    *,
    maximum_comparisons: int,
    checkpoint: Callable[[], None],
) -> ExitScreen:
    """
    Screen a mandatory straight extent against earlier straight material.

    Keep the bend pose fixed. The temporary extent is a collision query, not a
    committed piece. A single affine proposal per pair is verified against both
    actual joined profiles. Curved pieces, misses and budget exhaustion provide
    no clearance evidence and leave the placement eligible for ordinary checks.
    """
    if type(maximum_comparisons) is not int or maximum_comparisons < 0:
        raise ValueError("Use a nonnegative exit comparison limit")
    extent = PlacedPiece(exit_pose, Straight(required_mm), "uncommitted exit extent")
    half_width = targets.lines * targets.diameter_mm / 2 + targets.diameter_mm * 0.1
    half_thickness = targets.diameter_mm / 2
    ranges = (Span(0, 1), Span(-half_width, half_width), Span(-half_thickness, half_thickness))
    first, second = Cell(0, *ranges), Cell(1, *ranges)
    comparisons = 0

    for ordinal, earlier in enumerate(prefix):
        checkpoint()
        if comparisons == maximum_comparisons:
            break
        if not isinstance(earlier.geometry, Straight):
            continue
        pair = FoldRoute(targets, (earlier, extent), targets.diameter_mm)
        probe = AffineWitnesses(1)
        probe.bind(pair)

        def occupied(
            index: int, query: Vector3, source: FoldRoute = pair
        ) -> tuple[float, float, float] | None:
            """
            Verify strict interior membership in the unchanged material maps.
            """
            return occupied_coordinates(
                source.pieces[index], query, targets.lines, targets.diameter_mm
            )

        comparisons += 1
        witness = probe.inspect(first, second, occupied, checkpoint)
        if witness is not None:
            _, (along, _, _), point = witness
            distance = math.nextafter(along * required_mm, math.inf)
            if distance < required_mm:
                return ExitScreen(comparisons, ExitLimit(distance, ordinal, point))
    return ExitScreen(comparisons, None)
