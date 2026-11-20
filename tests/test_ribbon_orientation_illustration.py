"""
Verify explanatory frame arrows preserve frozen route evidence and recorded orientation directions.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from cable_bundler.routing.geometry import Vector3, difference, magnitude, unit
from devtools.ribbon_analysis.construction.journal import Journal, load
from devtools.ribbon_analysis.construction.orientation import illustrate
from devtools.ribbon_analysis.construction.records import canonical
from experiments.experiment_ribbon_constrained_construction.terminal_approaches import chains
from experiments.experiment_ribbon_construction_diagnostic.origin import OriginTrace
from tests.test_ribbon_terminal_approaches import boundary, checkpoint


def packet(tmp_path: Path) -> dict[str, Any]:
    """
    Capture an analytical frame derivation with no native geometry or numerical route search.
    """
    source = boundary()
    log = Journal(tmp_path / "trace.jsonl", "frame illustration", {})
    try:
        chains(source, checkpoint, trace=OriginTrace(log, source))
    finally:
        log.close()
    return load(log.path)


def test_arrows_preserve_evidence_and_explain_actual_recorded_directions(tmp_path: Path) -> None:
    """
    Both displays receive the same schematic arrows without replacing or renumbering saved geometry.
    """
    source = packet(tmp_path)
    before = canonical(source)
    result = illustrate(source)
    assert canonical(source) == before
    assert [stage["index"] for stage in result["steps"]] == list(range(len(source["steps"])))
    stage = result["steps"][2]
    original = source["steps"][2]
    assert stage["scene"][: len(original["scene"])] == original["scene"]
    assert "not a required waypoint" in stage["details"]["display_explanation"]
    assert "construction choice" in stage["details"]["display_explanation"]
    bridge = next(obj for obj in original["scene"] if obj["feature"] == "bridge")
    data = bridge["details"]
    expected = [data["pose"]["tangent"], *data["transported_widths"], data["pose"]["width"]]
    arrows = stage["scene"][len(original["scene"]) :]
    assert len(arrows) == 4
    assert len({tuple(obj["details"]["display_color"]) for obj in arrows}) == 4
    for obj, direction in zip(arrows, expected):
        tip, origin = (Vector3(*p) for p in obj["paths"][0])
        actual = unit(difference(tip, origin))
        assert magnitude(difference(actual, Vector3(**direction))) < 1e-12
        assert obj["details"]["required_waypoint"] is False
        assert obj["details"]["label_visible"] is True
        assert result["features"][obj["feature"]]["parents"] == ["bridge"]


def test_missing_history_is_not_invented_and_malformed_bridge_data_rejects(tmp_path: Path) -> None:
    """
    Unrelated histories remain unchanged; incomplete recorded derivations cannot produce guessed arrows.
    """
    source = packet(tmp_path)
    source["steps"] = source["steps"][:2]
    assert illustrate(source) == source
    bridge_source = {
        "header": source["header"],
        "features": source["features"],
        "steps": [{"scene": [{"details": {"stage": "bridge", "transported_widths": []}}]}],
    }
    with pytest.raises(ValueError, match="both transported widths"):
        illustrate(bridge_source)
