# Pipeline Runbook

How to rebuild the project from scratch or onto new data. Estimated time: 5–15
minutes including verification.

---

## Prerequisites

- Python 3.10+ with dependencies: `pip install -r requirements.txt`
  (pandas, numpy, duckdb, matplotlib)
- Internet access for the first run (the build script downloads the source dataset)
- Power BI Desktop (only to open/refresh the dashboard)

---

## Step 1 — Build the dataset

```
python build_dataset.py
```

This downloads the UCI Diabetes 130-US file, cleans it, engineers the `readmit_30`
target, samples to 38,000 rows at an ~8.5% baseline, buckets conditions, assigns the
12 site labels, and writes `data/readmission_fact.csv`.

**Verify:** the file should have **38,000 rows, 12 columns, 0 nulls**, and a
readmission rate of **8.5%**.

---

## Step 2 — Run the analysis (builds the five views + prints findings)

```
python analysis.py
```

This loads the fact table and the real CIHI benchmark table into DuckDB, builds the
five views from `sql/views.sql`, prints every headline number, and writes
`data/readmission_scored.csv` (fact table + `risk_score` + `risk_band`) for Power BI.

**Verify the printed output matches:**
- Baseline 30-day readmission rate: **8.5%**
- Highest-risk 15% captured **28.1%** of all returns
- Tier rates: High **15.9%**, Medium **9.9%**, Low **5.3%**
- Real benchmarks: Canada **9.4**, BC **9.9**, Fraser Health **9.7**

If any number differs, stop and investigate before using the output.

---

## Step 3 — Refresh the dashboard

1. Open the Power BI file.
2. Point it at the refreshed `data/readmission_scored.csv`.
3. Refresh. The three pages (executive / operations / site) update automatically.

---

## Changing a design choice

| To change… | Edit… | Then re-run |
|---|---|---|
| The tier cutoffs (e.g., top 10% instead of 15%) | the `risk_band` CASE in `sql/views.sql` (`v_risk_ranked`) | `analysis.py` |
| The risk factors or weights | the CASE logic in `v_risk_scored` (`sql/views.sql`) | `analysis.py` |
| The cohort size or baseline rate | the sampling logic in `build_dataset.py` | both scripts |
| The real benchmark numbers | `data/real_fraser_health_rates.csv` | `analysis.py` |
| The site list | the site-assignment list in `build_dataset.py` | both scripts |

---

## Running onto real patient-level data (future)

If real Fraser Health discharge data becomes available (with a genuine facility
field), the migration is:

1. Replace the source load in `build_dataset.py` with the real extract.
2. Drop the random site assignment (A3) — use the real `hospital` field.
3. Keep the four risk factors if the columns exist; otherwise map equivalents.
4. **Re-fit / validate the weights** on real outcomes (this is the roadmap step).
5. Re-run `analysis.py`; the five views and the dashboard work unchanged.

At that point the site rankings become real insight and the "modeled cohort" and
"random site labels" limitations no longer apply.
