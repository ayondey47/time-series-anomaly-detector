# Time-Series Anomaly Detector

[![tests](https://github.com/ayondey47/time-series-anomaly-detector/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/time-series-anomaly-detector/actions/workflows/tests.yml)

A dependency-free anomaly detector for time-series metrics — daily transaction
volume, login counts, API latency, sensor readings. It flags the **spikes and
drops** that signal a fraud burst, an outage, or a broken data pipeline.

Each point is scored with a **rolling z-score** against the mean and standard
deviation of the *preceding* window (a trailing window — no lookahead). Points
whose z-score magnitude exceeds a threshold are reported with their direction.

A trailing window adapts to gradual trends and seasonality far better than one
global mean, while staying simple and explainable. A flat window that suddenly
breaks is treated as a definite (infinite-z) anomaly rather than an undefined
one — important for catching, say, a dormant account that suddenly activates.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/time-series-anomaly-detector.git
cd time-series-anomaly-detector
```

## Usage

```bash
python cli.py sample_data/daily_volume.csv --value-col volume --label-col date \
    --window 20 --threshold 3
```

```
Found 4 anomaly(ies) in 120 points:

  [^ spike] index 60: value=1,660.00 (z=+11.69) [2025-03-02]
  [v drop] index 95: value=518.00 (z=-8.55) [2025-04-06]
  ...
```

Exit code is `1` when anomalies are found, so it can drive an alert.

## Library use

```python
from tsanomaly import detect_anomalies, rolling_zscores

scores = rolling_zscores(values, window=20)
for a in detect_anomalies(values, window=20, threshold=3.0):
    print(a.index, a.value, a.zscore, a.direction)
```

## Tuning

- **window** — how much recent history defines "normal" (larger = smoother,
  slower to react).
- **threshold** — z-score cutoff; 3.0 is a common default (~0.3% of normal
  points under a normal distribution). Lower it to catch subtler shifts.

## Tests

```bash
python -m pytest
```

10 tests cover the rolling z-score math, the warm-up window, zero-variance
handling (matching value vs. a break), spike/drop detection, threshold
sensitivity, and a stable series producing no anomalies.

## License

MIT — see [LICENSE](LICENSE).
