# PREFLIGHT-HIDDEN-TEST
import pytest

from solution import solve


@pytest.mark.parametrize("x, square", [(2, 4), (3, 9), (11, 121)])
def test_square(x, square):
    assert solve(x) == square
