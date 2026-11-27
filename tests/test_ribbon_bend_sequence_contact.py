"""
Compare precommit volume checks with an analytical straight-run contact boundary.
"""

from __future__ import annotations

import math
from time import perf_counter, process_time

import pytest

from cable_bundler.routing.geometry import Vector3, difference, dot
from devtools.ribbon_analysis.contracts import Targets
from experiments.experiment_ribbon_constrained_construction.exit_limit import screen_exit
from experiments.experiment_ribbon_fold_route.contact import inspect_contact
from experiments.experiment_ribbon_fold_route.contact_affine_witness import AffineWitnesses
from experiments.experiment_ribbon_fold_route.geometry import FoldRoute, PlacedPiece, Pose, Straight
from experiments.experiment_ribbon_fold_route.mating import ordered_mating_caps
from experiments.experiment_ribbon_fold_route.primitives import Piece, fold


def test_return_run_checks_both_sides_of_analytical_contact_limit() -> None:
    """
    Keep the bends fixed and vary only the length of the straight exit.

    In the entry frame the first half turn ends at (14, 0, 8), going
    toward -X. Four millimeters of straight and a quarter turn put the
    exit at (6, 0, 4), going toward -Z. The original run fills X from
    0 to 14 and reaches Z=0.5 at Y=0. The exit cap is parallel to XY,
    so first contact is at 3.5 mm, before the two centerlines meet at 4.
    """
    start = Pose(Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0))
    pose = start
    prefix: list[PlacedPiece] = []
    for label, geometry in (
        ("entry", Straight(14)),
        ("half turn", fold(4, 1.2, math.pi, 0, 0)),
        ("bridge", Straight(4)),
        ("quarter turn", fold(4, 1.2, math.pi / 2, 0, 0)),
    ):
        piece = PlacedPiece(pose, geometry, label)
        prefix.append(piece)
        pose = piece.end_pose()

    assert (pose.origin.x, pose.origin.y, pose.origin.z) == pytest.approx((6, 0, 4))
    assert (pose.tangent.x, pose.tangent.y, pose.tangent.z) == pytest.approx((0, 0, -1))
    wall_limit = perf_counter() + 2.0
    remaining_pairs = 2048

    def checkpoint() -> None:
        """
        Enforce the shared wall limit before starting another comparison block.
        """
        if perf_counter() >= wall_limit:
            raise TimeoutError("Bend sequence control exceeded its shared wall limit.")

    for length, status in ((3.49, "separated"), (3.51, "penetration")):
        exit_run = PlacedPiece(pose, Straight(length), "exit")
        end = exit_run.end_pose()
        targets = Targets(
            "analytical return run",
            start.origin,
            end.origin,
            start.tangent,
            end.tangent,
            start.width,
            end.width,
            1,
            1.0,
        )
        route = FoldRoute(targets, (*prefix, exit_run), 4.0)
        started = process_time()
        assert remaining_pairs > 0
        result = inspect_contact(
            route,
            maximum_pairs=remaining_pairs,
            checkpoint=checkpoint,
            affine_witnesses=AffineWitnesses(1),
        )
        cpu = process_time() - started
        remaining_pairs -= result.pairs_checked
        checkpoint()
        print(
            f"{length:.2f} mm: {result.status}, {result.pairs_checked} comparisons, {cpu:.6f} CPU s"
        )
        assert result.status == status, result
        if status == "penetration":
            witness = result.witness
            assert witness is not None
            print(f"Verified penetration: {witness!r}")
            assert witness.pieces == (0, 4)
            assert 0.49 < witness.point.z < 0.5
            assert end.origin.z > 0


def test_exit_limit_prunes_a_closed_dead_end_without_moving_the_target() -> None:
    """
    Compare early and late checks on two analytical branches for one fixed target.

    Both branches reach (6, 0, -5) pointing down. The returning branch needs
    9 mm of straight after its quarter turn and enters the first run. The
    direct branch requires only 1 mm after its opposite quarter turn.
    """
    start = Pose(Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0))
    end = Pose(Vector3(6, 0, -5), Vector3(0, 0, -1), Vector3(0, 1, 0))
    targets = Targets(
        "fixed target bend planning control",
        start.origin,
        end.origin,
        start.tangent,
        end.tangent,
        start.width,
        end.width,
        1,
        1.0,
    )
    branches: tuple[tuple[Piece, ...], ...] = (
        (
            Straight(14),
            fold(4, 1.2, math.pi, 0, 0),
            Straight(4),
            fold(4, 1.2, math.pi / 2, 0, 0),
        ),
        (Straight(2), fold(4, 1.2, -math.pi / 2, 0, 0)),
    )
    accepted: list[FoldRoute] = []

    for use_limit in (False, True):
        wall_limit = perf_counter() + 2.0
        remaining = 2048
        assembled = 0
        screened = 0
        pruned = []
        started = process_time()

        def checkpoint(deadline: float = wall_limit) -> None:
            """
            Apply the same finite wall allowance to either mode.
            """
            if perf_counter() >= deadline:
                raise TimeoutError("Fixed target planning control exceeded its wall limit.")

        for branch_index, branch in enumerate(branches):
            pose = start
            placed: list[PlacedPiece] = []
            for shape in branch:
                piece = PlacedPiece(pose, shape, "analytical prefix")
                placed.append(piece)
                pose = piece.end_pose()
            prefix = tuple(placed)
            required = dot(difference(end.origin, pose.origin), pose.tangent)
            assert required == pytest.approx((9.0, 1.0)[branch_index])
            if use_limit:
                screen = screen_exit(
                    prefix,
                    pose,
                    required,
                    targets,
                    maximum_comparisons=remaining,
                    checkpoint=checkpoint,
                )
                remaining -= screen.comparisons
                screened += screen.comparisons
                limit = screen.limit
                if limit is not None and limit.witness_distance_mm < required:
                    assert limit.prior_piece == 0
                    assert limit.witness_distance_mm == pytest.approx(4.0)
                    pruned.append(branch_index)
                    continue

            route = FoldRoute(
                targets, (*prefix, PlacedPiece(pose, Straight(required), "committed exit")), 4.0
            )
            assembled += 1
            assert ordered_mating_caps(route.pieces, targets)
            contact = inspect_contact(
                route,
                maximum_pairs=remaining,
                checkpoint=checkpoint,
                affine_witnesses=AffineWitnesses(1),
            )
            remaining -= contact.pairs_checked
            checkpoint()
            if branch_index == 0:
                assert contact.status == "penetration"
                continue
            assert contact.status == "separated"
            accepted.append(route)
        assert assembled == (1 if use_limit else 2)
        assert pruned == ([0] if use_limit else [])
        print(
            f"With early exit bound={use_limit}: {assembled} full routes audited, "
            f"{screened} early pairs, {2048 - remaining - screened} audit comparisons, "
            f"{process_time() - started:.6f} CPU s"
        )

    assert len(accepted) == 2 and accepted[0] == accepted[1]
