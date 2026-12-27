import pytest

from zeitnehmung.rating import Rating, over_target, rate

T, M = 40, 3


@pytest.mark.parametrize("d, mean, expected", [
    (36_999, None, Rating.GOOD),            # below T - m
    (37_000, 50_000, Rating.BETTER_THAN_MEAN),  # exactly T - m is not "good"
    (43_000, 50_000, Rating.BETTER_THAN_MEAN),  # exactly T + m is not "bad"
    (43_001, 50_000, Rating.BAD),
    (40_000, 39_000, Rating.NEUTRAL),       # in band, above mean
    (40_000, 40_000, Rating.NEUTRAL),       # equal to mean is not "better"
    (40_000, None, Rating.NEUTRAL),
])
def test_rate_boundaries(d, mean, expected):
    assert rate(d, T, M, mean) == expected


def test_list_colour_boundary():
    assert not over_target(40_000, 40)
    assert over_target(40_001, 40)
