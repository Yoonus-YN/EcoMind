# EcoMind AI — Sri Lanka Edition status

## Newly implemented Sri Lanka localization

- LKR currency (`Rs.`) and `Asia/Colombo` calendar-day aggregation.
- Naive reading timestamps interpreted as Sri Lanka local time before UTC storage.
- CEB / LECO workspace provider setting.
- Province and district selection for all nine provinces and 25 districts.
- Building-type selection for households, schools, universities, offices, shops, hotels, religious/community facilities, government and agriculture.
- Sri Lankan appliance starter catalogue with typical, editable wattage estimates.
- PUCSL May 2026 Domestic D-1 block tariff reference.
- PUCSL Domestic optional Time-of-Use tariff reference.
- PUCSL General Purpose GP-1 low-voltage tariff reference.
- Q4 2026 tariff status notice and source links.
- Sri Lanka tariff estimator endpoint and UI for block or ToU inputs.

## Existing AI and platform functionality

- Responsive Next.js dashboard.
- FastAPI APIs and SQLite local database.
- CSV reading import and manual reading endpoint.
- Appliance inventory and daily energy estimates.
- Random Forest forecasting with seasonal fallback and chronological holdout metrics.
- Robust statistical anomaly detection with optional Isolation Forest.
- Fuzzy rule-based decision support and recommendations.
- CSV export and browser print / Save PDF report view.

## Verification in this update

- Python bytecode compilation passed.
- Automated test suite passed: 14 tests.
- Sri Lanka billing boundary tests cover low, medium and high domestic consumption, 15-day threshold scaling, domestic ToU, and GP-1.
- API tests cover regional settings, Sri Lankan appliance presets, tariff catalogue and bill estimates.
- Frontend production build/typecheck must still be run in the user's Windows environment after npm dependencies are installed; `node_modules` is not included in the ZIP.

## Not implemented yet

- Full Sinhala and Tamil interface translation (language preference field is stored only).
- Authentication, role-based access, and multi-user tenancy.
- Complete billing support for all utility categories and special supply classes.
- Official smart-meter or utility-account API integration.
- Full OR-Tools appliance scheduling and what-if simulator.
- Production deployment, monitoring, automated backups and hardened security.
