"""Daily energy anomaly detection."""
from __future__ import annotations
import numpy as np
import pandas as pd


def detect_anomalies(rows: list[dict]) -> dict:
    frame = pd.DataFrame(rows)
    if frame.empty:
        return {"method": "robust_z_score", "anomalies": [], "note": "No readings available."}
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert("Asia/Colombo").dt.tz_localize(None)
    daily = frame.set_index("timestamp")["energy_kwh"].resample("D").sum().dropna()
    if len(daily) < 7:
        return {"method": "robust_z_score", "anomalies": [], "note": "At least seven daily observations are required."}

    values = daily.to_numpy(dtype=float)
    median = float(np.median(values))
    mad = float(np.median(np.abs(values - median)))
    scale = 1.4826 * mad if mad > 1e-9 else float(np.std(values))
    scale = max(scale, 1e-6)
    scores = np.abs(values - median) / scale
    flags = scores >= 3.5
    method = "robust_z_score"

    # Isolation Forest supplements the robust statistical check when there is enough data.
    if len(values) >= 20:
        try:
            from sklearn.ensemble import IsolationForest
            detector = IsolationForest(contamination="auto", random_state=42, n_estimators=100)
            iso_flags = detector.fit_predict(values.reshape(-1, 1)) == -1
            flags = flags | (iso_flags & (scores >= 3.0))
            method = "robust_z_score + Isolation Forest"
        except Exception:
            pass

    anomalies = []
    for date_value, value, score, flagged in zip(daily.index, values, scores, flags):
        if bool(flagged):
            anomalies.append({
                "timestamp": date_value.date().isoformat(),
                "energy_kwh": round(float(value), 3),
                "expected_kwh": round(median, 3),
                "score": round(float(score), 3),
                "method": method,
                "status": "needs_review",
            })
    return {
        "method": method,
        "anomalies": anomalies,
        "baseline_median_kwh": round(median, 3),
        "note": "An anomaly is an unusual measurement, not proof of an equipment fault.",
    }
