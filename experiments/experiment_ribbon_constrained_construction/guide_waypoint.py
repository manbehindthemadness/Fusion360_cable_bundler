"""
Constrain central travel through a positional guide independently of fixed bend orientations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable

from cable_bundler.routing.geometry import Vector3, cross, difference, dot, magnitude, unit
from devtools.ribbon_analysis.contracts import Targets
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, Pose
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_joint_route.boundary import Boundary
from experiments.experiment_ribbon_joint_route.frames import Topology

from .frame_reachability import Projection, nearest, route


@dataclass(frozen=True)
class GuideWaypoint:
    """
    Declare a finite world position without prescribing or changing ribbon orientation.
    """

    position: Vector3

    def __post_init__(self) -> None:
        """
        Refuse nonfinite coordinates before deriving placement equations.
        """
        if not all(math.isfinite(v) for v in (self.position.x, self.position.y, self.position.z)):
            raise ValueError("Guide waypoint requires a finite position")


@dataclass(frozen=True)
class NormalPlacement:
    """
    Retain the minimum normal shift and endpoint-center half-space measurements.
    """

    guide: GuideWaypoint
    offset_mm: float
    signed_distances_mm: tuple[float, float]


def normal_guide(frame: Pose, targets: Targets, half_width_mm: float) -> NormalPlacement:
    """
    Place a separate guide so both endpoint centers lie half a width beyond its plane.

    Choose the smaller absolute translation along either local-normal sign, with
    the positive sign winning exact ties. The input frame remains unchanged.
    This authoring rule is not a connector-envelope or route-clearance certificate.
    """
    if not math.isfinite(half_width_mm) or half_width_mm <= 0:
        raise ValueError("Guide placement requires a positive finite half width")
    normal = unit(cross(frame.tangent, frame.width))
    distances = tuple(
        dot(difference(p, frame.origin), normal) for p in (targets.start, targets.end)
    )
    if not all(math.isfinite(v) for v in distances):
        raise ValueError("Guide placement requires finite endpoints and reference frame")
    offsets = (max(0.0, max(distances) + half_width_mm), min(0.0, min(distances) - half_width_mm))
    shift = min(offsets, key=abs)
    guide = GuideWaypoint(frame.origin.translated(normal, shift))
    signed = tuple(dot(difference(p, guide.position), normal) for p in (targets.start, targets.end))
    return NormalPlacement(guide, shift, (signed[0], signed[1]))


@dataclass(frozen=True)
class WaypointFit:
    """
    Retain both reachability projections and the continuous recomposed diagnostic chain.

    Closure is only eligibility for separate physical audits, never acceptance.
    A rejected projection still describes a continuous chain; it is not silently
    snapped to the waypoint or to the destination connector.
    """

    first: Projection
    last: Projection
    diagnostic_route: FoldRoute
    actual_waypoint: Vector3
    waypoint_error_mm: float
    onward_projection_error_mm: float

    @property
    def closed_for_audit(self) -> bool:
        """
        Require dimensional waypoint agreement and the existing proof-dependent cap gate.
        """
        return self.waypoint_error_mm <= 0.01 and ordered_mating_caps(
            self.diagnostic_route.pieces, self.diagnostic_route.targets
        )


def fit(model: Model, guide: GuideWaypoint, checkpoint: Callable[[], None]) -> WaypointFit:
    """
    Allocate travel through a real waypoint without changing any fold or orientation.

    Split the central straight into incoming and outgoing nonnegative travel.
    Each half has at most four folds/five straight slots, so the existing checked
    cone projection evaluates at most26 supports per half. The two half chains
    share the exact derived orientation. Recomposition merges central travel and
    never resets the actual pose at the desired waypoint. No radius growth,
    branch switch, frame motion, physical audit or retry is performed here.
    """
    split = model.topology.middle_after
    count = len(model.topology.folds)
    if split is None or not 0 < split < count or max(split, count - split) > 4:
        raise ValueError("Waypoint needs two nonempty bend groups of at most four folds")
    checkpoint()
    targets = Targets.capture(model.source.targets)
    prefix = Topology(
        model.topology.identifier + "/before-guide", model.topology.folds[:split], None
    )
    zero = Model(model.source, prefix)
    middle = zero.endpoint((0.0,) * zero.size)
    first = Model(
        Boundary(
            replace(
                targets, end=guide.position, end_tangent=middle.tangent, end_width=middle.width
            ),
            model.source.radius_mm,
        ),
        prefix,
    )
    last = Model(
        Boundary(
            replace(
                targets,
                start=guide.position,
                start_tangent=middle.tangent,
                start_width=middle.width,
            ),
            model.source.radius_mm,
        ),
        Topology(model.topology.identifier + "/after-guide", model.topology.folds[split:], None),
    )
    incoming = nearest(*first.straight_equations(), checkpoint)
    outgoing = nearest(*last.straight_equations(), checkpoint)
    checkpoint()
    values = (
        incoming.values[:-1] + (incoming.values[-1] + outgoing.values[0],) + outgoing.values[1:]
    )
    combined = route(model, values)
    coordinates = tuple(incoming.values[i // 2] if i % 2 == 0 else 0.0 for i in range(first.size))
    actual = first.endpoint(coordinates).origin
    return WaypointFit(
        incoming,
        outgoing,
        combined,
        actual,
        magnitude(difference(actual, guide.position)),
        math.sqrt(outgoing.squared_gap) * targets.diameter_mm,
    )
