"""EcoMind AI - FastAPI application."""
from __future__ import annotations

import csv
import io
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .ai.anomaly import detect_anomalies
from .ai.forecasting import forecast_daily
from .ai.fuzzy_engine import analyse_energy
from .database import get_connection, init_db
from .schemas import (
    ApplianceCreate, AppliancePresetCreate, ForecastRequest, ReadingCreate,
    ReviewRequest, SriLankaBillingRequest, RegionUpdate, TariffUpdate,
)
from .regional import (
    APPLIANCE_PRESETS, BUILDING_TYPES, DEFAULT_REGION_SETTINGS, LANGUAGES,
    PROVINCES_AND_DISTRICTS, UTILITY_PROVIDERS,
)
from .tariff_engine import estimate_sri_lanka_bill, get_sri_lanka_tariff_catalog

APP_VERSION = "1.1.0"
CURRENCY = "LKR"
SRI_LANKA_TZ = ZoneInfo("Asia/Colombo")
DEFAULT_SLABS = [
    {"lower_kwh": 0, "upper_kwh": 100, "rate_per_kwh": 10, "label": "0–100 kWh"},
    {"lower_kwh": 100, "upper_kwh": 200, "rate_per_kwh": 15, "label": "101–200 kWh"},
    {"lower_kwh": 200, "upper_kwh": None, "rate_per_kwh": 20, "label": "Above 200 kWh"},
]

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    _seed_demo_data()
    yield


app = FastAPI(
    title="EcoMind AI API",
    description="Energy analytics, forecasting, anomaly detection and fuzzy decision support.",
    version=APP_VERSION,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _seed_demo_data() -> None:
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) AS n FROM readings").fetchone()["n"]
        if count == 0:
            today = datetime.now(SRI_LANKA_TZ).date()
            rows = []
            for offset in range(89, -1, -1):
                day = today - timedelta(days=offset)
                weekday_factor = 1.15 if day.weekday() < 5 else 0.88
                seasonal_factor = 1.0 + 0.08 * __import__("math").sin(offset / 9)
                trend_factor = 1.0 + (89 - offset) * 0.0015
                energy = (5.0 * weekday_factor * seasonal_factor * trend_factor)
                if offset in (24, 61):
                    energy *= 1.85  # synthetic anomalies for the demo dataset
                local_noon = datetime(day.year, day.month, day.day, 12, 0, tzinfo=SRI_LANKA_TZ)
                rows.append((local_noon.astimezone(timezone.utc).isoformat(), round(energy, 3), "synthetic_demo"))
            conn.executemany(
                "INSERT OR IGNORE INTO readings(timestamp, energy_kwh, source) VALUES (?, ?, ?)", rows
            )
        appliance_count = conn.execute("SELECT COUNT(*) AS n FROM appliances").fetchone()["n"]
        if appliance_count == 0:
            appliances = [
                ("Ceiling fans", "Cooling", 60, 3, 8.0, 1),
                ("Refrigerator", "Kitchen", 150, 1, 10.0, 0),
                ("LED bulbs", "Lighting", 9, 8, 5.0, 1),
                ("Rice cooker", "Kitchen", 700, 1, 1.0, 1),
                ("Electric kettle", "Kitchen", 1500, 1, 0.2, 1),
                ("Television", "Electronics", 100, 1, 4.0, 1),
                ("Wi-Fi router", "Electronics", 12, 1, 24.0, 0),
            ]
            conn.executemany(
                "INSERT INTO appliances(name, category, power_watts, quantity, hours_per_day, flexible_schedule) VALUES (?, ?, ?, ?, ?, ?)",
                appliances,
            )
        slab_count = conn.execute("SELECT COUNT(*) AS n FROM tariff_slabs").fetchone()["n"]
        if slab_count == 0:
            conn.executemany(
                "INSERT INTO tariff_slabs(lower_kwh, upper_kwh, rate_per_kwh, label) VALUES (?, ?, ?, ?)",
                [(s["lower_kwh"], s["upper_kwh"], s["rate_per_kwh"], s["label"]) for s in DEFAULT_SLABS],
            )
        conn.execute(
            "INSERT OR IGNORE INTO app_settings(setting_key, setting_value) VALUES ('currency', ?)",
            (CURRENCY,),
        )
        for key, value in DEFAULT_REGION_SETTINGS.items():
            conn.execute(
                "INSERT OR IGNORE INTO app_settings(setting_key, setting_value) VALUES (?, ?)",
                (f"region_{key}", str(value)),
            )
        conn.commit()


def _get_readings(limit: int | None = None) -> list[dict[str, Any]]:
    query = "SELECT timestamp, energy_kwh, source FROM readings ORDER BY timestamp ASC"
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    result = [dict(row) for row in rows]
    return result[-limit:] if limit else result


def _get_slabs() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT lower_kwh, upper_kwh, rate_per_kwh, label FROM tariff_slabs ORDER BY lower_kwh ASC"
        ).fetchall()
    return [dict(row) for row in rows]


def _get_currency() -> str:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT setting_value FROM app_settings WHERE setting_key = 'currency'"
        ).fetchone()
    return str(row["setting_value"]) if row else CURRENCY


def _get_region_settings() -> dict[str, str]:
    settings = dict(DEFAULT_REGION_SETTINGS)
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT setting_key, setting_value FROM app_settings WHERE setting_key LIKE 'region_%'"
        ).fetchall()
    for row in rows:
        key = row["setting_key"][7:]
        if key in settings:
            settings[key] = row["setting_value"]
    return settings


def _save_region_settings(values: dict[str, str]) -> None:
    with get_connection() as conn:
        for key, value in values.items():
            conn.execute(
                "INSERT INTO app_settings(setting_key, setting_value) VALUES (?, ?) "
                "ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value",
                (f"region_{key}", str(value)),
            )
        conn.execute(
            "INSERT INTO app_settings(setting_key, setting_value) VALUES ('currency', 'LKR') "
            "ON CONFLICT(setting_key) DO UPDATE SET setting_value='LKR'"
        )
        conn.commit()


def _estimate_bill(consumption_kwh: float) -> dict[str, Any]:
    region = _get_region_settings()
    return estimate_sri_lanka_bill(
        consumption_kwh=consumption_kwh,
        customer_category=region.get("customer_category", "domestic"),
        tariff_mode="block",
        billing_days=30,
        utility_provider=region.get("utility_provider", "CEB"),
    )


@app.get("/")
def root() -> dict[str, str]:
    return {"project": "EcoMind AI", "version": APP_VERSION, "status": "running", "docs": "/docs"}


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "service": "EcoMind AI API", "version": APP_VERSION}


@app.get("/api/analytics/summary")
def analytics_summary() -> dict[str, Any]:
    readings = _get_readings()
    if not readings:
        raise HTTPException(status_code=404, detail="No energy readings found.")
    import pandas as pd
    frame = pd.DataFrame(readings)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert("Asia/Colombo")
    frame["day"] = frame["timestamp"].dt.date
    daily = frame.groupby("day", as_index=False)["energy_kwh"].sum().sort_values("day")
    last_30 = daily.tail(30)
    previous_30 = daily.iloc[-60:-30]
    total_30 = float(last_30["energy_kwh"].sum())
    previous_total = float(previous_30["energy_kwh"].sum()) if not previous_30.empty else total_30
    change = ((total_30 - previous_total) / previous_total * 100) if previous_total else 0.0
    bill = _estimate_bill(total_30)
    with get_connection() as conn:
        anomaly_count = conn.execute("SELECT COUNT(*) AS n FROM anomalies WHERE status = 'needs_review'").fetchone()["n"]
        appliance_count = conn.execute("SELECT COUNT(*) AS n FROM appliances").fetchone()["n"]
    return {
        "period_label": "Last 30 days",
        "total_consumption_kwh": round(total_30, 2),
        "daily_average_kwh": round(float(last_30["energy_kwh"].mean()), 2),
        "previous_period_kwh": round(previous_total, 2),
        "period_change_percent": round(change, 1),
        "estimated_monthly_cost": bill["estimated_total"],
        "currency": bill["currency"],
        "pending_anomalies": int(anomaly_count),
        "appliance_count": int(appliance_count),
        "daily_history": [
            {"date": str(row.day), "energy_kwh": round(float(row.energy_kwh), 2)}
            for row in last_30.itertuples()
        ],
        "tariff_is_demo": False,
        "country": "Sri Lanka",
        "timezone": "Asia/Colombo",
    }


@app.get("/api/energy/readings")
def list_readings(limit: int = Query(default=90, ge=1, le=5000)) -> dict[str, Any]:
    all_readings = _get_readings()
    return {"items": all_readings[-limit:], "count": min(limit, len(all_readings))}


@app.post("/api/energy/readings")
def create_reading(payload: ReadingCreate) -> dict[str, Any]:
    timestamp = payload.timestamp.astimezone(timezone.utc).isoformat() if payload.timestamp.tzinfo else payload.timestamp.replace(tzinfo=SRI_LANKA_TZ).astimezone(timezone.utc).isoformat()
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO readings(timestamp, energy_kwh, source) VALUES (?, ?, 'manual')",
                (timestamp, payload.energy_kwh),
            )
            conn.commit()
    except Exception as exc:
        if "UNIQUE" in str(exc):
            raise HTTPException(status_code=409, detail="A reading already exists for that timestamp.") from exc
        raise
    return {"message": "Energy reading saved.", "timestamp": timestamp, "energy_kwh": payload.energy_kwh}


@app.post("/api/energy/import")
async def import_readings(file: UploadFile = File(...)) -> dict[str, Any]:
    filename = (file.filename or "").lower()
    if not filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file.")
    raw = await file.read()
    if len(raw) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="CSV file must be smaller than 8 MB.")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames or not {"timestamp", "energy_kwh"}.issubset(set(reader.fieldnames)):
            raise HTTPException(status_code=422, detail="CSV must contain timestamp and energy_kwh columns.")
        rows = []
        rejected = 0
        for row in reader:
            try:
                dt = datetime.fromisoformat(row["timestamp"].strip().replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=SRI_LANKA_TZ)
                value = float(row["energy_kwh"])
                if value < 0 or value > 1_000_000:
                    raise ValueError("energy_kwh out of accepted range")
                rows.append((dt.astimezone(timezone.utc).isoformat(), value, "csv_upload"))
            except (ValueError, TypeError, AttributeError):
                rejected += 1
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Could not decode CSV as UTF-8.") from exc
    if not rows:
        raise HTTPException(status_code=422, detail="No valid readings found in the uploaded CSV.")
    with get_connection() as conn:
        before = conn.total_changes
        conn.executemany(
            "INSERT OR IGNORE INTO readings(timestamp, energy_kwh, source) VALUES (?, ?, ?)", rows
        )
        inserted = conn.total_changes - before
        conn.commit()
    return {"message": "CSV import completed.", "inserted": inserted, "duplicates": len(rows) - inserted, "rejected": rejected}


@app.get("/api/appliances")
def list_appliances() -> dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM appliances ORDER BY name").fetchall()
    items = [dict(row) for row in rows]
    for item in items:
        item["flexible_schedule"] = bool(item["flexible_schedule"])
        item["estimated_daily_kwh"] = round(item["power_watts"] * item["quantity"] * item["hours_per_day"] / 1000, 3)
    return {"items": items, "count": len(items)}


@app.post("/api/appliances")
def create_appliance(payload: ApplianceCreate) -> dict[str, Any]:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO appliances(name, category, power_watts, quantity, hours_per_day, flexible_schedule) VALUES (?, ?, ?, ?, ?, ?)",
            (payload.name, payload.category, payload.power_watts, payload.quantity, payload.hours_per_day, int(payload.flexible_schedule)),
        )
        conn.commit()
    return {"id": cursor.lastrowid, "message": "Appliance created."}


@app.get("/api/region")
def get_region() -> dict[str, Any]:
    return {
        "settings": _get_region_settings(),
        "country": "Sri Lanka",
        "currency": "LKR",
        "timezone": "Asia/Colombo",
        "utility_providers": UTILITY_PROVIDERS,
        "provinces_and_districts": PROVINCES_AND_DISTRICTS,
        "building_types": BUILDING_TYPES,
        "languages": LANGUAGES,
        "consumer_categories": [
            {"value": "domestic", "label": "Domestic D-1"},
            {"value": "general_purpose", "label": "General Purpose GP-1 (low voltage)"},
        ],
        "tariff_modes": [
            {"value": "block", "label": "Domestic block / volume tariff"},
            {"value": "tou", "label": "Domestic optional Time-of-Use"},
        ],
    }


@app.put("/api/region")
def update_region(payload: RegionUpdate) -> dict[str, Any]:
    if payload.province and payload.province not in PROVINCES_AND_DISTRICTS:
        raise HTTPException(status_code=422, detail="Select a valid Sri Lankan province.")
    if payload.district:
        if not payload.province or payload.district not in PROVINCES_AND_DISTRICTS.get(payload.province, []):
            raise HTTPException(status_code=422, detail="The selected district does not belong to the selected province.")
    if payload.building_type not in {item["value"] for item in BUILDING_TYPES}:
        raise HTTPException(status_code=422, detail="Select a valid building type.")
    if payload.customer_category == "general_purpose" and payload.tariff_mode == "tou":
        raise HTTPException(status_code=422, detail="The configured ToU profile is for domestic customers.")
    values = payload.model_dump()
    _save_region_settings(values)
    return {"message": "Sri Lanka workspace profile updated.", "settings": _get_region_settings()}


@app.get("/api/tariffs")
def get_tariff() -> dict[str, Any]:
    catalog = get_sri_lanka_tariff_catalog()
    region = _get_region_settings()
    catalog["workspace_settings"] = region
    catalog["is_demo"] = False
    return catalog


@app.post("/api/billing/estimate")
def estimate_bill(payload: SriLankaBillingRequest) -> dict[str, Any]:
    region = _get_region_settings()
    try:
        return estimate_sri_lanka_bill(
            consumption_kwh=payload.consumption_kwh,
            customer_category=payload.customer_category or region.get("customer_category", "domestic"),
            tariff_mode=payload.tariff_mode or region.get("tariff_mode", "block"),
            billing_days=payload.billing_days,
            utility_provider=payload.utility_provider or region.get("utility_provider", "CEB"),
            day_kwh=payload.day_kwh,
            peak_kwh=payload.peak_kwh,
            offpeak_kwh=payload.offpeak_kwh,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/appliances/presets")
def get_appliance_presets() -> dict[str, Any]:
    return {
        "items": APPLIANCE_PRESETS,
        "notice": "Wattages and operating hours are illustrative planning values. Check each appliance's nameplate and measured usage.",
    }


@app.post("/api/appliances/from-preset")
def create_appliance_from_preset(payload: AppliancePresetCreate) -> dict[str, Any]:
    preset = next((item for item in APPLIANCE_PRESETS if item["id"] == payload.preset_id), None)
    if preset is None:
        raise HTTPException(status_code=404, detail="Appliance preset not found.")
    flexible = preset["flexible_schedule"] if payload.flexible_schedule is None else payload.flexible_schedule
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO appliances(name, category, power_watts, quantity, hours_per_day, flexible_schedule) VALUES (?, ?, ?, ?, ?, ?)",
            (preset["name"], preset["category"], preset["power_watts"], payload.quantity, payload.hours_per_day, int(flexible)),
        )
        conn.commit()
    return {"id": cursor.lastrowid, "message": "Sri Lankan appliance preset added. Edit the rated power and usage to match the actual appliance."}


@app.post("/api/forecast/run")
def run_forecast(payload: ForecastRequest) -> dict[str, Any]:
    result = forecast_daily(_get_readings(), payload.horizon_days)
    with get_connection() as conn:
        conn.executemany(
            "INSERT INTO forecasts(forecast_date, predicted_kwh, model_name) VALUES (?, ?, ?)",
            [(item["date"], item["predicted_kwh"], result["model"]) for item in result["predictions"]],
        )
        conn.commit()
    return result


@app.post("/api/anomalies/detect")
def run_anomaly_detection() -> dict[str, Any]:
    result = detect_anomalies(_get_readings())
    with get_connection() as conn:
        for item in result["anomalies"]:
            conn.execute(
                "INSERT INTO anomalies(timestamp, energy_kwh, expected_kwh, score, method, status) VALUES (?, ?, ?, ?, ?, 'needs_review') ON CONFLICT(timestamp, method) DO UPDATE SET energy_kwh=excluded.energy_kwh, expected_kwh=excluded.expected_kwh, score=excluded.score",
                (item["timestamp"], item["energy_kwh"], item["expected_kwh"], item["score"], item["method"]),
            )
        conn.commit()
    return result


@app.get("/api/anomalies")
def list_anomalies(limit: int = Query(default=20, ge=1, le=200)) -> dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM anomalies ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
    return {"items": [dict(row) for row in rows], "count": len(rows)}


@app.patch("/api/anomalies/{anomaly_id}")
def review_anomaly(anomaly_id: int, payload: ReviewRequest) -> dict[str, str]:
    with get_connection() as conn:
        cursor = conn.execute("UPDATE anomalies SET status = ? WHERE id = ?", (payload.status, anomaly_id))
        conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Anomaly not found.")
    return {"message": "Anomaly status updated."}


@app.post("/api/advisor/analyse")
def analyse_advisor() -> dict[str, Any]:
    import pandas as pd
    readings = _get_readings()
    if len(readings) < 7:
        raise HTTPException(status_code=422, detail="Add at least seven days of readings before running the advisor.")
    frame = pd.DataFrame(readings)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert("Asia/Colombo")
    frame["day"] = frame["timestamp"].dt.date
    daily = frame.groupby("day")["energy_kwh"].sum().sort_index()
    current = daily.tail(30)
    previous = daily.iloc[-60:-30]
    current_avg = float(current.mean())
    baseline = float(previous.mean()) if not previous.empty else float(daily.median())
    baseline = max(baseline, 0.01)
    consumption_ratio = max(0.0, min(1.0, (current_avg / baseline - 0.7) / 0.8))
    monthly_cost = _estimate_bill(float(current.sum()))["estimated_total"]
    cost_ratio = max(0.0, min(1.0, monthly_cost / 30000.0))
    anomaly_result = detect_anomalies(readings)
    anomaly_risk = max(0.0, min(1.0, len(anomaly_result["anomalies"]) / 5.0))
    fuzzy = analyse_energy(consumption_ratio, cost_ratio, anomaly_risk)

    recommendations = []
    if consumption_ratio >= 0.55:
        recommendations.append({
            "title": "Review the recent consumption increase",
            "priority": "high",
            "description": "Compare recent daily readings with the previous period and identify changes in occupancy or appliance use.",
            "evidence": f"Recent daily average: {current_avg:.2f} kWh; previous baseline: {baseline:.2f} kWh.",
        })
    if anomaly_result["anomalies"]:
        recommendations.append({
            "title": "Investigate unusual meter readings",
            "priority": "high",
            "description": "Review the flagged dates, confirm the meter data, and check whether unusual operating conditions occurred.",
            "evidence": f"The anomaly detector identified {len(anomaly_result['anomalies'])} unusual daily reading(s).",
        })
    recommendations.append({
        "title": "Review flexible appliance schedules",
        "priority": "medium",
        "description": "Check whether flexible activities can be moved to a lower-cost tariff period without affecting required use.",
        "evidence": "This is a planning suggestion; a schedule optimizer and a verified time-of-use tariff are needed to quantify savings.",
    })
    with get_connection() as conn:
        conn.execute("DELETE FROM recommendations")
        conn.executemany(
            "INSERT INTO recommendations(title, description, priority, evidence) VALUES (?, ?, ?, ?)",
            [(r["title"], r["description"], r["priority"], r["evidence"]) for r in recommendations],
        )
        conn.commit()
    return {
        "fuzzy_analysis": fuzzy,
        "recommendations": recommendations,
        "indicators": {
            "recent_daily_average_kwh": round(current_avg, 2),
            "baseline_daily_average_kwh": round(baseline, 2),
            "estimated_30_day_cost": monthly_cost,
            "anomalies_detected": len(anomaly_result["anomalies"]),
        },
        "notice": "Decision support only. Recommendations depend on the quality of the uploaded data and configured tariff.",
    }


@app.get("/api/recommendations")
def list_recommendations() -> dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM recommendations ORDER BY id DESC").fetchall()
    return {"items": [dict(row) for row in rows], "count": len(rows)}
