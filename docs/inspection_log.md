# Data Inspection Log

Documents the source data and the cleaned fact table. Regenerate the numbers with
`python analysis.py`. Do not edit manually.

## Source file — UCI Diabetes 130-US Hospitals

- **Rows:** 101,766
- **Columns:** 50
- **Coverage:** 130 US hospitals, 1999–2008
- **Target field present:** Yes (`readmitted` = `<30` / `>30` / `NO`)
- **Columns used by the pipeline:** 9 of 50 (see `data_dictionary.md`)

## Cleaned fact table — `readmission_fact.csv`

### Basic shape
- **Rows:** 38,000 (sampled from the cleaned source)
- **Columns:** 12
- **Null rate:** 0.00% on every column (cleaned and complete)

### Target
| Metric | Value |
|---|---|
| Baseline 30-day readmission rate | 8.50% |
| Total returns (`readmit_30 = 1`) | 3,230 |
| Non-returns | 34,770 |

### Numeric risk-factor statistics
| Column | Min | Max | Mean | Median |
|---|---|---|---|---|
| `time_in_hospital` | 1 | 14 | 4.36 | 4 |
| `number_inpatient` | 0 | 18 | 0.61 | 0 |
| `number_emergency` | 0 | 76 | 0.20 | 0 |
| `number_diagnoses` | 1 | 16 | 7.38 | 8 |
| `discharge_disposition_id` | 1 | 28 | 3.50 | 1 |

**Note:** `number_inpatient` and `number_emergency` are heavily right-skewed
(median 0) — most patients have no prior admissions or ER visits, which is exactly
why those factors are discriminating: a non-zero value is a strong signal.

### Categorical distributions
- **Distinct sites (`hospital`):** 12 (randomly assigned — see `assumptions_log.md` A3)
- **Age bands:** `[0-10)` through `[90-100)` (ten 10-year bands)
- **Condition (`condition`):**

| Condition | Count |
|---|---|
| Circulatory | 11,327 |
| Other | 9,951 |
| Respiratory | 5,306 |
| Digestive | 3,547 |
| Diabetes | 3,269 |
| Injury | 2,675 |
| Genitourinary | 1,925 |

### Risk tiers (from `v_tier_summary`)
| Tier | Discharges | Returns | Rate | Share of patients | Share of returns |
|---|---|---|---|---|---|
| High | 5,700 | 907 | 15.9% | 15.0% | 28.1% |
| Medium | 13,300 | 1,311 | 9.9% | 35.0% | 40.6% |
| Low | 19,000 | 1,012 | 5.3% | 50.0% | 31.3% |
| **Total** | **38,000** | **3,230** | **8.5%** | **100%** | **100%** |

### Sanity checks
- Tier discharges sum to 38,000 ✓
- Tier returns sum to 3,230 ✓
- Share-of-returns sums to ~100% ✓
- Readmission rate is **monotonic** across tiers (5.3 < 9.9 < 15.9) ✓ — confirms the
  ranking separates risk.
- High-tier share of returns (28.1%) > its share of patients (15.0%) ✓ — confirms concentration.
