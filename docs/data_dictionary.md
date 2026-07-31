# Data Dictionary

## Domain glossary

**30-day readmission:** An (unplanned) return to hospital within 30 days of
discharge. The standard clinical/quality window; the target of this project.
**Encounter:** One hospital stay (one row in the source). A patient can have several.
**Risk score:** A small integer from summing four rule-based factors. An **ordinal
ranking** for triage, not a calibrated probability.
**Risk tier:** High / Medium / Low, assigned by percentile-ranking the score.
**High tier:** The riskiest 15% of discharges (NTILE percentiles 1–15).
**Baseline rate:** The overall readmission rate in the cohort (8.5%), sampled to
match the national figure.
**Structural note on sites:** The 12 Fraser Health site labels are **assigned at
random** at build time; the public source has no hospital field.
**CIHI:** Canadian Institute for Health Information — source of the real benchmark
rates used in the reality check.

---

## Source columns used (from UCI Diabetes 130-US Hospitals)

The raw file has 50 columns; the pipeline uses these nine.

| Column | Type | Nullable | Description | Caveats |
|---|---|---|---|---|
| `encounter_id` | Integer | No | Unique ID for the hospital stay | Row-level key |
| `patient_nbr` | Integer | No | Patient identifier | A patient may appear in multiple encounters |
| `age` | String | No | 10-year age band, e.g. `[70-80)` | Banded, not exact age |
| `time_in_hospital` | Integer | No | Length of stay in days (1–14) | Risk factor 2 |
| `number_inpatient` | Integer | No | Prior inpatient admissions (0–18) | Risk factor 1 — heaviest weight |
| `number_emergency` | Integer | No | Prior emergency visits (0–76) | Risk factor 4 |
| `number_diagnoses` | Integer | No | Count of diagnoses on the record (1–16) | Complexity context; not scored |
| `discharge_disposition_id` | Integer | No | Coded discharge destination (1–28) | Risk factor 3; id 1 = home |
| `diag_1` | String | No | Primary diagnosis (ICD-9 code) | Bucketed into `condition` |
| `readmitted` (source) | String | No | `<30`, `>30`, or `NO` | Source of the `readmit_30` target |

---

## Derived columns (added by `build_dataset.py`)

These do not exist in the source; the pipeline computes them.

| Column | Type | Description | Derivation |
|---|---|---|---|
| `readmit_30` | Integer (0/1) | 30-day readmission target | 1 where source `readmitted = "<30"`, else 0 |
| `hospital` | String | One of 12 Fraser Health acute sites | **Assigned at random** at build time |
| `condition` | String | Readable diagnosis group | `diag_1` ICD-9 range → Circulatory / Respiratory / Digestive / Diabetes / Genitourinary / Injury / Other |

**Condition distribution (38,000 rows):** Circulatory 11,327 · Other 9,951 ·
Respiratory 5,306 · Digestive 3,547 · Diabetes 3,269 · Injury 2,675 · Genitourinary 1,925.

---

## Columns added by the SQL views (`sql/views.sql`)

| Column | View | Description | Derivation |
|---|---|---|---|
| `risk_score` | `v_risk_scored` | Sum of the four scoring rules | Integer CASE logic (see below) |
| `pct` | `v_risk_ranked` | Percentile bucket 1–100 | `NTILE(100) OVER (ORDER BY risk_score DESC)` |
| `risk_band` | `v_risk_ranked` | High / Medium / Low tier | High `pct<=15`, Medium `pct<=50`, else Low |

### The risk_score rules

| Factor | Condition | Points |
|---|---|---|
| `number_inpatient` | ≥3 / 1–2 / 0 | 4 / 2 / 0 |
| `time_in_hospital` | ≥8 / 4–7 / <4 | 2 / 1 / 0 |
| `discharge_disposition_id` | =1 (home) / in (2,3,4,5,22,23) / other | 0 / 2 / 1 |
| `number_emergency` | ≥1 / 0 | 1 / 0 |

---

## The tier summary (output of `v_tier_summary`)

| `risk_band` | `discharges` | `returns` | `readmit_rate_pct` | `share_of_patients_pct` | `share_of_returns_pct` |
|---|---|---|---|---|---|
| High | 5,700 | 907 | 15.9 | 15.0 | 28.1 |
| Medium | 13,300 | 1,311 | 9.9 | 35.0 | 40.6 |
| Low | 19,000 | 1,012 | 5.3 | 50.0 | 31.3 |

## Real benchmark table (`data/real_fraser_health_rates.csv`)

CIHI "All Patients Readmitted to Hospital," risk-adjusted per 100, 2024-25.
Levels: national (Canada 9.4), province (BC 9.9), region (Fraser Health 9.7),
and 12 sites (Fraser Canyon 12.0 highest → Delta 8.4 lowest).
