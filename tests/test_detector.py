"""Tests for the rolling z-score anomaly detector."""

import pytest

from tsanomaly import detect_anomalies, rolling_zscores


def test_window_too_small_raises():
    with pytest.raises(ValueError):
        rolling_zscores([1, 2, 3], window=1)


def test_early_points_have_no_score():
    scores = rolling_zscores([1, 2, 3, 4, 5], window=3)
    assert scores[0] is None and scores[1] is None and scores[2] is None
    assert scores[3] is not None


def test_constant_history_matching_value_scores_zero():
    # Zero variance, but the value matches the mean -> no surprise -> 0.0.
    scores = rolling_zscores([5, 5, 5, 5, 5, 5], window=3)
    assert scores[:3] == [None, None, None]
    assert all(s == 0.0 for s in scores[3:])
    assert detect_anomalies([5, 5, 5, 5, 5, 5], window=3) == []


def test_flat_series_breaking_is_infinite_anomaly():
    # A perfectly flat window that then breaks is a definite anomaly.
    scores = rolling_zscores([7, 7, 7, 7, 99], window=4)
    assert scores[4] == float("inf")


def test_spike_detected():
    values = [10.0] * 30 + [10.0, 100.0]   # a clear spike at the end
    anomalies = detect_anomalies(values, window=20, threshold=3.0)
    assert any(a.direction == "spike" for a in anomalies)
    assert anomalies[-1].value == 100.0


def test_drop_detected():
    values = [50.0] * 30 + [50.0, 0.0]
    anomalies = detect_anomalies(values, window=20, threshold=3.0)
    assert any(a.direction == "drop" for a in anomalies)


def test_no_anomalies_in_stable_series():
    # Small uniform jitter, no big deviations.
    values = [100.0 + (i % 3) for i in range(100)]
    assert detect_anomalies(values, window=20, threshold=4.0) == []


def test_threshold_controls_sensitivity():
    values = [10.0] * 30 + [16.0]
    strict = detect_anomalies(values, window=20, threshold=10.0)
    loose = detect_anomalies(values, window=20, threshold=2.0)
    assert len(loose) >= len(strict)


def test_zscore_sign_matches_direction():
    values = [20.0] * 25 + [80.0]
    a = detect_anomalies(values, window=20, threshold=3.0)[0]
    assert a.zscore > 0 and a.direction == "spike"


def test_anomaly_str_renders():
    values = [10.0] * 25 + [90.0]
    text = str(detect_anomalies(values, window=20, threshold=3.0)[0])
    assert "spike" in text
    assert "z=" in text
