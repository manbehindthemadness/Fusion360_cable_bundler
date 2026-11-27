"""
Verify clearance commitment order, real-terminal context and shared resource accounting.
"""

from __future__ import annotations

from typing import Any, Callable

import pytest

from cable_bundler.routing.geometry import Vector3
from experiments.experiment_ribbon_constrained_construction.clearance_commitment import (
    Assessment,
    Gate,
    Limits,
    Work,
    run,
)
from experiments.experiment_ribbon_constrained_construction.guide_waypoint import (
    GuideWaypoint,
    WaypointFit,
)
from experiments.experiment_ribbon_constrained_construction.waypoint_construction import (
    StageChoice,
    stage_choices,
)
from experiments.experiment_ribbon_fold_route.contact import ContactResult
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute
from experiments.experiment_ribbon_terminal_hardware.check import Report, mating_frame
from experiments.experiment_ribbon_terminal_hardware.model import Dimensions, Hardware
from tests.test_ribbon_frame_reachability import checkpoint
from tests.test_ribbon_reduced_joints import _example


def clear() -> Assessment:
    """
    Stub certificates for decision-order tests, without granting physical geometry coverage.
    """
    return Assessment(ContactResult("separated", 0), Report("clear", 0), "clear")


@pytest.fixture
def closure_stub(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Isolate decision ordering from positional eligibility; grant no geometry coverage.

    The synthetic guide is intentionally not a known feasible route. These tests
    exercise the policy with controlled closure and certificate boundaries only.
    Real closure arithmetic remains covered by the waypoint-construction tests.
    """
    monkeypatch.setattr(StageChoice, "closed", property(lambda self: True))
    monkeypatch.setattr(WaypointFit, "closed_for_audit", property(lambda self: True))


def test_failed_allocated_stage_cannot_enter_committed_combination(
    monkeypatch: pytest.MonkeyPatch,
    closure_stub: None,
) -> None:
    """
    One known failed proposal is never committed, while other existing branches remain eligible.
    """
    joint, orientation, _ = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))
    denied: list[FoldRoute] = []

    def assess(self: Gate, route: FoldRoute, check: Callable[[], None]) -> Assessment:
        """
        Reject exactly the first checked stage and isolate orchestration from certificates.
        """
        del self
        check()
        if not denied:
            denied.append(route)
            return Assessment(ContactResult("penetration", 0), reason="test stage blocked")
        return clear()

    monkeypatch.setattr(Gate, "check", assess)
    work = Work()
    events: list[dict[str, Any]] = []
    run(
        joint.boundary,
        orientation,
        GuideWaypoint(Vector3(5, 4, 3)),
        hardware,
        work,
        checkpoint,
        events.append,
    )
    assert work.status == "ready_for_independent_audit" and work.candidate is not None
    assert all(choice.chain is not denied[0] for choice in work.candidate.selected)
    assert work.stage_checks <= 8 and work.combinations <= 4
    assert events[-1]["decision"] == "planning_committed"


def test_clear_stages_never_bypass_complete_combination_failure(
    monkeypatch: pytest.MonkeyPatch,
    closure_stub: None,
) -> None:
    """
    Even individually qualified halves cannot commit when their complete combination collides.
    """
    joint, orientation, _ = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))

    def assess(self: Gate, route: FoldRoute, check: Callable[[], None]) -> Assessment:
        """
        Model a cross-stage violation for every complete proposal.
        """
        del self
        check()
        if route.targets == joint.boundary.targets:
            return Assessment(ContactResult("penetration", 0), reason="cross-stage blocked")
        return clear()

    monkeypatch.setattr(Gate, "check", assess)
    work = Work()
    run(
        joint.boundary,
        orientation,
        GuideWaypoint(Vector3(5, 4, 3)),
        hardware,
        work,
        checkpoint,
        lambda event: None,
    )
    assert work.candidate is None and work.inspection is not None
    assert 0 < work.combinations <= 4
    assert work.status in ("combination_action_limit", "no_clearance_qualified_combination")


def test_unresolved_stage_is_never_qualified(
    monkeypatch: pytest.MonkeyPatch, closure_stub: None
) -> None:
    """
    Missing separation evidence cannot become planning acceptance or a hardware-only pass.
    """
    joint, orientation, _ = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))

    def assess(self: Gate, route: FoldRoute, check: Callable[[], None]) -> Assessment:
        """
        Return unresolved rather than a synthetic physical rejection.
        """
        del self, route
        check()
        return Assessment(ContactResult("unresolved", 0), reason="unmeasured")

    monkeypatch.setattr(Gate, "check", assess)
    work = Work()
    run(
        joint.boundary,
        orientation,
        GuideWaypoint(Vector3(5, 4, 3)),
        hardware,
        work,
        checkpoint,
        lambda event: None,
    )
    assert work.candidate is None and work.combinations == 0
    assert work.stage_checks > 0
    assert work.status == "no_clearance_qualified_combination"


def test_hardware_check_uses_actual_terminals_not_guide_attachment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Partial material keeps its actual geometry while only real mating faces receive exemptions.
    """
    joint, orientation, _ = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))
    stage = next(
        stage_choices(
            joint.boundary,
            orientation,
            GuideWaypoint(Vector3(5, 4, 3)),
            checkpoint,
            lambda event: None,
        )
    )[1][0]

    def contact(route: FoldRoute, **_kwargs: Any) -> ContactResult:
        """
        Preserve the source stage at the self-contact boundary.
        """
        assert route is stage.chain
        return ContactResult("separated", 2)

    def boxes(route: FoldRoute, proxies: Hardware, **_kwargs: Any) -> Report:
        """
        Observe unchanged geometry and correct global attachment classification.
        """
        assert route.targets == proxies.targets == joint.boundary.targets
        assert route.pieces is stage.chain.pieces
        assert mating_frame(route, proxies.boxes[0])
        assert not mating_frame(route, proxies.boxes[1])
        return Report("clear", 2)

    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.clearance_commitment.inspect_contact",
        contact,
    )
    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.clearance_commitment.inspect_hardware",
        boxes,
    )
    work = Work()
    gate = Gate(hardware, work, Limits())
    first, fresh = gate.stage(0, stage, checkpoint)
    second, repeated = gate.stage(0, stage, checkpoint)
    assert first.clear and second is first and fresh and not repeated
    assert (work.pairs, work.cells, work.stage_checks) == (2, 2, 1)


def test_measurement_pool_is_shared_and_never_renewed(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Exhaustion prevents another contact launch rather than resetting a per-branch budget.
    """
    joint, _, baseline = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))
    calls: list[int] = []

    def contact(route: FoldRoute, *, maximum_pairs: int, **_kwargs: Any) -> ContactResult:
        """
        Consume the entire explicitly remaining pool once.
        """
        del route
        calls.append(maximum_pairs)
        return ContactResult("separated", maximum_pairs)

    def boxes(route: FoldRoute, proxies: Hardware, **_kwargs: Any) -> Report:
        """
        Finish the independent cell allowance after contact completes.
        """
        del route, proxies
        return Report("clear", 1)

    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.clearance_commitment.inspect_contact",
        contact,
    )
    monkeypatch.setattr(
        "experiments.experiment_ribbon_constrained_construction.clearance_commitment.inspect_hardware",
        boxes,
    )
    work = Work()
    gate = Gate(hardware, work, Limits(pairs=7, cells=3))
    assert gate.check(baseline.route, checkpoint).clear
    result = gate.check(baseline.route, checkpoint)
    assert not result.clear and result.reason == "planning_pair_pool_exhausted"
    assert calls == [7] and work.pairs == 7 and work.cells == 1


def test_cancelled_work_cannot_restart() -> None:
    """
    External stops propagate while the attempt marker prevents replay.
    """
    joint, orientation, _ = _example()
    hardware = Hardware.create(joint.boundary.targets, Dimensions.scaled(joint.boundary.targets))
    work = Work()

    def stopped() -> None:
        """
        Model a hard resource or source stop before new construction.
        """
        raise TimeoutError("cancelled")

    args = (joint.boundary, orientation, GuideWaypoint(Vector3(5, 4, 3)), hardware, work)
    with pytest.raises(TimeoutError, match="cancelled"):
        run(*args, stopped, lambda event: None)
    with pytest.raises(RuntimeError, match="replayed"):
        run(*args, checkpoint, lambda event: None)
