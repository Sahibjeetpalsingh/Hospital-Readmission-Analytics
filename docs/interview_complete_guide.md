# Complete Interview Guide — Hospital Readmission Analytics

> This single file has everything about the project: what it is, why every number
> exists, how each step was done, the limitations, and the answers to the questions
> you will actually get asked.
> Read it, cover it, and say each answer out loud until you don't need to look.

---

# PART 1 — THE PROJECT IN 5 MINUTES

## What is this project?

Hospitals lose track of one thing: **which discharged patients are most likely to
come back within 30 days.** A readmission is common, expensive, and a recognised
quality signal, but the rate is only ever measured *after the fact*, in quarterly
reports. Nobody flags the risk *before* the patient goes home.

This project builds a transparent, reproducible way to do that. It takes a public
hospital dataset, scores every discharge with a simple rule-based risk score,
ranks patients into risk tiers, and shows the result in a Power BI dashboard for
three kinds of stakeholder. It is deliberately a **rule-based** system, not a
black-box model, so a clinician can read exactly why a patient was flagged.

## The full flow in one picture

```
UCI Diabetes 130-US Hospitals dataset  (101,766 encounters, 50 columns)
        │  Python: clean, engineer target, sample to a realistic baseline,
        │          bucket conditions, assign 12 Fraser Health site labels
        ▼
Cleaned fact table — readmission_fact.csv  (38,000 rows, 12 columns, 0 nulls)
        │  DuckDB SQL: five layered views
        │   v_risk_scored → v_risk_ranked → v_tier_summary
        │                              → v_site_benchmark → v_reality_check
        ▼
Scored table + findings  →  Power BI dashboard (executive / operations / site)
        │  Reality check: modeled rates benchmarked against real CIHI 2024-25
        ▼
Finding: the riskiest 15% of patients account for 28% of all 30-day returns
```

## The one-sentence version

> "I built a transparent, rule-based risk score on 38,000 hospital discharges that
> finds the 15% of patients driving 28% of all 30-day readmissions, so follow-up
> can be focused where returns actually cluster."

---

# PART 2 — EVERY NUMBER, AND WHY IT EXISTS

| Number | What it is | Where it comes from |
|---|---|---|
| **101,766** | Raw encounters in the source dataset | The full UCI Diabetes 130-US Hospitals file (1999–2008) |
| **50** | Columns in the raw file | The source schema; I use 9 of them |
| **38,000** | Rows in my cleaned fact table | I sampled the cleaned data down to a round, manageable cohort |
| **8.5%** | Baseline 30-day readmission rate in my cohort | I sampled so the positive rate matches the ~8.5% national baseline, so the cohort behaves realistically |
| **3,230** | Total 30-day returns in the cohort | 8.5% of 38,000 |
| **12** | Fraser Health acute sites | Assigned at build time (the public data has no hospital field) |
| **4** | Risk factors in the score | Prior admissions, length of stay, discharge destination, ER visits |
| **15% / 35% / 50%** | Share of patients in High / Medium / Low tiers | The NTILE cut points: High = top 15%, Medium = next 35%, Low = rest |
| **5,700 / 13,300 / 19,000** | Discharges per tier | 15% / 35% / 50% of 38,000 |
| **907 / 1,311 / 1,012** | Returns per tier | Actual `readmit_30 = 1` counts inside each tier |
| **15.9% / 9.9% / 5.3%** | Readmission rate per tier | Returns ÷ discharges in each tier — the **risk gradient** |
| **28.1% (→ "28%")** | Share of all returns from the High tier | 907 ÷ 3,230 — the **headline finding** |
| **1.9×** | Lift of the High tier | 28.1% of returns from 15% of patients = 28.1 ÷ 15 = 1.87 |
| **9.7% / 9.4% / 9.9%** | Real CIHI rates: Fraser Health / Canada / BC | External benchmark data, `real_fraser_health_rates.csv` |
| **~180** | Readmissions avoidable at a 20% reduction | 907 High-tier returns × 20% (illustrative, assumption stated) |
| **~200,000** | Canadians readmitted unplanned each year | CIHI, external context figure |

**Say this if asked why 28% matters:** "If risk were spread evenly, the top 15% of
patients would cause 15% of returns. They cause 28% — nearly double their share.
That disproportion is what makes targeting worth doing."

---

# PART 3 — HOW I DID IT, STEP BY STEP

### Step 1 — The data
I used the **UCI Diabetes 130-US Hospitals** dataset: 101,766 inpatient encounters,
each already labelled with 30-day readmission status. I chose public data on
purpose: real Fraser Health patient data is protected under **FIPPA**, so a
defensible project uses open data and validates against public benchmarks.

### Step 2 — Cleaning and engineering (Python / pandas)
- Built the target `readmit_30` = 1 where the source `readmitted` field is `<30`, else 0.
- Sampled to **38,000** rows at an **8.5%** positive rate so the cohort matches the national baseline.
- Bucketed the primary diagnosis (`diag_1`, ICD-9) into seven readable conditions.
- Assigned each row one of **12 Fraser Health** acute-site labels (random — see limitations).

### Step 3 — The risk score (transparent rules, in SQL)
Each discharge earns points on four routinely recorded factors:

| Factor (column) | Rule | Points |
|---|---|---|
| Prior admissions (`number_inpatient`) | ≥3 / 1–2 / 0 | 4 / 2 / 0 |
| Length of stay (`time_in_hospital`) | ≥8 / 4–7 / <4 days | 2 / 1 / 0 |
| Discharge destination (`discharge_disposition_id`) | home / transfer / other | 0 / 2 / 1 |
| ER visits (`number_emergency`) | ≥1 / 0 | 1 / 0 |

Prior admissions carries the most weight because it is the strongest signal in the
data. The score is a small integer — an **ordinal ranking for triage**, not a
calibrated probability.

### Step 4 — Ranking into tiers (`NTILE`)
`NTILE(100)` sorts every discharge into 100 equal buckets by score, highest first.
**High = top 15 buckets, Medium = next 35, Low = the rest.** Because tiers are set
by percentile, the High tier is always the riskiest 15% no matter how the raw score
distribution shifts.

### Step 5 — Five SQL views
`v_risk_scored` (score) → `v_risk_ranked` (rank + tier) → `v_tier_summary`
(the findings) → `v_site_benchmark` (sites vs 8.5% target) → `v_reality_check`
(modeled vs real CIHI). Each has one job and builds on the previous one.

### Step 6 — The reality check
I loaded real CIHI 2024-25 rates and compared. Fraser Health's real rate is 9.7%,
so my cohort sits in a believable range. The method transfers; the random site
labels do not.

### Step 7 — The dashboard
Power BI, three role-based pages: executive (are we above/below the 8.5% target),
operations (who is in the high-risk 15%), site (which sites run hot).

---

# PART 4 — THE TWO FINDINGS

**Finding 1 — Concentration.** The riskiest 15% of patients account for 28% of all
30-day returns (a 1.9× lift). A short, rankable list captures most of the returns.

**Finding 2 — The gradient (the proof it works).** The actual readmission rate
climbs cleanly across tiers: 5.3% (Low) → 9.9% (Medium) → 15.9% (High), about a
3× spread. That monotonic climb is a discrimination check — it shows the ranking
sorts by genuine risk, not noise. It lives in the slide 5 tier key and in Part 2.

---

# PART 5 — THE QUESTIONS YOU WILL GET (with answers)

**"Why rules instead of machine learning?"**
Transparency and trust. A clinician can read the four rules and see why a patient
was flagged; "the model said so" is not actionable on a ward. It trades a little
predictive power for an explanation anyone can audit. I'd test it against a trained
model as a next step.

**"Walk me through the SQL."**
Five layered views. `v_risk_scored` adds the point score; `v_risk_ranked` uses
NTILE to rank and cut tiers; `v_tier_summary` produces both findings;
`v_site_benchmark` compares sites to the 8.5% target; `v_reality_check` joins my
rates to the real CIHI numbers. Each builds on the one before it.

**"How do you know the ranking works?"**
The rate climbs 5% → 10% → 16% across tiers (validity), and the overall rate lines
up with CIHI's real 9.7% (external plausibility). If it were noise, the tiers would
look alike; they don't.

**"Your data is US and modeled — why should Fraser Health care?"**
The *method* transfers. The same four fields exist in any Canadian discharge
record, and I benchmarked against real CIHI numbers. On real data you'd re-fit the
weights, but the approach is the deliverable.

**"The site labels are random — isn't that misleading?"**
That's why I flag it. The public data has no hospital field, so I assigned the 12
sites at random for the dashboard mechanic. The site *benchmarking view* is the
deliverable; the specific rankings are illustrative and I say so.

**"Where does ~180 come from?"**
The High tier has 907 returns. Discharge-planning programs cut readmissions ~15–25%
in the literature; at 20% that's ~180 avoided — by acting on 1 in 7 patients. I
state the assumption; it's an illustrative business case, not a promise.

**"The outcome is only ~8.5% positive — how would you handle that imbalance if you modeled it?"**
That's part of why I went rules-first. A trained model would need class weights or
resampling, and I'd evaluate with precision-recall and lift, not raw accuracy,
which is misleading at that base rate.

**"You say the cause is the care transition (slide 8) but also that the model doesn't explain why (slide 10) — which is it?"**
Two different things. Slide 8 is the *population-level* why, from published
research (CIHI, Coleman's care-transitions trials, Shepperd's discharge-planning
review). Slide 10 is about *my model*: it ranks who is likely to return; it does
not itself prove causation for an individual patient. My model finds the who;
the literature supplies the why.

**"How would this get deployed?"**
The score runs at discharge in SQL, exports to Power BI, and refreshes on a
schedule. The operations view surfaces the flagged 15% so the discharge team can
act that day.

---

# PART 6 — 60-SECOND SUMMARY TO MEMORISE

"Readmissions are common and costly, but hospitals only measure them after the
fact. I built a transparent, rule-based risk score on 38,000 public discharges,
using four routine factors, and ranked patients into tiers with SQL. The riskiest
15% drive 28% of all 30-day returns — a 1.9× lift — and the readmission rate climbs
cleanly from 5% to 16% across the tiers, which proves the ranking is picking up real
risk. I sanity-checked it against Fraser Health's real CIHI rate of 9.7%, and I was
honest that the site labels are illustrative. Acting on that flagged 15% with
discharge planning and early follow-up could avoid roughly 180 readmissions in this
cohort. It's all reproducible — Python, five SQL views, Power BI."
