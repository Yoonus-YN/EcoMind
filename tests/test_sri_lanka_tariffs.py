import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.tariff_engine import estimate_sri_lanka_bill


def test_domestic_low_use_bands():
    first = estimate_sri_lanka_bill(consumption_kwh=30)
    assert first["energy_charge"] == 150.0
    assert first["fixed_charge"] == 80.0
    assert first["estimated_total"] == 230.0

    second = estimate_sri_lanka_bill(consumption_kwh=60)
    assert second["energy_charge"] == 420.0
    assert second["fixed_charge"] == 210.0
    assert second["estimated_total"] == 630.0


def test_domestic_medium_and_high_use_categories():
    medium = estimate_sri_lanka_bill(consumption_kwh=100)
    assert medium["energy_charge"] == 1720.0
    assert medium["fixed_charge"] == 1000.0
    assert medium["estimated_total"] == 2720.0

    high = estimate_sri_lanka_bill(consumption_kwh=250)
    assert high["energy_charge"] == 12850.0
    assert high["fixed_charge"] == 2500.0
    assert high["estimated_total"] == 15350.0


def test_billing_period_scales_domestic_thresholds():
    result = estimate_sri_lanka_bill(consumption_kwh=20, billing_days=15)
    assert result["energy_charge"] == 120.0
    assert result["fixed_charge"] == 210.0


def test_domestic_tou_estimate():
    result = estimate_sri_lanka_bill(
        tariff_mode="tou", day_kwh=80, peak_kwh=20, offpeak_kwh=50,
        utility_provider="LECO",
    )
    assert result["energy_charge"] == 7530.0
    assert result["fixed_charge"] == 2500.0
    assert result["estimated_total"] == 10030.0
    assert result["utility_provider"] == "LECO"


def test_general_purpose_gp1_volume_differentiated_rate():
    low = estimate_sri_lanka_bill(consumption_kwh=100, customer_category="general_purpose")
    assert low["energy_charge"] == 2700.0
    assert low["fixed_charge"] == 500.0
    assert low["estimated_total"] == 3200.0

    high = estimate_sri_lanka_bill(consumption_kwh=200, customer_category="general_purpose")
    assert high["energy_charge"] == 7200.0
    assert high["fixed_charge"] == 1600.0
    assert high["estimated_total"] == 8800.0
