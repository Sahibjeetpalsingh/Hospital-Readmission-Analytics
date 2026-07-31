<div align="center">

# Hospital Readmission Analytics & Risk Stratification

*A portfolio project that started with "flag the patients most likely to come back" and turned into a question about how much a small, catchable group really drives, and whether you can trust a risk score you can actually read.*

[![Python](https://img.shields.io/badge/Python-Pipeline-3776AB?style=flat-square&logo=python&logoColor=white)](https://github.com/Sahibjeetpalsingh/Hospital-Readmission-Analytics)
[![DuckDB](https://img.shields.io/badge/DuckDB-Analytical_Database-FFC107?style=flat-square)](https://github.com/Sahibjeetpalsingh/Hospital-Readmission-Analytics)
[![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black)](https://github.com/Sahibjeetpalsingh/Hospital-Readmission-Analytics)
[![License: MIT](https://img.shields.io/badge/License-MIT-f2c94c?style=flat-square)](LICENSE)

</div>

<br>

## The Finding, In One Picture

<p align="center">
  <img src="docs/images/dashboard_executive.png" width="820" alt="Executive Overview dashboard page" />
</p>

Thirty-eight thousand discharges. An 8.5% baseline readmission rate, which is roughly 1 in 11 and matches CIHI's national figure. On its own that number tells you almost nothing about where to spend a follow-up nurse's time, because it treats every discharge as equally risky. They are not. When you rank each discharge by a simple risk score and take the highest-scoring 15%, that slice accounts for 28% of everyone who comes back within 30 days. A group that is one-seventh of the discharges carries closer to a third of the returns, and that concentration is the entire reason risk stratification is worth doing.

<br>

---

## Key Findings

The returns are not spread evenly, they clump. The highest-risk 15% of discharges (the "High" tier) captures 28% of all 30-day readmissions, at a readmission rate of 15.9% against the 8.5% baseline, which is close to a 1.9x lift over an untargeted approach. Prior inpatient history is the single strongest signal, a patient with three or more previous inpatient stays behaves very differently from a first-time admission regardless of anything else on the chart. Across the 12 acute sites the readmission rate ranges from 7.5% to 9.4%, so even against a shared 8.5% internal target the sites separate into ones running hot and ones running under. None of this requires a black-box model, the whole thing runs on four readable rules, which is the point: a bed manager or a discharge nurse can look at why a patient was flagged and decide whether they agree. The headline number here is the 28%, and running the analysis yourself prints the same figure every time.

<br>

---

## The Starting Point: A Question, Not a Model

Most readmission projects reach for a machine-learning classifier on the first day. This one started with a decision, not an algorithm: **if I could only give a follow-up team one list, which discharges should be on it, and how much of the problem would that list actually cover?**

Readmissions are common, expensive, and partly preventable. CIHI puts the cost of unplanned readmissions in Canada at roughly **$2.3 billion a year**, and pegs the national 30-day rate at about **8.5%**, or 1 in 11. If a hospital could reliably identify the discharges most likely to bounce back and put a phone call, a medication review, or a home visit in front of them, that is where the money and the harm both concentrate. So the question was never "can I predict readmission to four decimal places." It was "can I build something a ward can actually use, and be honest about what it catches and what it misses."

<br>

---

## Chapter 1: Before the Code, the Thinking

### Who is this for?

Three people look at readmission data and need completely different things from it. An executive wants one number: is our overall rate above or below the target, and is it moving. An operations lead wants the risk tiers: which discharges are the high-risk group, and how much of the return volume sits in that group so they can size the follow-up program. A site manager wants the league table: where does my hospital sit against the internal target and against my peers.

I built the whole thing around those three audiences from the start, because the audience decides which number goes on which page.

| Audience | The question they walk in with | The page they get |
|:---|:---|:---|
| **Executive** | Are we above or below the 8.5% target, and is it moving? | Executive page: overall rate vs target, split by condition |
| **Operations lead** | Who is the high-risk group, and how much of the return volume sits there? | Operational page: the three risk tiers and each tier's share of returns |
| **Site manager** | Where does my hospital sit against the target and against my peers? | Site page: all 12 hospitals against the 8.5% target line |

### What does "readmission" actually mean here?

The target is a 30-day return. In the source data each encounter is labelled `<30`, `>30`, or `NO`, and only `<30` counts as a readmission for this project. That is the window health systems actually track, because a return within 30 days is the one most likely to be tied to the original stay rather than a new, unrelated problem. Everything downstream scores against that single definition, so it is worth stating plainly up front.

### What is modelled versus measured?

This is the honest part, and it belongs at the top, not in a footnote. The analysis runs on a real public dataset, but two things are deliberately constructed so the project matches the Canadian framing it is built around. I would say all of this out loud in an interview.

| Element | Real or constructed | Why it is done this way |
|:---|:---|:---|
| The 101,766 encounters and every clinical field | Real | UCI's Diabetes 130-US Hospitals dataset. Prior admissions, length of stay, discharge destination, and diagnosis are all genuine fields. |
| 8.5% baseline readmission rate | Constructed by sampling | The raw rate is 11.2%. I down-sampled the returns so the baseline lands exactly on CIHI's 8.5% national benchmark, which is what the dashboard compares against. |
| The 12 acute hospital sites | Constructed | The dataset has no hospital column, so I assigned Fraser Health's 12 acute sites to make site benchmarking possible. |
| The 28% capture, the risk tiers, the site gaps | Real output | These are produced by the risk view running over the data. Whatever the script prints is what goes on the resume. |

> **The point of this step:** none of the constructed pieces change the method. The stratification and benchmarking are exactly what you would run on real Fraser Health data. Being upfront about which numbers are measured and which are framed is the difference between a defensible project and one that falls apart under the first hard question.

<br>

---

## Chapter 2: The Design Decisions

Every choice below is documented with the reasoning, not just the action, so each one can be defended if a reviewer pushes on it. This is the same discipline as an assumptions log: the "why" is the part that matters.

| ID | Decision | Why, not just what |
|:---:|:---|:---|
| D1 | Only `<30` counts as a readmission | The 30-day window is the standard health systems track and the return most likely tied to the original stay. `>30` and `NO` become the negative class. |
| D2 | Down-sample returns until the baseline is 8.5% | The raw rate is 11.2%. Matching CIHI's national 8.5% makes the dashboard's target line meaningful and keeps the framing honest. |
| D3 | Drop discharge dispositions 11, 13, 14, 19, 20, 21 | These are expired and hospice discharges. A patient in that group cannot be readmitted, so keeping them would inflate the denominator and understate the rate. |
| D4 | Assign the 12 Fraser Health acute sites | The dataset has no facility column. Assigning sites is the only way to demonstrate site benchmarking, and it is labelled as constructed everywhere it appears. |
| D5 | Bucket ICD-9 `diag_1` into 7 readable conditions | Raw ICD-9 codes mean nothing to a manager. Circulatory, Respiratory, Digestive, Diabetes, Genitourinary, Injury, and Other make the condition slicer usable. |
| D6 | Rule-based score, weights from domain reasoning | Transparency beats a marginal accuracy gain when the output is meant to change what happens to a patient. A nurse can read the rule and agree or disagree. |
| D7 | Prior inpatient stays carry the most weight (up to 4 points) | It is the strongest readmission signal in the data. A patient who keeps coming back is the clearest tell there is. |
| D8 | Tiers are High (top 15%), Medium (next 35%), Low (rest) | 15% is roughly the size of a follow-up caseload a ward can actually staff. The remaining split shows the full risk gradient rather than a single cut. |
| D9 | Rank with `NTILE(100)` over the score | Percentile ranking stays stable as the row count changes and avoids hard-coding a score threshold that would drift with the data. |
| D10 | Fix every random seed to 42 | The download, the sample, and the site assignment are all reproducible. Anyone who runs the pipeline gets the same 38,000 rows and the same 28%. |

<br>

---

## Chapter 3: The Risk Score, Built to Be Read

I chose a transparent, rule-based score over a machine-learning model on purpose. A model can hand a ward a probability, but it cannot tell a nurse *why* this patient scored high, and in a care setting that "why" is what earns trust. So every discharge earns points from four plain rules, each one a factor that genuinely pushes readmission risk up.

| Factor | Condition | Points |
|:---|:---|:---:|
| Prior inpatient stays | 3 or more | 4 |
| Prior inpatient stays | 1 to 2 | 2 |
| Length of current stay | 8+ days | 2 |
| Length of current stay | 4 to 7 days | 1 |
| Discharge destination | transfer or facility (not home) | 1 to 2 |
| Recent emergency visits | any | 1 |

The full logic lives in [`sql/views.sql`](sql/views.sql) as the `v_risk_scored` view. Prior inpatient history carries the most weight because it is the strongest signal in the data. Being sent somewhere other than home adds points because a transfer usually means the patient was not well enough to manage independently. The score is a small integer, and the tier cutoffs are applied by percentile-ranking that score, so the High tier is always the riskiest 15% no matter how the raw distribution shifts.

> **Why rules and not a model?** Because "the model said so" is not an answer a clinician can act on. "This patient has four prior admissions, an eight-day stay, and went to a facility instead of home" is. Trading a little predictive power for an explanation anyone on the ward can read is the right call when the output is meant to change what happens to a real patient.

<br>

---

## Chapter 4: What the Data Actually Shows

### The returns concentrate in the top tier.

<p align="center">
  <img src="docs/images/dashboard_risk.png" width="820" alt="Risk Stratification dashboard page" />
</p>

Split the discharges into three bands by score: High is the riskiest 15%, Medium the next 35%, Low the remaining half. The High tier is one-seventh of the discharges but holds 28% of the returns, at a 15.9% readmission rate. The Low tier is half of all discharges yet holds only 31% of returns at a 5.3% rate. That gap, a High-tier patient being roughly three times as likely to return as a Low-tier one, is what makes a targeted follow-up program worth running instead of treating every discharge the same.

| Risk band | Discharges | Returns | Readmit rate | Share of returns |
|:---|---:|---:|---:|---:|
| High (top 15%) | 5,700 | 907 | 15.9% | 28.1% |
| Medium | 13,300 | 1,311 | 9.9% | 40.6% |
| Low | 19,000 | 1,012 | 5.3% | 31.3% |

### Sites separate against a shared target.

<p align="center">
  <img src="docs/images/dashboard_site.png" width="820" alt="Site Benchmarking dashboard page" />
</p>

Give all 12 sites the same 8.5% internal target and they fan out from 7.5% to 9.4%. Mission Memorial and Eagle Ridge sit almost a full point above the line, Abbotsford Regional and Fraser Canyon a full point below. On real data this is exactly the view that starts the right conversation: not "the province has a readmission problem," but "these two sites are running hot, what is different about their discharges." (Here the site labels are assigned rather than measured, so the spread reflects the sampling, but the benchmarking mechanic is the deliverable.)

| Hospital | Readmit rate | Gap vs 8.5% target |
|:---|---:|---:|
| Mission Memorial | 9.4% | +0.9 |
| Eagle Ridge | 9.3% | +0.8 |
| Burnaby | 8.9% | +0.4 |
| Delta | 8.8% | +0.3 |
| Surrey Memorial | 8.7% | +0.2 |
| Ridge Meadows | 8.5% | 0.0 |
| Peace Arch | 8.5% | 0.0 |
| Royal Columbian | 8.5% | 0.0 |
| Langley Memorial | 8.2% | -0.3 |
| Chilliwack General | 8.1% | -0.4 |
| Abbotsford Regional | 7.6% | -0.9 |
| Fraser Canyon | 7.5% | -1.0 |

<br>

---

## Chapter 5: What This Analysis Cannot Tell You

A finding without its limitations is half an answer. These are the boundaries I would put on the table before anyone acted on the numbers.

| # | Limitation | What it means in practice |
|:---:|:---|:---|
| L1 | It is a US diabetes cohort, not Fraser Health data | The method transfers cleanly, but the specific weights should be re-validated against local data before anyone acts on a flag. |
| L2 | The 8.5% baseline is sampled, not observed | I down-sampled to match CIHI's national rate. On real data the baseline would be whatever the population actually is. |
| L3 | The 12 sites are assigned | Site-level differences here reflect the random assignment, not real facility performance. The benchmarking view is the deliverable, not the site rankings themselves. |
| L4 | The score is rule-based, not fitted | Weights come from domain reasoning, not from training on outcomes. That buys transparency and costs some predictive lift. |
| L5 | Every patient in the cohort is a diabetes encounter | The condition mix is skewed toward diabetic populations, so the condition breakdown is illustrative rather than representative of a general hospital. |
| L6 | Only the primary diagnosis is scored | Comorbidities in `diag_2` and `diag_3` are not used, so a complex patient with a mild primary diagnosis can be under-scored. |
| L7 | No urgency or acuity mix | Two patients with the same length of stay can carry very different risk. The score does not see how sick they actually were. |
| L8 | No outcome data beyond the return flag | This measures who comes back, not whether the readmission was preventable or what happened when they did. |

> **Why put this in the README?** Because the fastest way to lose a stakeholder is a finding that collapses under "did you account for...". Putting the boundaries next to the numbers signals the hard questions were already asked and answered.

<br>

---

## Chapter 6: The SQL, Built for Reuse

The risk layer is five named, layered DuckDB views sitting on top of the fact table. Each has one job and builds on the one before it, so a reviewer can read them top to bottom and the next question never means rebuilding anything. Full definitions are in [`sql/views.sql`](sql/views.sql).

### `v_risk_scored`
Adds a single `risk_score` column to every discharge by summing the four scoring rules. Because it is a view and not a materialized table, the score always reflects the current fact table, and the rules are readable in one place instead of buried in application code.

### `v_risk_ranked`
Ranks every discharge with `NTILE(100)` and assigns a tier: High (top 15%), Medium (next 35%), Low (the rest). This is the reusable ranking everything else stands on, and the flag threshold (15) is the only number you would change to resize the follow-up program.

### `v_tier_summary`
Rolls up the ranked discharges by tier and reports discharges, returns, readmission rate, share of patients, and share of returns. This one view produces both findings: the concentration (the top 15% hold 28% of returns) and the risk gradient (the readmission rate climbs 5% to 16% across the tiers).

### `v_site_benchmark`
Aggregates readmission rate by hospital and computes each site's gap against the 8.5% target. This feeds the Site dashboard page and its target line.

### `v_reality_check`
Joins the modeled site rate to Fraser Health's real CIHI rate, so the honesty check on slide 7 is itself a query, not a hand-made table.

<br>

---

## The Dataset

**Source:** UCI Machine Learning Repository, Diabetes 130-US Hospitals (1999-2008)
**Coverage:** 101,766 inpatient encounters, each labelled with 30-day readmission status
**Sampled to:** 38,000 discharges at an 8.5% baseline

| Column | What it measures | Role here |
|:---|:---|:---|
| `readmitted` | `<30`, `>30`, or `NO` | Source of the `readmit_30` target (1 if `<30`) |
| `number_inpatient` | Prior inpatient admissions | Heaviest factor in the risk score |
| `time_in_hospital` | Length of the current stay, in days | Second risk factor |
| `discharge_disposition_id` | Where the patient was discharged to | Third risk factor (home vs transfer) |
| `number_emergency` | Recent emergency visits | Fourth risk factor |
| `diag_1` | Primary ICD-9 diagnosis | Bucketed into readable condition categories |
| `age` | 10-year age band | Segmentation and dashboard slicer |

### Derived fields (added by the pipeline)

| Field | How it is built |
|:---|:---|
| `readmit_30` | 1 where `readmitted` is `<30`, else 0 |
| `hospital` | One of Fraser Health's 12 acute sites, assigned at build time |
| `condition` | `diag_1` grouped into Circulatory, Respiratory, Digestive, Diabetes, Genitourinary, Injury, or Other |
| `risk_score` | Sum of the four scoring rules, computed in the SQL view |
| `risk_band` | High (top 15%), Medium (next 35%), Low (rest) |

<br>

---

## Project Structure

```
hospital-readmission-analytics/
│
├── data/                       Not tracked in version control
│   ├── diabetic_data.csv        Raw UCI file (downloaded by the pipeline)
│   ├── readmission_fact.csv     38k-row discharge fact table (generated)
│   └── readmission_scored.csv   Fact table + risk_score + risk_band (generated)
│
├── build_dataset.py            Download, clean, sample to 38k at 8.5%, add sites + conditions
├── analysis.py                 Run the five SQL views, print the findings, export the scored CSV
│
├── sql/
│   └── views.sql               Five layered views: score, rank, tier summary, site, reality
│
├── powerbi/
│   └── dashboard_guide.md       Step-by-step for the 3-page Executive / Operational / Site report
│
├── docs/
│   └── images/                  Charts used in this README
│
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

<br>

---

## How to Reproduce

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

Requires Python 3.10 or later.

### 2. Build the dataset

```bash
python build_dataset.py
```

This downloads the UCI file the first time, removes discharges that cannot be readmitted (expired, hospice), down-samples to 38,000 rows at an 8.5% baseline, assigns the 12 sites and condition buckets, and writes `data/readmission_fact.csv`. If your network blocks the download, grab `diabetic_data.csv` from the [UCI page](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) or its Kaggle mirror and drop it in `data/`, and the script picks it up.

### 3. Run the analysis

```bash
python analysis.py
```

Prints the baseline, the top-15% capture figure, the risk-tier table, and the per-site benchmarking, then writes `data/readmission_scored.csv` for Power BI.

### 4. Build the dashboard

Open Power BI Desktop, load `data/readmission_scored.csv`, and follow [`powerbi/dashboard_guide.md`](powerbi/dashboard_guide.md) for the three pages and the DAX measures.

<br>

---

## Tech Stack

| Layer | Technology | Why this, not something else |
|:---|:---|:---|
| **Cleaning and sampling** | Python, pandas, NumPy | Handles the one-time reshape, the 8.5% down-sample, and the condition bucketing. |
| **Analytical database** | DuckDB | Embedded, no server, runs the risk view straight over a CSV, and Power BI connects cleanly. |
| **Risk logic** | Five layered DuckDB SQL views | Score, rank, tier summary, site benchmark, and reality check each live as a readable named view, so the rules are auditable and the next question does not mean rebuilding anything. |
| **Dashboard** | Power BI Desktop | The three-tier report is the deliverable a health analyst role expects: cards, slicers, and a target line. |

<br>

---

## What I Would Do Differently

With real, patient-level Fraser Health data instead of a sampled US cohort, three things change. First, I would fit the risk weights against actual outcomes and compare that model to the rule-based score, keeping the rules as the explainable baseline and only trading up if the lift justified losing transparency. Second, I would bring in urgency and acuity so the score can tell apart two patients with the same length of stay but very different risk. Third, I would add a follow-up loop: track which flagged patients got an intervention and whether it changed their return rate, so the score stops being a static list and starts learning what actually works.

The current project measures where the risk concentrates. The real operational win is acting on it and measuring whether the action helped, and that needs data this public file does not carry. Naming that boundary is part of doing the analysis honestly.

<br>

## Real Fraser Health numbers, and the real "why" (added post-hoc)

The site labels in this project were assigned at random, since the public dataset has
no hospital field. After building it, I pulled Fraser Health's actual **2024-2025 CIHI
readmission rate** to check the method against reality.

| Level | Rate (risk-adjusted per 100) |
|:---|---:|
| Canada | 9.4% |
| British Columbia | 9.9% (flagged below-average, trend weakening) |
| Fraser Health (overall) | 9.7% |

The real site rankings do **not** match the constructed ones, and that is exactly the
point: the risk-stratification **method transfers**, but real site-level insight would
need real patient-level data, not random labels. Fraser Canyon is the real hottest site
(12.0%) yet the lowest in the constructed data.

<p align="center"><img src="docs/images/real_vs_constructed.png" width="760" alt="Constructed vs real Fraser Health readmission rate by site"/></p>

**The real drivers (why it happens).** Per CIHI's own rationale, readmission is a system
signal, not just a sick patient: it is driven by the quality of inpatient and outpatient
care, the effectiveness of the **care transition** at discharge, and the availability of
**community-based disease-management** programs. Not all returns are avoidable, but
interventions during and after the stay measurably reduce them.

**What reduces it (evidence-based levers).** Structured discharge planning (Shepperd,
Cochrane), timely primary-care follow-up (Misky/Coleman, the Care Transitions
Intervention), medication reconciliation, and focusing on potentially avoidable
conditions (Friedman & Basu). See [`docs/evidence_why_and_what_works.md`](docs/evidence_why_and_what_works.md).

The constructed 38,000-row analysis and its 28% capture finding are unchanged; these real
numbers and drivers are a separate, clearly labelled reference check. Source: CIHI,
*All Patients Readmitted to Hospital* (risk-adjusted rate per 100, 2024-2025).

<br>

---

---

<div align="center">

**Sahibjeet Pal Singh**

[GitHub](https://github.com/Sahibjeetpalsingh) · [LinkedIn](https://linkedin.com/in/sahibjeet-pal-singh-418824333) · [Portfolio](https://sahibjeetpalsingh.netlify.app/)

*Built as a portfolio project to demonstrate end-to-end healthcare analytics: from public data to a documented, stakeholder-ready risk view and dashboard.*

</div>
