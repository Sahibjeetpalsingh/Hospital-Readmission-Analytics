# Hospital Readmission Analytics — Deep Dive

> Read top to bottom. Every section builds on the one before it. By the end you
> will understand every piece of this project and be able to defend every choice.

---

# CHAPTER 1 — THE BIG PICTURE

## What is this project, in plain English?

When a patient is discharged from hospital, some of them come back within 30 days.
That is a **readmission**. It is common (about 1 in 10), it is expensive, and it is
one of the standard ways health systems measure quality — because a readmission
usually means something in the *system* went wrong, not just the illness.

Health authorities already **measure** their readmission rate. What they don't have
is a simple, transparent way to know, *at the moment of discharge*, **which patients
are most likely to come back** — so they can focus limited follow-up on them.

This project builds exactly that: a transparent risk score, a ranking, and a
dashboard, all reproducible from public data.

## Why does readmission matter?

Imagine you're a discharge nurse with time to make follow-up calls to only 15% of
today's discharges. Which 15%? Calling at random is a coin flip. This project gives
you a ranked list, so the calls go to the people most likely to bounce back.

At the system level: readmissions cost the Canadian system on the order of billions
a year and affect roughly 200,000 people. Cutting even a fraction of the avoidable
ones is real money and real patient benefit.

---

# CHAPTER 2 — THE DATA

## Where it comes from

**UCI Diabetes 130-US Hospitals (1999–2008).** 101,766 inpatient encounters across
130 US hospitals, each already labelled with 30-day readmission status. It is a
well-known public benchmark dataset.

## Why not real Fraser Health data?

Real patient-level data is protected under BC's **FIPPA**. A student cannot obtain
it. So the honest, defensible approach is: build on open data, then validate the
*output* against Fraser Health's real, published (aggregate) CIHI numbers. That is
exactly what the reality-check step does.

## What I kept

From 50 raw columns I use nine, and engineer three more. The nine carry the target,
the four risk factors, and the fields needed to bucket conditions and label sites.
(Full detail: `data_dictionary.md`.)

---

# CHAPTER 3 — CLEANING AND ENGINEERING

Done in Python (`build_dataset.py`). The important decisions:

1. **Target.** `readmit_30 = 1` where source `readmitted = "<30"`, else 0. The
   ">30" and "NO" cases are both 0 — we only care about the 30-day window, which is
   the standard clinical measure.
2. **Sampling to 38,000 at 8.5%.** The raw positive rate isn't the Canadian
   baseline, so I sampled to a cohort whose readmission rate (~8.5%) matches the
   national figure. This makes shares and rates read realistically. (See
   `assumptions_log.md`, A2.)
3. **Condition buckets.** `diag_1` (ICD-9 code) grouped into Circulatory,
   Respiratory, Digestive, Diabetes, Genitourinary, Injury, Other. Raw ICD-9 codes
   are unreadable; buckets make the dashboard human.
4. **Site labels.** Each row gets one of 12 Fraser Health acute sites. **Assigned
   at random** — the public data has no hospital field. This is the single most
   important caveat in the whole project (see Chapter 7).

Result: `readmission_fact.csv`, **38,000 rows, 12 columns, zero nulls.**

---

# CHAPTER 4 — THE RISK SCORE

## The philosophy: rules, not a black box

I chose a **transparent, rule-based score** over a trained model on purpose. In a
clinical setting the output has to be *explainable*: "this patient has four prior
admissions, an eight-day stay, and went to a facility, not home" is something a
ward can act on. "The neural net said 0.73" is not. I trade a little predictive
power for an auditable rule anyone can read.

## The four factors and their rules

```sql
  CASE WHEN number_inpatient >= 3 THEN 4
       WHEN number_inpatient BETWEEN 1 AND 2 THEN 2 ELSE 0 END        -- prior admissions
+ CASE WHEN time_in_hospital >= 8 THEN 2
       WHEN time_in_hospital BETWEEN 4 AND 7 THEN 1 ELSE 0 END        -- length of stay
+ CASE WHEN discharge_disposition_id = 1 THEN 0
       WHEN discharge_disposition_id IN (2,3,4,5,22,23) THEN 2 ELSE 1 END  -- destination
+ CASE WHEN number_emergency >= 1 THEN 1 ELSE 0 END                   -- ER visits
```

**Why these four, and why these weights:**
- **Prior admissions** — the strongest signal in the literature and the data, so it
  carries the most weight (up to 4 points). A history of admissions predicts future ones.
- **Length of stay** — a proxy for how sick and complex the stay was.
- **Discharge destination** — going home (id 1) is lowest risk; a transfer to
  another facility (ids 2,3,4,5,22,23) means the patient couldn't manage independently.
- **ER visits** — recent emergency use signals instability.

The score is a small integer. It is an **ordinal ranking** for triage — good for
"who is riskier than whom," not a calibrated probability of return.

---

# CHAPTER 5 — RANKING AND THE FIVE VIEWS

## NTILE and the tiers

`NTILE(100) OVER (ORDER BY risk_score DESC)` puts every discharge into one of 100
equal-sized percentile buckets, riskiest first. Then:
- **High** = percentiles 1–15 (the riskiest 15%)
- **Medium** = 16–50 (next 35%)
- **Low** = 51–100 (bottom 50%)

Using percentiles means the tier definition is stable even if the raw score
distribution changes between data refreshes.

## The five layered views (`sql/views.sql`)

| View | Job | Feeds |
|---|---|---|
| `v_risk_scored` | Score every discharge | everything below |
| `v_risk_ranked` | NTILE rank + High/Medium/Low tier | the summary and export |
| `v_tier_summary` | Discharges, returns, rate, shares per tier | **both findings** |
| `v_site_benchmark` | Each site vs the 8.5% target | the Site dashboard page |
| `v_reality_check` | Modeled site rate vs real CIHI rate | the reality-check slide |

Layering is intentional: each view does one thing and reads off the one before it,
so a reviewer can follow the logic top to bottom instead of untangling one giant query.

---

# CHAPTER 6 — THE FINDINGS

## Finding 1 — Concentration (the headline)

| Tier | Discharges | Returns | Rate | Share of patients | Share of returns |
|---|---|---|---|---|---|
| High | 5,700 | 907 | 15.9% | 15% | **28.1%** |
| Medium | 13,300 | 1,311 | 9.9% | 35% | 40.6% |
| Low | 19,000 | 1,012 | 5.3% | 50% | 31.3% |

The High tier is **15% of patients but 28% of returns** — a **1.9× lift**. Returns
concentrate in a small, findable group.

## Finding 2 — The risk gradient (the proof)

The readmission **rate** climbs monotonically: **5.3% → 9.9% → 15.9%**, about a 3×
spread from Low to High. This is a discrimination check: it proves the ranking is
ordering patients by genuine risk. If the score were meaningless, the three tiers
would have near-identical rates.

## The reality check

Real CIHI 2024-25 rates: **Fraser Health 9.7%, Canada 9.4%, BC 9.9%.** My cohort's
8.5% baseline sits just below, which is believable. Per-site real rates range from
Fraser Canyon (12.0%) to Delta (8.4%). Because my site labels are random, my
modeled site order does **not** match the real order — and that's the honest point:
the *method* transfers, the *site labels* don't.

---

# CHAPTER 7 — LIMITATIONS (know these cold)

1. **Modeled cohort.** Public US data shaped to Canadian benchmarks. The weights
   need local validation before anyone trusts the exact numbers.
2. **Rules, not a fitted model.** Transparent, but leaves predictive power on the
   table. Next step: benchmark against a trained model.
3. **Ranks who, not why.** It flags who is likely to return, not the individual
   clinical reason — that needs the patient's chart. (The population-level *why* on
   the deck comes from external research, not from this model.)
4. **Random site labels.** Site rankings are illustrative, not real. Real
   site-level insight needs Fraser Health's own patient data.
5. **Old, condition-specific source.** 1999–2008, diabetes-focused US population.
   Patterns may differ from present-day Canadian acute care.
6. **Class imbalance.** ~8.5% positive. Fine for a rule-based rank; a trained model
   would need class weighting and lift/PR evaluation, not accuracy.

Full stakeholder version: `limitations_disclosure.md`.

---

# CHAPTER 8 — THE STACK

- **Python** (pandas, NumPy) — cleaning, target engineering, sampling, bucketing.
- **DuckDB SQL** — the five analytical views; embedded, no server, runs over a CSV.
- **Power BI** — three role-based dashboard pages.

Everything is reproducible: `python build_dataset.py` then `python analysis.py`
regenerates every number in this document.
