# EcoMind AI — Sri Lanka Edition

**An intelligent energy analytics and decision-support platform localized for Sri Lankan electricity consumers and buildings.**

EcoMind AI is a local-first full-stack application built with Next.js, FastAPI and SQLite. The Sri Lanka edition adds LKR currency formatting, Sri Lanka Standard Time (`Asia/Colombo`), CEB/LECO workspace selection, province and district settings, local building types, a Sri Lankan appliance starter catalogue, and configurable electricity-bill estimates based on selected PUCSL-approved tariff references.

> **Important:** EcoMind is a research and decision-support prototype, not an official CEB/LECO billing service. The default tariff profiles use the PUCSL-approved schedule effective from **11 May 2026**, retained for Q4 2026 following PUCSL's **10 November 2026** decision not to revise tariffs. Bills may also contain arrears, taxes/levies, meter-related charges, concessions, account-specific adjustments and other items not covered by this estimator. Always compare with the current official utility bill and verify the tariff code shown on it.

## Sri Lanka-localized features

- Currency: Sri Lankan rupee (`LKR`, displayed as `Rs.`).
- Time zone: `Asia/Colombo` (UTC+05:30); naive CSV timestamps are interpreted as Sri Lanka local time, then stored in UTC.
- Utility provider setting: CEB or LECO. The provider is recorded as workspace context; tariff category and supply conditions must still be confirmed from the consumer's bill.
- Geographic settings: all 9 provinces and 25 districts.
- Building profiles: household, apartment, university/campus, school, office, shop, small business, hotel, religious/community, government and agricultural facility.
- Appliance starter catalogue: ceiling fan, table fan, LED bulb, refrigerator, rice cooker, electric kettle, washing machine, iron, water pump, air conditioner, TV, Wi-Fi router, laptop and desktop computer.
- Domestic D-1 block tariff estimator.
- Domestic optional Time-of-Use (ToU) estimator.
- General Purpose GP-1 low-voltage reference estimator.
- Sri Lanka-aligned daily analytics, forecasting and anomaly aggregation.
- Preferred language field for English, Sinhala or Tamil. The initial user interface is English; full Sinhala/Tamil translation remains a planned localization task.

## Implemented AI modules

- Daily energy forecasting: Random Forest Regressor when sufficient history exists; otherwise a transparent 7-day seasonal baseline.
- Chronological holdout metrics: MAE and RMSE.
- Anomaly detection: robust statistical scoring with optional Isolation Forest supplementation.
- Fuzzy decision support: transparent membership values and fired-rule strengths.
- AI recommendation generation based on available energy indicators.
- Appliance energy estimation from rated power, quantity and hours per day.

The appliance wattages in the built-in catalogue are editable planning estimates, not certified values. Actual appliances differ by brand, model, efficiency, age, settings and duty cycle. Prefer the nameplate rating or measured consumption.

## Sri Lankan tariff implementation scope

### Domestic D-1 block tariff

Tariff reference effective from 11 May 2026:

- If total monthly consumption is up to 60 kWh: 0–30 kWh at Rs. 5/kWh with Rs. 80 fixed charge; 31–60 kWh at Rs. 9/kWh with Rs. 210 fixed charge.
- If total monthly consumption is above 60 and up to 180 kWh: first 0–60 kWh at Rs. 14/kWh; 61–90 at Rs. 20/kWh with Rs. 400 fixed charge; 91–120 at Rs. 28/kWh with Rs. 1,000 fixed charge; 121–180 at Rs. 44/kWh with Rs. 1,500 fixed charge.
- If total monthly consumption is above 180 kWh: first 0–180 kWh at Rs. 32.50/kWh and units above 180 kWh at Rs. 100/kWh, with Rs. 2,500 fixed charge.

The high-use tariff is a different consumption category: when the total exceeds 180 kWh, the first 180 kWh is also charged at the high-use category rate. It is not a simple continuation of the 0–180 kWh rates.

### Domestic optional Time-of-Use tariff

- Day: 05:30–18:30, Rs. 47/kWh.
- Peak: 18:30–22:30, Rs. 106/kWh.
- Off-peak: 22:30–05:30, Rs. 33/kWh.
- Fixed charge: Rs. 2,500/month.

To estimate a ToU bill, the user must enter kWh separately for each time band. EcoMind does not infer time-band consumption from a monthly total.

### General Purpose GP-1 reference

Configured only for the low-voltage reference shown in the PUCSL May 2026 schedule: supply at 400/230 V with contract demand at or below 42 kVA. Volume differentiated consumption: up to 180 kWh/month at Rs. 27/kWh with Rs. 500 fixed charge; above 180 kWh/month at Rs. 36/kWh with Rs. 1,600 fixed charge. Confirm the correct class and supply conditions with the utility.

For domestic billing periods other than 30 days, the estimator scales consumption-block thresholds by `billing_days / 30`, consistent with PUCSL's published calculator note. The monthly fixed charge is shown at its published schedule value. Verify unusual billing cycles directly against the official calculator or utility invoice.

### Official tariff references

- [PUCSL End User Tariff Decisions](https://www.pucsl.gov.lk/end-user-tariff-decisions/)
- [PUCSL approved May 2026 tariff schedule (Annex 2)](https://www.pucsl.gov.lk/wp-content/uploads/2026/05/Annex-2-Approved-Tariff-Tabel_May-2026.pdf)
- [PUCSL November 2026 press release — no Q4 tariff revision](https://www.pucsl.gov.lk/press-release-2026-11-10/)
- [LECO revised tariff plan](https://www.leco.lk/pages_e.php?id=86)
- [PUCSL domestic electricity bill calculator](https://www.pucsl.gov.lk/calculator/)

Tariffs are time-sensitive. Check the official PUCSL schedule again before using EcoMind for a later billing quarter or publishing updated estimates.

## Requirements

- Windows 10/11
- Python 3.11+ recommended (Python 3.12 is a good compatibility choice)
- Node.js 20.9+ and npm
- VS Code recommended

Python 3.14 may work if compatible wheels are available for every dependency. If installation fails, create the project virtual environment with Python 3.12 rather than changing the system-wide installation.

## 1. Install dependencies (PowerShell)

From the project root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\INSTALL-WINDOWS.ps1
```

## 2. Start the backend

Open a terminal in the project root:

```powershell
.\RUN-BACKEND.ps1
```

API root: http://127.0.0.1:8000  
Health: http://127.0.0.1:8000/api/health  
Interactive API docs: http://127.0.0.1:8000/docs

On first startup, SQLite is created at `backend/data/ecomind.db`. The backend seeds 90 days of synthetic Sri Lankan-style demonstration readings and local household appliance examples if the relevant tables are empty. Synthetic readings are not real customer meter data.

## 3. Start the frontend

Open a second terminal in the project root:

```powershell
.\RUN-FRONTEND.ps1
```

Open http://localhost:3000.

## 4. Run the tests

From the project root, activate the backend environment if necessary and run:

```powershell
.\backend\.venv\Scripts\Activate.ps1
python -m pytest tests -q
```

Frontend checks:

```powershell
cd frontend
npm run typecheck
npm run build
```

## 5. First-use workflow for Sri Lanka

1. Start the backend and frontend.
2. Open **Tariff settings**.
3. Select the provider shown on the consumer bill: CEB or LECO.
4. Choose the province and district if you want the workspace localized geographically.
5. Select the building type and tariff category. Domestic D-1 is the household default.
6. Confirm whether the connection uses block tariff or optional domestic ToU.
7. Use the bill estimator with total kWh or separate day/peak/off-peak kWh as applicable.
8. Open **Appliances** and add local appliance presets; edit wattage and usage to match the actual devices.
9. Import real readings using the CSV format below, then run analytics, forecasting, anomaly detection and the AI advisor.

## 6. CSV import format

```csv
timestamp,energy_kwh
2026-11-01T12:00:00+05:30,4.82
2026-11-02T12:00:00+05:30,5.11
```

- `timestamp`: ISO 8601. Include `+05:30` for Sri Lanka local time. If a timezone is omitted, EcoMind interprets it as Asia/Colombo local time.
- `energy_kwh`: a non-negative kWh measurement for the represented interval or period.
- Do not mix interval readings and daily-total readings in one dataset. The current dashboard expects one consistent recording frequency and aggregates readings by Sri Lankan calendar day.

Sample files are in `data/sample/`.

## 7. Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Service health |
| GET | `/api/region` | Sri Lanka workspace profile and local reference lists |
| PUT | `/api/region` | Save provider, province, district, building and tariff settings |
| GET | `/api/tariffs` | PUCSL-based tariff catalogue and official sources |
| POST | `/api/billing/estimate` | Domestic block, domestic ToU, or GP-1 estimate |
| GET | `/api/appliances/presets` | Sri Lankan appliance starter catalogue |
| POST | `/api/appliances/from-preset` | Add a local appliance preset |
| GET | `/api/analytics/summary` | Dashboard KPIs and Sri Lanka daily history |
| GET/POST | `/api/energy/readings` | List or add energy readings |
| POST | `/api/energy/import` | Import CSV readings |
| GET/POST | `/api/appliances` | List or add appliances |
| POST | `/api/forecast/run` | Generate a demand forecast |
| POST | `/api/anomalies/detect` | Detect unusual daily readings |
| GET | `/api/anomalies` | List saved anomaly events |
| POST | `/api/advisor/analyse` | Run fuzzy decision support |
| GET | `/api/recommendations` | List generated recommendations |

## Current limitations and next development milestones

- Authentication, password reset and role-based authorization are not implemented.
- The application is currently a single local workspace, not a multi-user production service.
- Full Sinhala and Tamil UI translation is not yet implemented; language preference is stored for a future localization release.
- Billing profiles currently cover Domestic D-1 block, Domestic optional ToU and General Purpose GP-1 low-voltage only. Industrial, hotel, government, agricultural, religious, EV charging, high-voltage and special/legacy tariff profiles need separate validated implementation before use.
- The tariff estimator is a research estimate and omits bill-specific adjustments, taxes/levies, arrears and all possible additional charges.
- Appliance presets are estimates; no live smart-meter or appliance sensor integration exists.
- Appliance scheduling optimization and detailed what-if simulation remain future development.
- Production deployment, monitoring, backups, user consent flows and security hardening are not complete.

Do not expose the development server directly to the public internet or store sensitive real household data until authentication, authorization, TLS, secrets management, upload safeguards, audit logging and backup/restore are implemented.

## Project structure

```text
EcoMind-AI/
├── backend/
│   ├── app/
│   │   ├── ai/                 # Forecasting, anomaly, fuzzy inference
│   │   ├── regional.py         # Sri Lankan provinces, districts, settings, presets
│   │   ├── tariff_engine.py    # PUCSL tariff profiles and estimator
│   │   ├── database.py
│   │   ├── main.py             # FastAPI endpoints
│   │   └── schemas.py
│   └── requirements.txt
├── frontend/
│   ├── app/
│   └── components/
│       ├── EcoMindApp.tsx
│       ├── SriLankaTariffsPage.tsx
│       └── api.ts
├── data/sample/
├── docs/
└── tests/
```

## License

Educational starter project. Add an explicit open-source license before public distribution.
