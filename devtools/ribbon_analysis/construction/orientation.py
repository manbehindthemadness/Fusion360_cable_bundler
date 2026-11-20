"""
Illustrate a recorded intermediate-frame derivation without changing route evidence or stage order.
"""

from __future__ import annotations

import json
from typing import Any

from cable_bundler.routing.geometry import Vector3, cross, difference, magnitude, unit

from . import records

EXPLANATION = (
    "Shared intermediate orientation: red = heading between the chord/3 handle tips; "
    "blue = A width transported to that heading; orange = B width transported to it; "
    "green = their normalized bisector, the chosen intermediate width. "
    "Bends compose A → this orientation → B. Its displayed location is a reference, "
    "not a required waypoint. This is a construction choice, not a feasibility guarantee. "
    "Arrow lengths are schematic."
)


def vector(value: Any) -> Vector3:
    """
    Require an explicit finite recorded XYZ vector before deriving display arrows.
    """
    if not isinstance(value, dict) or set(value) != {"x", "y", "z"}:
        raise ValueError("Recorded orientation illustration requires an XYZ vector")
    records.point([value[axis] for axis in ("x", "y", "z")])
    return Vector3(**value)


def xyz(value: Vector3) -> list[float]:
    """
    Serialize a schematic point without rounding the underlying recorded frame.
    """
    return [value.x, value.y, value.z]


def illustrate(packet: dict[str, Any]) -> dict[str, Any]:
    """
    Return a detached display packet with labeled arrows from recorded bridge data.

    Original journal bytes, route objects, stage indices and measurement details
    remain unchanged. Missing derivation data stays absent. Arrows are explicitly
    marked as derived illustrations, not newly observed geometry or route constraints.
    The existing display feature/point/object limits remain enforced.
    """
    result = json.loads(records.canonical(packet))
    known = result["features"]
    for stage in result["steps"]:
        bridges = [obj for obj in stage["scene"] if obj["details"].get("stage") == "bridge"]
        for bridge in bridges:
            data = bridge["details"]
            widths = data.get("transported_widths")
            if not isinstance(widths, list) or len(widths) != 2:
                raise ValueError("Recorded bridge requires both transported widths")
            pose = data.get("pose")
            if not isinstance(pose, dict):
                raise ValueError("Recorded bridge requires its reference pose")
            origin, forward, across = (
                vector(pose.get(key)) for key in ("origin", "tangent", "width")
            )
            normal = unit(cross(forward, across))
            scale = max(1.0, magnitude(difference(Vector3(*bridge["paths"][0][-1]), origin)) * 3)
            axes = (
                ("heading", "Intermediate heading", forward, 1.25, [255, 130, 130]),
                ("width-a", "Transported A width", vector(widths[0]), 0.55, [86, 180, 233]),
                ("width-b", "Transported B width", vector(widths[1]), 1.4, [255, 185, 90]),
                ("bisector", "Chosen width bisector", across, 2.3, [130, 235, 170]),
            )
            for suffix, label, direction, factor, color in axes:
                identifier = bridge["feature"] + "/illustration-" + suffix
                definition = {
                    "id": identifier,
                    "label": label,
                    "kind": "guide",
                    "parents": [bridge["feature"]],
                    "source": "derived illustration of recorded bridge pose/transported widths",
                }
                if identifier not in known:
                    if len(known) >= 1024:
                        raise ValueError("Orientation illustration exceeds feature limit")
                    records.feature(definition, known)
                    known[identifier] = definition
                elif known[identifier] != definition:
                    raise ValueError("Orientation illustration feature identity conflicts")
                length = scale * factor
                tip = origin.translated(direction, length)
                wing = unit(cross(normal, direction))
                base = tip.translated(direction, -scale * 0.12)
                stage["scene"].append(
                    {
                        "feature": identifier,
                        "space": "world",
                        "paths": [
                            [xyz(tip), xyz(origin)],
                            [
                                xyz(base.translated(wing, scale * 0.06)),
                                xyz(tip),
                                xyz(base.translated(wing, -scale * 0.06)),
                            ],
                        ],
                        "frame": None,
                        "material_mm": None,
                        "details": {
                            "display_color": color,
                            "label_visible": True,
                            "illustration_basis": "derived from recorded values",
                            "physical_route": False,
                            "required_waypoint": False,
                        },
                    }
                )
            stage["details"]["display_explanation"] = EXPLANATION
    if (
        sum(records.objects(stage["scene"], known) for stage in result["steps"])
        > records.MAX_POINTS
    ):
        raise ValueError("Orientation illustration exceeds display point limit")
    return result
