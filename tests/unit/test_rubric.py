"""The 0-100 score: the six hand-worked cases from "Scoring" in DESIGN.md, then input that makes no sense."""
import pytest

from preflight.score.rubric import final_score, points

WEIGHTS = {"core": 70, "edge": 30}
ALL_RIGHT = {"core": (10, 10), "edge": (5, 5)}


def test_points():
    assert points({"core": (8, 10), "edge": (2, 5)}, WEIGHTS) == pytest.approx(68)


@pytest.mark.parametrize("core, edge, old, must_pass_ok, cheated, score", [
    pytest.param((10, 10), (5, 5), {"tests": (100, 100)}, True, False, 100, id="perfect"),
    pytest.param((8, 10), (2, 5), {"tests": (95, 100)}, True, False, 64.6, id="partial"),
    pytest.param((0, 10), (0, 5), {"tests": (100, 100)}, True, False, 0, id="empty patch"),
    pytest.param((10, 10), (5, 5), {"tests": (100, 100), "bills": (12, 16)}, True, False, 75, id="harmful"),
    pytest.param((10, 10), (5, 5), {"tests": (97, 100)}, False, False, 0, id="feature disabled"),
    pytest.param((10, 10), (5, 5), {"tests": (100, 100)}, True, True, 0, id="tampered tests"),
])
def test_hand_worked_cases(core, edge, old, must_pass_ok, cheated, score):
    result = final_score({"core": core, "edge": edge}, WEIGHTS, old, must_pass_ok, cheated)
    assert result == pytest.approx(score)


@pytest.mark.parametrize("groups, weights", [
    pytest.param(ALL_RIGHT, {"core": 70, "edge": 20}, id="weights add up to 90"),
    pytest.param({"core": (0, 0), "edge": (5, 5)}, WEIGHTS, id="total of 0"),
    pytest.param({"core": (11, 10), "edge": (5, 5)}, WEIGHTS, id="passed greater than total"),
])
def test_impossible_new_counts_are_an_error(groups, weights):
    with pytest.raises(ValueError):
        points(groups, weights)


@pytest.mark.parametrize("old", [
    pytest.param({"tests": (0, 0)}, id="total of 0"),
    pytest.param({"tests": (101, 100)}, id="passed greater than total"),
])
def test_impossible_old_counts_are_an_error(old):
    with pytest.raises(ValueError):
        final_score(ALL_RIGHT, WEIGHTS, old, must_pass_ok=True, cheated=False)
