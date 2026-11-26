# EcoMind AI — AI methods and evaluation

## Forecasting

The forecast endpoint aggregates input readings into daily kWh totals. With at least 20 engineered rows, it trains a RandomForestRegressor using lagged demand, rolling average, weekday, month, and day-index features. The initial chronological holdout reports MAE and RMSE. When history is too short or a model cannot be fitted, the implementation uses a same-weekday historical mean with a recent-average fallback.

Do not shuffle time-series data before splitting. For formal research, add rolling-origin backtesting, benchmark models, prediction intervals, and careful handling of missing periods.

## Anomaly detection

The anomaly module aggregates daily readings and uses median absolute deviation to compute a robust score. Isolation Forest can supplement detection when enough daily observations exist. Alerts should be reviewed; they are not diagnoses of appliance or electrical faults.

For a research evaluation, use labelled anomaly data or clearly documented injected anomalies and report precision, recall, F1, and false-positive rate.

## Fuzzy decision support

The fuzzy module normalizes three indicators: relative consumption, cost level, and anomaly risk. It evaluates explicit rules and returns a priority score, membership degrees, and fired-rule strengths. The rules in this starter are illustrative and require validation with domain experts before operational use.

## Billing

The backend uses progressive tariff slabs. The preloaded rates are purely illustrative demo values. Replace them with a verified tariff for the correct customer class, currency, jurisdiction, and effective date. Add taxes, fixed charges, time-of-use pricing, and other billing rules only when supported by the official tariff specification.

## Research metrics

- Forecasting: MAE and RMSE; consider MAPE only where actual values are safely non-zero.
- Anomaly detection: precision, recall, F1, false-positive rate.
- Fuzzy system: rule coverage, boundary tests, consistency, and expert/domain review.
- Optimization (future module): objective value, constraint satisfaction, and comparison against a baseline schedule.
