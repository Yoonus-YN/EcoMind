import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))


@pytest.fixture
def client(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import app.database as database
    from app.main import app

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test_ecomind.db")
    with TestClient(app) as test_client:
        yield test_client


def test_health_and_summary_endpoints(client):
    assert client.get("/api/health").status_code == 200
    response = client.get("/api/analytics/summary")
    assert response.status_code == 200
    assert response.json()["total_consumption_kwh"] > 0


def test_forecast_and_advisor_endpoints(client):
    forecast = client.post("/api/forecast/run", json={"horizon_days": 5})
    assert forecast.status_code == 200
    assert len(forecast.json()["predictions"]) == 5

    advisor = client.post("/api/advisor/analyse")
    assert advisor.status_code == 200
    assert advisor.json()["fuzzy_analysis"]["priority"] in {"low", "medium", "high"}


def test_sri_lanka_domestic_bill_calculation(client):
    response = client.post("/api/billing/estimate", json={
        "consumption_kwh": 250,
        "customer_category": "domestic",
        "tariff_mode": "block",
        "billing_days": 30,
        "utility_provider": "CEB",
    })
    assert response.status_code == 200
    result = response.json()
    assert result["currency"] == "LKR"
    assert result["estimated_total"] == 15350.00
    assert result["effective_from"] == "2026-05-11"
    assert "not an official" in result["tariff_notice"]


def test_sri_lanka_tou_and_gp1_profiles(client):
    tou = client.post("/api/billing/estimate", json={
        "customer_category": "domestic", "tariff_mode": "tou",
        "day_kwh": 80, "peak_kwh": 20, "offpeak_kwh": 50,
        "utility_provider": "LECO", "billing_days": 30,
    })
    assert tou.status_code == 200
    assert tou.json()["estimated_total"] == 10030.00
    assert tou.json()["utility_provider"] == "LECO"

    gp = client.post("/api/billing/estimate", json={
        "consumption_kwh": 100, "customer_category": "general_purpose",
        "tariff_mode": "block", "utility_provider": "CEB",
    })
    assert gp.status_code == 200
    assert gp.json()["estimated_total"] == 3200.00


def test_sri_lanka_region_and_appliance_presets(client):
    region = client.get("/api/region")
    assert region.status_code == 200
    assert region.json()["currency"] == "LKR"
    assert region.json()["timezone"] == "Asia/Colombo"
    assert "North Central Province" in region.json()["provinces_and_districts"]

    presets = client.get("/api/appliances/presets")
    assert presets.status_code == 200
    assert any(item["id"] == "rice_cooker" for item in presets.json()["items"])

    saved = client.put("/api/region", json={
        "utility_provider": "LECO", "province": "North Central Province",
        "district": "Anuradhapura", "building_type": "household",
        "customer_category": "domestic", "tariff_mode": "block", "language": "ta",
    })
    assert saved.status_code == 200
    assert client.get("/api/region").json()["settings"]["utility_provider"] == "LECO"


def test_csv_import_and_tariff_update(client):
    sample = ROOT / "data" / "sample" / "demo_readings.csv"
    with sample.open("rb") as file_handle:
        imported = client.post(
            "/api/energy/import",
            files={"file": ("demo_readings.csv", file_handle, "text/csv")},
        )
    assert imported.status_code == 200
    assert imported.json()["inserted"] == 20

    tariff = client.get("/api/tariffs")
    assert tariff.status_code == 200
    assert tariff.json()["currency"] == "LKR"
    assert tariff.json()["effective_from"] == "2026-05-11"
