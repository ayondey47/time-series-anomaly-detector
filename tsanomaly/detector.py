"""Rolling z-score anomaly detection — pure functions, no I/O.

Flags points in a time series that deviate sharply from their recent history —
the spikes and drops that signal a fraud event, an outage, a data-pipeline
break, or a sudden change in transaction volume. Each point is scored against
the mean and standard deviation of the preceding window (a trailing window, so
there is no lookahead), and points whose z-score exceeds a threshold are
reported with their direction.

A trailing window adapts to gradual trends and seasonality far better than a
single global mean, while staying simple and explainable.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass


def rolling_zscores(values, window: int = 20) -> list[float | None]:
    """Z-score of each value against the preceding ``window`` values.

    The first ``window`` entries lack enough history and are returned as None.
    When the trailing window has zero variance, a value equal to the window mean
    scores 0.0 (no surprise), while any deviation scores +/- infinity — a flat
    series breaking is a definite anomaly, not an undefined one.
    """
    if window < 2:
        raise ValueError("window must be at least 2")
    scores: list[float | None] = [None] * len(values)
    for i in range(window, len(values)):
        history = values[i - window:i]
        mean = statistics.fmean(history)
        stdev = statistics.pstdev(history)
        if stdev == 0:
            scores[i] = 0.0 if values[i] == mean else math.copysign(math.inf, values[i] - mean)
        else:
            scores[i] = (values[i] - mean) / stdev
    return scores


@dataclass
class Anomaly:
    """A single flagged anomaly."""

    index: int
    value: float
    zscore: float
    direction: str   # "spike" | "drop"

    def __str__(self) -> str:
        arrow = "^" if self.direction == "spike" else "v"
        return f"  [{arrow} {self.direction}] index {self.index}: value={self.value:,.2f} (z={self.zscore:+.2f})"


def detect_anomalies(values, window: int = 20, threshold: float = 3.0) -> list[Anomaly]:
    """Return points whose rolling z-score magnitude exceeds ``threshold``."""
    anomalies: list[Anomaly] = []
    for i, z in enumerate(rolling_zscores(values, window)):
        if z is not None and abs(z) >= threshold:
            anomalies.append(Anomaly(
                index=i,
                value=values[i],
                zscore=z,
                direction="spike" if z > 0 else "drop",
            ))
    return anomalies
