"""
Predict a minimal exit-heading change toward a witnessed hardware face.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from cable_bundler.routing.geometry import cross, dot, magnitude, unit
from experiments.experiment_ribbon_fold_route.contact_bounds import Cell, Span, projection
from experiments.experiment_ribbon_fold_route.geometry import PlacedPiece, Pose, Straight
from experiments.experiment_ribbon_reduced_joints.kinematics import rotate
from experiments.experiment_ribbon_terminal_hardware.model import Box


@dataclass(frozen=True)
class Steering:
    """
    Retain the supporting face, reference distance and predicted orientation.
    """

    frame: Pose
    angle_rad: float
    face: int
    sign: int
    witness_station_mm: float
    displacement_mm: float


def steer(
    straight: PlacedPiece,
    fraction: float,
    box: Box,
    half_width_mm: float,
    half_thickness_mm: float,
) -> Steering | None:
    """
    Aim the witnessed section past a box face while preserving travel to that section.

    With the run origin fixed, its station at distance s lies on a sphere.
    For each face, solve the closest heading whose station clears the face with
    the original section's projected reach. This is a prediction: subsequent
    bend refactor and length closure move the origin and rotate the section.
    The resulting route always requires a fresh full audit.
    """
    if not isinstance(straight.geometry, Straight) or not 0 < fraction < 1:
        raise ValueError("Use an interior witness on a straight run")
    pose = straight.pose
    distance = straight.geometry.material_length_mm * fraction
    section = Cell(
        0,
        Span(fraction, fraction),
        Span(-half_width_mm, half_width_mm),
        Span(-half_thickness_mm, half_thickness_mm),
    )
    candidates = []
    corners = box.corners()
    for face, axis in enumerate(box.axes):
        for sign in (-1, 1):
            normal = axis.translated(axis, sign - 1)
            outer = max(dot(corner, normal) for corner in corners)
            bound = projection(straight, section, normal)
            deficit = outer - bound.low
            old = dot(pose.tangent, normal)
            required = old + deficit / distance
            transverse = pose.tangent.translated(normal, -old)
            if deficit <= 0 or not -1 < required < 1 or magnitude(transverse) <= 1e-10:
                continue
            direction = normal.translated(normal, required - 1).translated(
                unit(transverse), math.sqrt(1 - required**2)
            )
            turn = cross(pose.tangent, direction)
            sine = magnitude(turn)
            if sine <= 1e-10:
                continue
            angle = math.atan2(sine, dot(pose.tangent, direction))
            frame = Pose(pose.origin, direction, rotate(pose.width, unit(turn), angle))
            candidates.append(Steering(frame, angle, face, sign, distance, deficit))
    return min(candidates, key=lambda trial: trial.angle_rad) if candidates else None
