"""
Anomaly Detection for Prescription Patterns.
Flags providers with unusual prescribing volumes using Z-score analysis.
"""
import logging
import numpy as np
from datetime import datetime
from typing import Dict, List

logger = logging.getLogger("PrescriptionAnomaly")


class PrescriptionAnomalyDetector:
    def __init__(self, std_threshold: float = 2.0):
        self.threshold = std_threshold

    def detect_cost_anomalies(self, costs: List[float]) -> List[Dict]:
        if len(costs) < 10:
            return []
        arr = np.array(costs)
        mean, std = np.mean(arr), np.std(arr)
        if std == 0:
            return []
        anomalies = []
        for i, cost in enumerate(arr):
            z = (cost - mean) / std
            if abs(z) > self.threshold:
                anomalies.append({
                    "index": i, "value": round(float(cost), 2),
                    "z_score": round(float(z), 2), "mean": round(float(mean), 2),
                    "severity": "CRITICAL" if abs(z) > 3.0 else "WARNING",
                    "detected_at": datetime.utcnow().isoformat(),
                })
        logger.info("Found %d anomalies in %d records", len(anomalies), len(costs))
        return anomalies

    def detect_volume_spikes(self, daily_counts: List[int], lookback: int = 30) -> List[Dict]:
        if len(daily_counts) < lookback:
            return []
        counts = np.array(daily_counts)
        anomalies = []
        for i in range(lookback, len(counts)):
            window = counts[i - lookback:i]
            m, s = np.mean(window), np.std(window)
            if s == 0:
                continue
            z = (counts[i] - m) / s
            if abs(z) > self.threshold:
                anomalies.append({
                    "day_index": i, "count": int(counts[i]),
                    "z_score": round(float(z), 2),
                    "direction": "spike" if z > 0 else "drop",
                    "severity": "CRITICAL" if abs(z) > 3.0 else "WARNING",
                })
        return anomalies
