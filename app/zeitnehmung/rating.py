"""Rating of a finished run (docs/architektur.md, section 4)."""

from enum import Enum
from typing import Optional


class Rating(Enum):
    GOOD = "good"                 # d < T - m      -> applause
    BAD = "bad"                   # d > T + m      -> bad.wav
    BETTER_THAN_MEAN = "better"   # in band, d < M -> anton.wav
    NEUTRAL = "neutral"           # in band        -> no sound


def rate(duration_ms: int, threshold_s: int, margin_s: int, mean_ms: Optional[int]) -> Rating:
    """mean_ms is the practice mean including this run and penalty runs (E17)."""
    target = threshold_s * 1000
    margin = margin_s * 1000
    if duration_ms < target - margin:
        return Rating.GOOD
    if duration_ms > target + margin:
        return Rating.BAD
    if mean_ms is not None and duration_ms < mean_ms:
        return Rating.BETTER_THAN_MEAN
    return Rating.NEUTRAL


def over_target(duration_ms: int, threshold_s: int) -> bool:
    """List colour: green if d <= T, red if d > T."""
    return duration_ms > threshold_s * 1000
