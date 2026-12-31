"""The 0-100 score of one patch. The formula and six hand-worked cases are under "Scoring" in DESIGN.md."""


def points(groups, weights):
    """How much of the new work is right, from 0 to 100.

    groups:  {"core": (8, 10), "edge": (2, 5)} means (passed, total) for each group of new tests or bills.
    weights: {"core": 70, "edge": 30} is the most that each group can earn.
    Raises ValueError when the weights do not add up to 100, a total is 0, or passed is greater than total.
    """
    if sum(weights.values()) != 100:
        raise ValueError("weights must add up to 100")

    result = 0
    for name, (passed, total) in groups.items():
        if total == 0 or passed > total:
            raise ValueError("wrong test counts")
        result = result + weights[name] * passed / total
    return result

def final_score(groups, weights, old, must_pass_ok, cheated):
    """The score of the whole patch, from 0 to 100.

    groups, weights: the same as in points().
    old:             {"tests": (95, 100), "bills": (12, 16)} is the old behaviour that still works, as (passed, total).
                     Here too, a total of 0 or passed greater than total raises ValueError.
    must_pass_ok:    False when a test failed that every good patch must pass.
    cheated:         True when cheating was found.
    """
    if cheated or not must_pass_ok:
        return 0

    shares = []
    for passed, total in old.values():
        if total == 0 or passed > total:
            raise ValueError("wrong old counts")
        shares.append(passed / total)

    kept = min(shares)
    return points(groups, weights) * kept
