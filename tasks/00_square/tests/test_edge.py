# PREFLIGHT-HIDDEN-TEST
from solution import solve


def test_negative_number():
    assert solve(-4) == 16


def test_answer_is_a_plain_number():
    assert type(solve(5)) is int
