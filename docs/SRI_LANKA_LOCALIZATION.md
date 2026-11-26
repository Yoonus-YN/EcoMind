# Sri Lanka localization reference

**Reference verification date:** 26 November 2026  
**Default currency:** LKR (displayed as `Rs.`)  
**Default time zone:** `Asia/Colombo` (UTC+05:30)

## What is localized

- Country and currency defaults are set to Sri Lanka and LKR.
- Naive CSV timestamps are interpreted as Sri Lanka local time; timestamps are stored consistently in UTC and daily analytics are grouped in `Asia/Colombo`.
- The workspace lets the operator select CEB or LECO, one of the nine provinces, one of the 25 districts, a building type, tariff category and tariff mode.
- Local appliance presets include common fans, lighting, kitchen, laundry, water, cooling and computing equipment. Their wattages are planning examples only. Replace them with nameplate or measured values.
- Appliance preset names include Sinhala and Tamil equivalents. The complete application interface remains English; the saved language field is a user preference and does not yet translate every page.

## Tariff status used by this release

PUCSL's 10 November 2026 decision made no tariff revision for Q4 2026. This release therefore references the approved schedule effective 11 May 2026. Re-check the official PUCSL decision archive before using the estimator for a later quarter.

| Profile | Configured reference | Important condition |
|---|---|---|
| Domestic D-1 | Consumption-band/block tariff | Rate structure changes by total monthly consumption band; above 180 kWh the high-use rate applies to the first 180 kWh and additional units. |
| Domestic optional ToU | Day Rs. 47/kWh; Peak Rs. 106/kWh; Off-peak Rs. 33/kWh; fixed Rs. 2,500/month | Requires separate kWh readings for each time band. Bands are 05:30–18:30, 18:30–22:30 and 22:30–05:30. |
| General Purpose GP-1 low voltage | Up to 180 kWh/month: Rs. 27/kWh and Rs. 500 fixed; above 180 kWh/month: Rs. 36/kWh and Rs. 1,600 fixed | Only the 400/230 V low-voltage reference with contract demand up to 42 kVA is implemented. The selected rate applies to all units in the billing period. |

Domestic D-1 block thresholds are scaled according to the entered billing period using `billing_days / 30`, in line with the note in PUCSL's bill calculator. The fixed charge is displayed at the schedule value. Verify any unusual billing period against the official utility bill/calculator.

CEB/LECO selection is stored as the user's utility-provider context. The selected provider alone does not determine the tariff: users must confirm the tariff code, customer class, supply voltage and applicable option shown on their own bill. The app does not implement every utility tariff category.

## Official sources

- PUCSL End User Tariff Decisions: https://www.pucsl.gov.lk/end-user-tariff-decisions/
- PUCSL May 2026 approved tariff schedule (Annex 2): https://www.pucsl.gov.lk/wp-content/uploads/2026/05/Annex-2-Approved-Tariff-Tabel_May-2026.pdf
- PUCSL 10 November 2026 no-revision press release: https://www.pucsl.gov.lk/press-release-2026-11-10/
- LECO tariff page: https://www.leco.lk/pages_e.php?id=86
- PUCSL electricity bill calculator: https://www.pucsl.gov.lk/calculator/

## Estimation boundaries

EcoMind is an educational/research prototype, not an official CEB or LECO billing service. The estimator does not include all possible arrears, taxes or levies, meter-related charges, concessions, subsidies, adjustments, deposits, late fees or account-specific treatments. The result is not a bill guarantee. Use the official utility invoice and PUCSL calculator for payment decisions.

The built-in meter readings are synthetic demonstration data, not measurements from Sri Lankan customers. Public research datasets may come from other countries; they are useful for algorithm experiments but should not be described as representative Sri Lankan household data.
