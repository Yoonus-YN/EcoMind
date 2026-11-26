"""Sri Lankan electricity tariff reference profiles and estimate calculations.

The default values below are transcribed from PUCSL's approved tariff schedule
that took effect on 11 May 2026. PUCSL's 10 November 2026 decision retained the
existing tariff for Q4 2026. Estimates are informational, not official bills.
"""
from __future__ import annotations

from typing import Any

EFFECTIVE_FROM = "2026-05-11"
CONFIRMED_FOR_PERIOD = "2026-Q4"
CURRENCY = "LKR"
SOURCE_URLS = {
    "pucsl_decisions": "https://www.pucsl.gov.lk/end-user-tariff-decisions/",
    "pucsl_tariff_schedule": "https://www.pucsl.gov.lk/wp-content/uploads/2026/05/Annex-2-Approved-Tariff-Tabel_May-2026.pdf",
    "pucsl_november_decision": "https://www.pucsl.gov.lk/press-release-2026-11-10/",
    "leco_tariff": "https://www.leco.lk/pages_e.php?id=86",
    "pucsl_bill_calculator": "https://www.pucsl.gov.lk/calculator/",
}

DOMESTIC_BLOCKS = {
    "low": {
        "label": "Domestic consumption up to 60 kWh/month",
        "fixed_charge": 80.0,
        "fixed_charge_bands": [
            {"max_monthly_kwh": 30, "fixed_charge": 80.0},
            {"max_monthly_kwh": 60, "fixed_charge": 210.0},
        ],
        "blocks": [
            {"lower_kwh": 0, "upper_kwh": 30, "rate_per_kwh": 5.0, "label": "0–30 kWh"},
            {"lower_kwh": 30, "upper_kwh": 60, "rate_per_kwh": 9.0, "label": "31–60 kWh"},
        ],
    },
    "medium": {
        "label": "Domestic consumption above 60 up to 180 kWh/month",
        "fixed_charge_bands": [
            {"max_monthly_kwh": 90, "fixed_charge": 400.0},
            {"max_monthly_kwh": 120, "fixed_charge": 1000.0},
            {"max_monthly_kwh": 180, "fixed_charge": 1500.0},
        ],
        "blocks": [
            {"lower_kwh": 0, "upper_kwh": 60, "rate_per_kwh": 14.0, "label": "0–60 kWh"},
            {"lower_kwh": 60, "upper_kwh": 90, "rate_per_kwh": 20.0, "label": "61–90 kWh"},
            {"lower_kwh": 90, "upper_kwh": 120, "rate_per_kwh": 28.0, "label": "91–120 kWh"},
            {"lower_kwh": 120, "upper_kwh": 180, "rate_per_kwh": 44.0, "label": "121–180 kWh"},
        ],
    },
    "high": {
        "label": "Domestic consumption above 180 kWh/month",
        "fixed_charge": 2500.0,
        "blocks": [
            {"lower_kwh": 0, "upper_kwh": 180, "rate_per_kwh": 32.5, "label": "0–180 kWh (high-use category)"},
            {"lower_kwh": 180, "upper_kwh": None, "rate_per_kwh": 100.0, "label": "Above 180 kWh"},
        ],
    },
}

DOMESTIC_TOU = {
    "name": "Domestic optional Time-of-Use tariff",
    "fixed_charge": 2500.0,
    "periods": [
        {"key": "day_kwh", "label": "Day", "hours": "05:30–18:30", "rate_per_kwh": 47.0},
        {"key": "peak_kwh", "label": "Peak", "hours": "18:30–22:30", "rate_per_kwh": 106.0},
        {"key": "offpeak_kwh", "label": "Off-peak", "hours": "22:30–05:30", "rate_per_kwh": 33.0},
    ],
}

# Low-voltage General Purpose GP-1 category from the same approved PUCSL
# May 2026 schedule. It is a volume-differentiated tariff, not an incremental
# domestic-style block tariff.
GENERAL_PURPOSE_GP1 = {
    "name": "General Purpose GP-1 (400/230 V, contract demand ≤ 42 kVA)",
    "threshold_kwh_per_30_days": 180.0,
    "bands": [
        {"max_monthly_kwh": 180.0, "rate_per_kwh": 27.0, "fixed_charge": 500.0, "label": "Up to 180 kWh/month"},
        {"max_monthly_kwh": None, "rate_per_kwh": 36.0, "fixed_charge": 1600.0, "label": "Above 180 kWh/month"},
    ],
}


def _money(value: float) -> float:
    return round(float(value) + 1e-9, 2)


def _progressive_charge(consumption: float, blocks: list[dict[str, Any]], scale: float) -> tuple[float, list[dict[str, Any]]]:
    remaining = max(0.0, consumption)
    total = 0.0
    lines: list[dict[str, Any]] = []
    for block in blocks:
        lower = float(block["lower_kwh"]) * scale
        upper_raw = block["upper_kwh"]
        upper = float(upper_raw) * scale if upper_raw is not None else None
        available = max(0.0, (upper - lower) if upper is not None else remaining)
        units = min(remaining, available)
        if units > 1e-9:
            rate = float(block["rate_per_kwh"])
            charge = units * rate
            total += charge
            lines.append({
                "label": block["label"],
                "units_kwh": round(units, 3),
                "rate_per_kwh": rate,
                "charge": _money(charge),
            })
            remaining -= units
        if remaining <= 1e-9:
            break
    return total, lines


def estimate_sri_lanka_bill(
    *,
    consumption_kwh: float | None = None,
    customer_category: str = "domestic",
    tariff_mode: str = "block",
    billing_days: int = 30,
    day_kwh: float = 0.0,
    peak_kwh: float = 0.0,
    offpeak_kwh: float = 0.0,
    utility_provider: str = "CEB",
) -> dict[str, Any]:
    """Estimate a Sri Lankan electricity charge using the published reference schedule.

    Domestic block thresholds are adjusted by billing_days / 30, matching the
    PUCSL calculator's published note. Monthly fixed charges are applied at
    the published amount; check the provider's invoice for unusual billing
    cycles, concessions, arrears, taxes, meter rent or other adjustments.
    """
    if billing_days < 1 or billing_days > 90:
        raise ValueError("billing_days must be between 1 and 90")
    if utility_provider not in {"CEB", "LECO"}:
        raise ValueError("utility_provider must be CEB or LECO")
    if customer_category not in {"domestic", "general_purpose"}:
        raise ValueError("Unsupported customer category")

    if tariff_mode == "tou":
        if customer_category != "domestic":
            raise ValueError("The configured time-of-use profile is for domestic customers")
        values = {"day_kwh": day_kwh, "peak_kwh": peak_kwh, "offpeak_kwh": offpeak_kwh}
        if any(value < 0 for value in values.values()):
            raise ValueError("Time-of-use consumption values cannot be negative")
        total_units = sum(values.values())
        lines = []
        energy_charge = 0.0
        for period in DOMESTIC_TOU["periods"]:
            units = float(values[period["key"]])
            charge = units * float(period["rate_per_kwh"])
            energy_charge += charge
            lines.append({
                "label": f"{period['label']} ({period['hours']})",
                "units_kwh": round(units, 3),
                "rate_per_kwh": float(period["rate_per_kwh"]),
                "charge": _money(charge),
            })
        fixed_charge = float(DOMESTIC_TOU["fixed_charge"]) if total_units > 0 else 0.0
        return _response(
            total_units, energy_charge, fixed_charge, lines,
            profile="Domestic optional Time-of-Use tariff",
            category=customer_category,
            mode="tou",
            days=billing_days,
            provider=utility_provider,
            note="Enter separate kWh totals for each time band. This estimate excludes arrears, taxes, meter-related charges, concessions and adjustments not represented in the tariff table.",
        )

    if tariff_mode != "block":
        raise ValueError("tariff_mode must be block or tou")
    if consumption_kwh is None or consumption_kwh < 0:
        raise ValueError("consumption_kwh must be a non-negative number")

    scale = billing_days / 30.0
    units = float(consumption_kwh)

    if customer_category == "domestic":
        monthly_60 = 60.0 * scale
        monthly_180 = 180.0 * scale
        if units <= monthly_60:
            category = "domestic_low"
            blocks = DOMESTIC_BLOCKS["low"]["blocks"]
            energy_charge, lines = _progressive_charge(units, blocks, scale)
            monthly_equivalent = units / scale
            fixed_charge = 0.0
            if units > 0:
                fixed_charge = 80.0 if monthly_equivalent <= 30.0 else 210.0
            profile = DOMESTIC_BLOCKS["low"]["label"]
        elif units <= monthly_180:
            category = "domestic_medium"
            blocks = DOMESTIC_BLOCKS["medium"]["blocks"]
            energy_charge, lines = _progressive_charge(units, blocks, scale)
            monthly_equivalent = units / scale
            if monthly_equivalent <= 90.0:
                fixed_charge = 400.0
            elif monthly_equivalent <= 120.0:
                fixed_charge = 1000.0
            else:
                fixed_charge = 1500.0
            profile = DOMESTIC_BLOCKS["medium"]["label"]
        else:
            category = "domestic_high"
            energy_charge, lines = _progressive_charge(units, DOMESTIC_BLOCKS["high"]["blocks"], scale)
            fixed_charge = 2500.0 if units > 0 else 0.0
            profile = DOMESTIC_BLOCKS["high"]["label"]
        note = (
            "PUCSL-approved Domestic D-1 block tariff reference. Consumption block limits are scaled to the entered billing period. "
            "The tariff table's fixed charge is applied as published. Actual bills may also include account-specific adjustments."
        )
    else:
        monthly_equivalent = units / scale
        band = GENERAL_PURPOSE_GP1["bands"][0] if monthly_equivalent <= GENERAL_PURPOSE_GP1["threshold_kwh_per_30_days"] else GENERAL_PURPOSE_GP1["bands"][1]
        rate = float(band["rate_per_kwh"])
        fixed_charge = float(band["fixed_charge"]) if units > 0 else 0.0
        energy_charge = units * rate
        lines = [{
            "label": band["label"],
            "units_kwh": round(units, 3),
            "rate_per_kwh": rate,
            "charge": _money(energy_charge),
        }] if units > 0 else []
        category = "general_purpose_gp1"
        profile = GENERAL_PURPOSE_GP1["name"]
        note = (
            "PUCSL-approved May 2026 General Purpose GP-1 low-voltage reference for supplies at 400/230 V with contract demand ≤ 42 kVA. "
            "This is volume differentiated: the selected rate applies to all recorded units in the billing period. Confirm the tariff category on the utility bill."
        )

    return _response(
        units, energy_charge, fixed_charge, lines,
        profile=profile,
        category=category,
        mode="block",
        days=billing_days,
        provider=utility_provider,
        note=note,
    )


def _response(
    units: float,
    energy_charge: float,
    fixed_charge: float,
    lines: list[dict[str, Any]],
    *,
    profile: str,
    category: str,
    mode: str,
    days: int,
    provider: str,
    note: str,
) -> dict[str, Any]:
    return {
        "consumption_kwh": round(units, 3),
        "energy_charge": _money(energy_charge),
        "fixed_charge": _money(fixed_charge),
        "estimated_total": _money(energy_charge + fixed_charge),
        "currency": CURRENCY,
        "utility_provider": provider,
        "customer_category": category,
        "tariff_mode": mode,
        "tariff_profile": profile,
        "billing_days": days,
        "breakdown": lines,
        "effective_from": EFFECTIVE_FROM,
        "tariff_status": "PUCSL approved schedule; unchanged for Q4 2026",
        "tariff_notice": note + " This is an estimate, not an official CEB/LECO bill.",
        "sources": SOURCE_URLS,
    }


def get_sri_lanka_tariff_catalog() -> dict[str, Any]:
    return {
        "country": "Sri Lanka",
        "currency": "LKR",
        "effective_from": EFFECTIVE_FROM,
        "confirmed_for_period": CONFIRMED_FOR_PERIOD,
        "status": "PUCSL decided no tariff revision for Q4 2026; the tariff in force in Q3 continues.",
        "utility_providers": ["CEB", "LECO"],
        "default_customer_category": "domestic",
        "profiles": {
            "domestic_block": DOMESTIC_BLOCKS,
            "domestic_tou": DOMESTIC_TOU,
            "general_purpose_gp1": GENERAL_PURPOSE_GP1,
        },
        "sources": SOURCE_URLS,
        "notice": "Tariffs vary by customer category, supply voltage, contract demand and tariff option. Confirm the tariff code shown on your latest bill. The app currently implements Domestic D-1 block, Domestic optional ToU, and General Purpose GP-1 only.",
    }
