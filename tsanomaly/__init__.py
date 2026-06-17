"""Rolling z-score anomaly detection for time-series metrics."""

from .detector import (
    rolling_zscores,
    detect_anomalies,
    Anomaly,
)

__all__ = ["rolling_zscores", "detect_anomalies", "Anomaly"]
__version__ = "1.0.0"
