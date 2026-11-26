# EcoMind AI — Sri Lanka Edition architecture

## Overview

EcoMind AI is a local-first energy analytics and decision-support prototype localized for Sri Lanka. The frontend uses Next.js. The backend uses FastAPI. SQLite stores readings, appliance profiles, anomaly events, forecasts, recommendations and workspace preferences.

## Sri Lanka regional layer

`backend/app/regional.py` defines the country defaults, LKR currency, Asia/Colombo timezone, utility provider choices, provinces, districts, building types, language preferences and appliance presets.

`backend/app/tariff_engine.py` contains the tariff reference schedule effective 11 May 2026, retained for Q4 2026 following PUCSL's 10 November decision. It supports Domestic D-1 block estimates, domestic optional ToU estimates and General Purpose GP-1 low-voltage estimates. The estimator returns the applied rate band, energy charge, fixed charge, effective date, tariff notice and source URLs.

Meter timestamps are stored as UTC. Incoming timezone-naive timestamps are interpreted as Asia/Colombo local time. Daily aggregation in analytics, forecasting and anomaly detection uses Sri Lanka Standard Time so the calendar day is correct for Sri Lankan users.

## Request flow

1. The user selects a Sri Lankan utility provider, province/district, building type and customer tariff category.
2. The user enters readings manually or imports a CSV file.
3. FastAPI validates data and stores timestamps in UTC.
4. Analytics aggregates readings by Asia/Colombo calendar date.
5. The tariff engine calculates indicative energy charges from the configured PUCSL reference profile.
6. AI modules generate forecasts, unusual-reading alerts and fuzzy decision-support recommendations.
7. The frontend presents the output with LKR formatting and clear billing/model limitations.

## AI modules

- Forecasting: Random Forest when enough observations exist; otherwise a 7-day seasonal baseline.
- Anomaly detection: robust z-score, optionally supplemented by Isolation Forest.
- Fuzzy decision support: transparent rules over normalized energy, cost and anomaly indicators.
- Appliance estimation: rated watts × quantity × hours/day ÷ 1,000.

## Local services

- Frontend: `http://localhost:3000`
- Backend: `http://127.0.0.1:8000`
- Interactive API docs: `http://127.0.0.1:8000/docs`

## Limitations

The current version is a single local workspace. It has no authentication, role-based authorization, live utility-account connection, live smart-meter ingestion, full Sinhala/Tamil translation or production deployment. The tariff estimator covers only the supported profiles and is not an official bill. Do not expose it to the public internet or use personal household data until security and privacy controls are implemented.
