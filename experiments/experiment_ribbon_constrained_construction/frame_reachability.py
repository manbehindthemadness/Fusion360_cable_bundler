"""
Move a shared intermediate frame using the exact nonnegative-closure projection residual.

This phase establishes reachability only. It stops at its first closed route;
material/contact/hardware acceptance remains an independent caller responsibility.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from itertools import combinations
from typing import Any, Callable

from cable_bundler.routing.geometry import Vector3, difference
from experiments.experiment_ribbon_bend_reduction.closure import affine_projection
from experiments.experiment_ribbon_contraction.runner import snapshot
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, Pose
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_joint_route.allocation import Model
from experiments.experiment_ribbon_reduced_joints.kinematics import Joint, moved


@dataclass(frozen=True)
class Projection:
    """
    Retain the closest checked nonnegative length allocation and its normalized position residual.
    """

    values: tuple[float, ...]
    residual: tuple[float, float, float]
    supports_checked: int

    @property
    def squared_gap(self) -> float:
        """
        Measure positional projection error without treating it as a physical certificate.
        """
        return math.fsum(value * value for value in self.residual)


def nearest(
    columns: tuple[tuple[float, float, float], ...],
    right: tuple[float, float, float],
    checkpoint: Callable[[], None],
) -> Projection:
    """
    Project onto a three-dimensional positive cone with at most three active columns.

    Conic Caratheodory reduction bounds the active support size by three. Each
    independent support solves its normal equations; the final original-coordinate
    KKT check verifies the closest-point condition. Numerical ambiguity raises;
    no failed finite solve is called a proof of physical impossibility.
    """
    if (
        not 1 <= len(columns) <= 5
        or any(len(row) != 3 for row in (*columns, right))
        or any(
            type(value) not in (int, float) or not math.isfinite(value)
            for row in (*columns, right)
            for value in row
        )
    ):
        raise ValueError("Use one to five finite three-dimensional straight columns")
    best: Projection | None = None
    checked = 0
    for count in range(min(3, len(columns)) + 1):
        for support in combinations(range(len(columns)), count):
            checkpoint()
            checked += 1
            solution = (
                affine_projection(
                    [
                        [math.fsum(a * b for a, b in zip(columns[i], columns[j])) for j in support]
                        for i in support
                    ],
                    [math.fsum(a * b for a, b in zip(columns[i], right)) for i in support],
                    [0.0] * count,
                )
                if support
                else []
            )
            if solution is None or min(solution, default=0.0) < -1e-10:
                continue
            values = [0.0] * len(columns)
            for index, value in zip(support, solution):
                values[index] = max(0.0, value)
            residual = tuple(
                math.fsum(column[axis] * value for column, value in zip(columns, values))
                - right[axis]
                for axis in range(3)
            )
            candidate = Projection(tuple(values), (residual[0], residual[1], residual[2]), checked)
            if best is None or candidate.squared_gap < best.squared_gap:
                best = candidate
    assert best is not None
    gradients = [math.fsum(a * b for a, b in zip(column, best.residual)) for column in columns]
    if any(value < -1e-8 for value in gradients) or any(
        value > 1e-10 and abs(gradient) > 1e-8 for value, gradient in zip(best.values, gradients)
    ):
        raise ArithmeticError("Nonnegative reachability projection failed its KKT check")
    return Projection(best.values, best.residual, checked)


def route(model: Model, values: tuple[float, ...]) -> FoldRoute:
    """
    Compose actual straight lengths with zero radius growth and the exact re-factored bends.
    """
    coordinates = tuple(values[i // 2] if i % 2 == 0 else 0.0 for i in range(model.size))
    return FoldRoute(model.source.targets, model.pieces(coordinates), model.source.radius_mm)


def residual_at(model: Model, values: tuple[float, ...]) -> Vector3:
    """
    Evaluate normalized cap displacement at fixed lengths for an orientation sensitivity probe.
    """
    current = route(model, values)
    delta = difference(current.pieces[-1].end_pose().origin, current.targets.end)
    return Vector3(
        delta.x / current.targets.diameter_mm,
        delta.y / current.targets.diameter_mm,
        delta.z / current.targets.diameter_mm,
    )


@dataclass(frozen=True)
class Direction:
    """
    Describe the negative projection-gap gradient and its bounded residual-based step.
    """

    axis: tuple[float, float, float]
    gradient: tuple[float, float, float]
    step_radians: float


def direction(
    joint: Joint, frame: Pose, projection: Projection, checkpoint: Callable[[], None]
) -> Direction | None:
    """
    Differentiate the squared cone-projection gap using its unique residual as the envelope derivative.

    Six centered1e-5radian precision probes hold optimal lengths fixed. They are
    derivatives, not alternate route guesses. Branch changes decline; no root
    substitution runs. A finite step still needs observed monotone improvement.
    """
    gradient = []
    for index in range(3):
        axis = (float(index == 0), float(index == 1), float(index == 2))
        samples = []
        for sign in (-1, 1):
            checkpoint()
            model = joint.model(moved(frame, axis, sign * 1e-5))
            if model is None:
                return None
            samples.append(residual_at(model, projection.values))
        derivative = difference(samples[1], samples[0])
        gradient.append(
            math.fsum(
                a * b
                for a, b in zip(projection.residual, (derivative.x, derivative.y, derivative.z))
            )
            / 2e-5
        )
    norm = math.sqrt(math.fsum(value * value for value in gradient))
    if norm <= 1e-12:
        return None
    return Direction(
        (-gradient[0] / norm, -gradient[1] / norm, -gradient[2] / norm),
        (gradient[0], gradient[1], gradient[2]),
        min(0.2, projection.squared_gap / norm),
    )


@dataclass
class Work:
    """
    Preserve one nonrenewable four-action/eight-proposal reachability attempt on external stops.
    """

    actions: int = 0
    proposals: int = 0
    supports: int = 0
    frame: Pose | None = None
    projection: Projection | None = None
    candidate: FoldRoute | None = None
    status: str = "unattempted"


def run(
    joint: Joint,
    initial: Pose,
    work: Work,
    checkpoint: Callable[[], None],
    record: Callable[[dict[str, Any]], None],
) -> None:
    """
    Follow residual-derived intermediate-frame motion and retain the first exactly mated complete route.

    Four actions/two halvings each never enlarge the eight-proposal pool. Open
    projections stay explicitly unclosed diagnostic geometry. Source/resource
    errors propagate. Closed geometry is retained for later independent auditing,
    never accepted as physically valid by this phase.
    """
    if work.status != "unattempted":
        raise RuntimeError("Intermediate-frame work cannot be replayed or renewed")
    model = joint.model(initial)
    if model is None:
        raise ValueError("Initial intermediate-frame branch is unavailable")
    frame = initial
    projection = nearest(*model.straight_equations(), checkpoint)
    work.supports += projection.supports_checked
    work.frame, work.projection, work.status = frame, projection, "running"
    record(
        {
            "status": "initial_projection",
            "frame": asdict(frame),
            "projection": asdict(projection),
            "route": snapshot(route(model, projection.values)),
            "physical_acceptance": "unattempted",
        }
    )
    for action in range(4):
        checkpoint()
        current = route(model, projection.values)
        if ordered_mating_caps(current.pieces, current.targets):
            work.candidate, work.status = current, "closed_for_independent_audit"
            return
        work.actions += 1
        descent = direction(joint, frame, projection, checkpoint)
        if descent is None:
            work.status = "no_regular_residual_descent"
            return
        for halving in range(2):
            checkpoint()
            work.proposals += 1
            proposed_frame = moved(frame, descent.axis, descent.step_radians * 0.5**halving)
            proposed = joint.model(proposed_frame)
            event: dict[str, Any] = {
                "action": action,
                "halving": halving,
                "direction": asdict(descent),
                "frame": asdict(proposed_frame),
            }
            if proposed is None:
                record({**event, "status": "branch_unresolved"})
                continue
            record({**event, "status": "projection_started"})
            trial = nearest(*proposed.straight_equations(), checkpoint)
            work.supports += trial.supports_checked
            candidate = route(proposed, trial.values)
            improved = trial.squared_gap < projection.squared_gap
            record(
                {
                    **event,
                    "status": "projection_improved" if improved else "projection_declined",
                    "projection": asdict(trial),
                    "route": snapshot(candidate),
                    "ordered_caps_closed": ordered_mating_caps(candidate.pieces, candidate.targets),
                    "physical_acceptance": "unattempted",
                }
            )
            if improved:
                frame, model, projection = proposed_frame, proposed, trial
                work.frame, work.projection = frame, projection
                if ordered_mating_caps(candidate.pieces, candidate.targets):
                    work.candidate, work.status = candidate, "closed_for_independent_audit"
                    return
                break
        else:
            work.status = "no_monotone_frame_step"
            return
    work.status = "action_limit"
