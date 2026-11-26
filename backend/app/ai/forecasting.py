"""Daily energy demand forecasting with a simple seasonal fallback."""
from __future__ import annotations

from datetime import timedelta
import numpy as np
import pandas as pd


def _make_features(series: pd.Series) -> pd.DataFrame:
    frame = pd.DataFrame({"y": series.astype(float)})
    frame["day_index"] = np.arange(len(frame))
    frame["weekday"] = frame.index.dayofweek
    frame["month"] = frame.index.month
    frame["lag_1"] = frame["y"].shift(1)
    frame["lag_7"] = frame["y"].shift(7)
    frame["rolling_7"] = frame["y"].shift(1).rolling(7, min_periods=3).mean()
    return frame.dropna()


def forecast_daily(rows: list[dict], horizon_days: int = 7) -> dict:
    frame = pd.DataFrame(rows)
    if frame.empty:
        return {"model": "seasonal_baseline", "predictions": [], "metrics": None, "note": "No readings available."}
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert("Asia/Colombo").dt.tz_localize(None)
    daily = frame.set_index("timestamp")["energy_kwh"].resample("D").sum().asfreq("D")
    daily = daily.interpolate(limit_direction="both").clip(lower=0)
    if len(daily) == 0:
        return {"model": "seasonal_baseline", "predictions": [], "metrics": None, "note": "No valid daily measurements."}

    model_name = "7-day seasonal baseline"
    metrics = None
    predictions: list[dict] = []
    values = daily.to_list()
    dates = list(daily.index)

    # Use a chronological holdout. With shorter histories, use a transparent baseline.
    try:
        from sklearn.ensemble import RandomForestRegressor
        feature_frame = _make_features(daily)
        if len(feature_frame) >= 20:
            split = max(10, int(len(feature_frame) * 0.8))
            train = feature_frame.iloc[:split]
            test = feature_frame.iloc[split:]
            model = RandomForestRegressor(
                n_estimators=120, max_depth=6, min_samples_leaf=2,
                random_state=42, n_jobs=1
            )
            model.fit(train.drop(columns="y"), train["y"])
            if not test.empty:
                predicted_test = model.predict(test.drop(columns="y"))
                actual_test = test["y"].to_numpy()
                metrics = {
                    "mae": round(float(np.mean(np.abs(actual_test - predicted_test))), 3),
                    "rmse": round(float(np.sqrt(np.mean((actual_test - predicted_test) ** 2))), 3),
                    "test_observations": int(len(test)),
                }
            model.fit(feature_frame.drop(columns="y"), feature_frame["y"])
            history = daily.copy()
            for step in range(horizon_days):
                next_date = history.index[-1] + timedelta(days=1)
                values_now = history.to_list()
                lag1 = values_now[-1]
                lag7 = values_now[-7] if len(values_now) >= 7 else float(np.mean(values_now))
                rolling = float(np.mean(values_now[-7:]))
                x = pd.DataFrame([{
                    "day_index": len(history), "weekday": next_date.dayofweek,
                    "month": next_date.month, "lag_1": lag1,
                    "lag_7": lag7, "rolling_7": rolling,
                }])
                prediction = max(0.0, float(model.predict(x)[0]))
                history.loc[next_date] = prediction
                predictions.append({"date": next_date.date().isoformat(), "predicted_kwh": round(prediction, 3)})
            model_name = "Random Forest Regressor"
        else:
            raise ValueError("Not enough observations for the ML model")
    except Exception:
        recent = values[-7:] if values else [0.0]
        average = float(np.mean(recent))
        for step in range(horizon_days):
            next_date = dates[-1] + timedelta(days=step + 1)
            weekday_values = [v for d, v in zip(dates, values) if d.dayofweek == next_date.dayofweek]
            prediction = float(np.mean(weekday_values[-4:])) if len(weekday_values) >= 2 else average
            predictions.append({"date": next_date.date().isoformat(), "predicted_kwh": round(max(0.0, prediction), 3)})

    return {
        "model": model_name,
        "predictions": predictions,
        "metrics": metrics,
        "history_days": int(len(daily)),
        "note": "Predictions are estimates. Accuracy depends on data quantity, quality and stability.",
    }
