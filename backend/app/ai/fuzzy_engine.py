"""Small Mamdani-style fuzzy decision-support engine.

The rules are transparent demonstration rules, not certified energy advice.
"""
from __future__ import annotations


def _triangle(x: float, left: float, peak: float, right: float) -> float:
    if x <= left or x >= right:
        return 0.0
    if x == peak:
        return 1.0
    if x < peak:
        return (x - left) / (peak - left) if peak != left else 1.0
    return (right - x) / (right - peak) if right != peak else 1.0


def _trapezoid(x: float, a: float, b: float, c: float, d: float) -> float:
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return 1.0 if a == b else (x - a) / (b - a)
    return 1.0 if c == d else (d - x) / (d - c)


def _clip01(value: float) -> float:
    return max(0.0, min(1.0, value))


def analyse_energy(consumption_ratio: float, cost_ratio: float, anomaly_risk: float) -> dict:
    """Return fuzzy memberships, fired rules, priority and explanation.

    Inputs are normalized ratios in [0, 1].
    """
    c = _clip01(consumption_ratio)
    cost = _clip01(cost_ratio)
    anomaly = _clip01(anomaly_risk)

    consumption = {
        "low": _trapezoid(c, 0.0, 0.0, 0.25, 0.50),
        "medium": _triangle(c, 0.25, 0.50, 0.75),
        "high": _trapezoid(c, 0.50, 0.75, 1.0, 1.0),
    }
    cost_level = {
        "low": _trapezoid(cost, 0.0, 0.0, 0.25, 0.50),
        "medium": _triangle(cost, 0.25, 0.50, 0.75),
        "high": _trapezoid(cost, 0.50, 0.75, 1.0, 1.0),
    }
    anomaly_level = {
        "low": _trapezoid(anomaly, 0.0, 0.0, 0.20, 0.45),
        "medium": _triangle(anomaly, 0.20, 0.50, 0.80),
        "high": _trapezoid(anomaly, 0.55, 0.80, 1.0, 1.0),
    }

    # Consequent singleton values approximate a centroid-style Sugeno output.
    rules = [
        (min(consumption["high"], cost_level["high"]), 0.95, "High consumption AND high cost -> very high priority"),
        (min(consumption["high"], cost_level["medium"]), 0.82, "High consumption AND medium cost -> high priority"),
        (min(consumption["medium"], cost_level["high"]), 0.78, "Medium consumption AND high cost -> high priority"),
        (min(consumption["medium"], anomaly_level["high"]), 0.85, "Medium consumption AND high anomaly risk -> high priority"),
        (min(consumption["high"], anomaly_level["high"]), 0.98, "High consumption AND high anomaly risk -> urgent review"),
        (min(consumption["low"], anomaly_level["low"]), 0.18, "Low consumption AND low anomaly risk -> low priority"),
        (min(consumption["medium"], anomaly_level["medium"]), 0.55, "Medium consumption AND medium anomaly risk -> moderate priority"),
    ]
    fired = [{"rule": description, "strength": round(strength, 3)} for strength, _, description in rules if strength > 0]
    denominator = sum(strength for strength, _, _ in rules)
    score = sum(strength * output for strength, output, _ in rules) / denominator if denominator else 0.35

    if score >= 0.78:
        priority = "high"
        summary = "Several indicators suggest that this building should be reviewed for energy-saving opportunities."
    elif score >= 0.48:
        priority = "medium"
        summary = "Some indicators suggest opportunities to improve energy efficiency."
    else:
        priority = "low"
        summary = "The available indicators do not currently suggest a high-priority energy issue."

    return {
        "priority": priority,
        "score": round(score, 3),
        "summary": summary,
        "inputs": {"consumption_ratio": round(c, 3), "cost_ratio": round(cost, 3), "anomaly_risk": round(anomaly, 3)},
        "memberships": {"consumption": consumption, "cost": cost_level, "anomaly": anomaly_level},
        "fired_rules": fired,
        "method": "Transparent fuzzy rule evaluation with weighted consequents",
    }
