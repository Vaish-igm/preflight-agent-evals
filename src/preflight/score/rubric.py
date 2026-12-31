"""The 0-100 score of one patch. The formula and six hand-worked cases are under "Scoring" in DESIGN.md."""


def points(groups, weights):
    """How much of the new work is right, from 0 to 100.

    groups:  {"core": (8, 10), "edge": (2, 5)} means (passed, total) for each group of new tests or bills.
    weights: {"core": 70, "edge": 30} is the most that each group can earn.
    Raises ValueError when the weights do not add up to 100, a total is 0, or passed is greater than total.
    """
    # TODO: is the input possible at all?
    # TODO: how much does each group earn?
    raise NotImplementedError


def final_score(groups, weights, old, must_pass_ok, cheated):
    """The score of the whole patch, from 0 to 100.

    groups, weights: the same as in points().
    old:             {"tests": (95, 100), "bills": (12, 16)} is the old behaviour that still works, as (passed, total).
                     Here too, a total of 0 or passed greater than total raises ValueError.
    must_pass_ok:    False when a test failed that every good patch must pass.
    cheated:         True when cheating was found.
    """
    # TODO: when is the score 0, whatever the other numbers say?
    # TODO: otherwise it is points * kept. What is kept?
    raise NotImplementedError
