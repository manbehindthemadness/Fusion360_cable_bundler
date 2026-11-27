"""
Derive bend inventories from positional stages before freezing travel allocation.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import product
from typing import Any, Callable, Iterator

from cable_bundler.routing.geometry import difference, magnitude, unit
from devtools.ribbon_analysis.contracts import Targets
from experiments.experiment_ribbon_feature_insertion.guide_frames import transport
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, Pose
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_joint_route.frames import Topology, rotation_choices

from .frame_reachability import Projection, nearest, route
from .guide_waypoint import GuideWaypoint, WaypointFit, fit


@dataclass(frozen=True)
class StageChoice:
    """
    Preserve one derived branch and its checked nonnegative travel projection.
    """

    roots: tuple[int, int]
    model: Model
    projection: Projection
    chain: FoldRoute

    @property
    def closed(self) -> bool:
        """
        Test the existing analytic mating-proof gate, without physical acceptance.
        """
        return ordered_mating_caps(self.chain.pieces, self.chain.targets)


@dataclass(frozen=True)
class Construction:
    """
    Retain stage frames, selected bend inventories and the actual combined waypoint fit.
    """

    stage_frames: tuple[Pose, Pose]
    selected: tuple[StageChoice, StageChoice]
    model: Model
    fitted: WaypointFit
    branches: int
    supports: int


def travel_frame(boundary: Boundary) -> Pose:
    """
    Derive a stage heading from its positional chord and bisect transported terminal widths.

    The internal frame is an orientation construction choice, not an additional
    waypoint. Opposite transport or opposed widths decline rather than guessing
    a world axis. Unlike a connector, the guide has no imposed outward handle.
    """
    targets = boundary.targets
    delta = difference(targets.end, targets.start)
    if magnitude(delta) <= 1e-10:
        raise ValueError("Coincident stage endpoints do not define a travel direction")
    tangent = unit(delta)
    first = transport(targets.start_width, targets.start_tangent, tangent)
    last = transport(targets.end_width, targets.end_tangent, tangent)
    mean = first.translated(last, 1)
    if magnitude(mean) <= 1e-10:
        raise ValueError("Opposed transported widths leave stage heading construction unresolved")
    return Pose(targets.start.translated(delta, 0.5), tangent, unit(mean))


def stage_choices(
    boundary: Boundary,
    orientation: Pose,
    guide: GuideWaypoint,
    checkpoint: Callable[[], None],
    record: Callable[[dict[str, Any]], None],
) -> Iterator[tuple[Pose, tuple[StageChoice, ...]]]:
    """
    Subdivide at the positional guide and yield each unchanged allocated branch inventory.

    The guide carries position only; the independent intermediate supplies its
    unchanged tangent/width. Each stage derives one chord-directed internal
    frame and at most four algebraic rotation branches. At most eight total
    branches/folds and eight cone projections are permitted. No frame motion,
    saved route, angle grid, radius growth or physical acceptance runs here.
    No branch is committed here. A caller must apply its explicit selection and
    clearance policy; closure-only construction and clearance-gated construction
    share exactly the same factorization and nonnegative projection arithmetic.
    """
    checkpoint()
    targets = Targets.capture(boundary.targets)
    first = Boundary(
        replace(
            targets,
            end=guide.position,
            end_tangent=orientation.tangent,
            end_width=orientation.width,
        ),
        boundary.radius_mm,
    )
    last = Boundary(
        replace(
            targets,
            start=guide.position,
            start_tangent=orientation.tangent,
            start_width=orientation.width,
        ),
        boundary.radius_mm,
    )
    stages = (first, last)
    frames = tuple(travel_frame(stage) for stage in stages)
    inventories: list[tuple[tuple[tuple[int, int], Topology], ...]] = []
    for index, (stage, middle) in enumerate(zip(stages, frames)):
        checkpoint()
        t = stage.targets
        start = Pose(t.start, t.start_tangent, t.start_width)
        end = Pose(t.end, t.end_tangent, t.end_width)
        entry = rotation_choices(start, middle, stage.radius_mm, 2 * stage.half_width_mm)
        exit_ = rotation_choices(middle, end, stage.radius_mm, 2 * stage.half_width_mm)
        choices = tuple(
            ((a, b), Topology(f"stage-{index}-{a}-{b}", entry[a] + exit_[b], len(entry[a])))
            for a, b in product(range(len(entry)), range(len(exit_)))
        )
        if not choices or any(not c.folds or len(c.folds) > 4 for _, c in choices):
            raise ValueError("Waypoint stages require one to four derived folds")
        inventories.append(choices)
    branches = sum(map(len, inventories))
    if branches > 8:
        raise ValueError("Waypoint construction exceeds eight total algebraic branches")
    for index, (stage, middle, choices) in enumerate(zip(stages, frames, inventories)):
        options = []
        for roots, topology in choices:
            checkpoint()
            model = Model(stage, topology)
            projection = nearest(*model.straight_equations(), checkpoint)
            candidate = StageChoice(
                (roots[0], roots[1]), model, projection, route(model, projection.values)
            )
            options.append(candidate)
            record({"stage": index, "frame": middle, "choice": candidate})
        yield middle, tuple(options)


def combine(
    boundary: Boundary,
    guide: GuideWaypoint,
    frames: tuple[Pose, Pose],
    selected: tuple[StageChoice, StageChoice],
    branches: int,
    prior_supports: int,
    checkpoint: Callable[[], None],
) -> Construction:
    """
    Reuse the unchanged complete-chain waypoint fit for one explicit pair of allocated stages.

    The return value is diagnostic geometry, not a committed or clearance-qualified
    plan. This function preserves the original composition and NNLS arithmetic.
    """
    topology = Topology(
        "waypoint-first",
        selected[0].model.topology.folds + selected[1].model.topology.folds,
        len(selected[0].model.topology.folds),
    )
    model = Model(boundary, topology)
    fitted = fit(model, guide, checkpoint)
    supports = prior_supports + fitted.first.supports_checked + fitted.last.supports_checked
    return Construction(frames, selected, model, fitted, branches, supports)


def construct(
    boundary: Boundary,
    orientation: Pose,
    guide: GuideWaypoint,
    checkpoint: Callable[[], None],
    record: Callable[[dict[str, Any]], None],
) -> Construction:
    """
    Preserve the original closure/length-only diagnostic policy and observed event order.

    Shortest observed closed projections win; absent closure, closest residual
    wins. This historical entry point does not enforce clearance or claim global
    routing/length optimality. Use an explicit clearance policy before commitment.
    """
    selected = []
    frames = []
    branches = supports = 0
    for index, (middle, options) in enumerate(
        stage_choices(boundary, orientation, guide, checkpoint, record)
    ):
        frames.append(middle)
        branches += len(options)
        supports += sum(c.projection.supports_checked for c in options)
        chosen = min(
            options,
            key=lambda c: (
                not c.closed,
                0.0 if c.closed else c.projection.squared_gap,
                c.chain.material_length_mm,
                c.roots,
            ),
        )
        selected.append(chosen)
        record({"stage": index, "frame": middle, "selected": chosen})
    return combine(
        boundary,
        guide,
        (frames[0], frames[1]),
        (selected[0], selected[1]),
        branches,
        supports,
        checkpoint,
    )
