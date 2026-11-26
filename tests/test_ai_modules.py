import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ai.fuzzy_engine import analyse_energy
from app.ai.forecasting import forecast_daily
from app.ai.anomaly import detect_anomalies


def test_fuzzy_engine_returns_valid_priority():
    result = analyse_energy(0.9, 0.95, 0.9)
    assert result["priority"] in {"low", "medium", "high"}
    assert 0 <= result["score"] <= 1
    assert "fired_rules" in result


def test_forecast_produces_requested_horizon():
    rows = []
    from datetime import date, timedelta
    start = date(2026, 1, 1)
    for index in range(45):
        rows.append({"timestamp": (start + timedelta(days=index)).isoformat() + "T12:00:00+00:00", "energy_kwh": 10 + (index % 7) * 0.4})
    result = forecast_daily(rows, 5)
    assert len(result["predictions"]) == 5
    assert all(item["predicted_kwh"] >= 0 for item in result["predictions"])


def test_anomaly_detector_handles_small_series():
    rows = []
    from datetime import date, timedelta
    start = date(2026, 1, 1)
    for index in range(12):
        value = 12.0 if index != 8 else 28.0
        rows.append({"timestamp": (start + timedelta(days=index)).isoformat() + "T12:00:00+00:00", "energy_kwh": value})
    result = detect_anomalies(rows)
    assert "anomalies" in result
    assert result["method"]
