# Assumptions Log

Every non-obvious choice in the project, documented as:
- **The assumption** — stated precisely
- **Reasoning** — why this choice was made
- **Alternative considered** — what was rejected and why
- **Invalidating condition** — what would require revisiting it

---

## A1 — The 30-day window defines the target

**Assumption:** `readmit_30 = 1` only when the source `readmitted` field is `<30`;
both `>30` and `NO` are treated as 0.

**Reasoning:** 30 days is the standard clinical and health-system measure of an
avoidable readmission — it's the window that reflects discharge and follow-up
quality. A return after 30 days is generally a new clinical event, not a discharge
failure.

**Alternative considered:** Counting all readmissions (`<30` or `>30`) as positive.
Rejected because it dilutes the signal we care about (the avoidable, transition-
related returns) and doesn't match how CIHI reports.

**Invalidating condition:** If the stakeholder's target metric were a different
window (e.g., 90-day), the target and every downstream number would change.

---

## A2 — Sample to 38,000 at an ~8.5% baseline

**Assumption:** The cleaned cohort is sampled to 38,000 rows with a positive
(readmission) rate of about 8.5%, chosen to match the national baseline.

**Reasoning:** The raw dataset's positive rate is not the Canadian rate. Sampling to
~8.5% makes the cohort behave realistically, so tier shares and rates are
interpretable against real benchmarks (Canada 9.4%, Fraser Health 9.7%). 38,000 is a
round, computationally light size that is still large enough for stable percentiles.

**Alternative considered:** Using the full raw file at its native positive rate.
Rejected because the shares and rates would not map onto the real-world figures the
reality check compares against, weakening the whole narrative.

**Invalidating condition:** If a stakeholder wanted the true empirical rate of the
source population preserved, resampling would be dropped and the numbers re-derived.

---

## A3 — Site labels are assigned at random

**Assumption:** Each discharge is randomly assigned one of 12 Fraser Health acute-
site labels.

**Reasoning:** The public dataset has **no hospital field**. To demonstrate the
site-benchmarking *mechanic* (each site vs the 8.5% target, the Site dashboard
page), labels are needed. Random assignment builds the mechanic without pretending
to real site performance.

**Alternative considered:** (a) Dropping the site dimension entirely — rejected
because it removes a genuine dashboard capability the role expects. (b) Assigning
sites by some proxy — rejected because any proxy would imply a real relationship
that doesn't exist and would be more misleading than honest randomness.

**Invalidating condition:** Access to real patient-level data with a true facility
field. Then labels would be real and site rankings would become genuine insight.
**This is the project's most important caveat and is disclosed on the deck and in
the limitations file.**

---

## A4 — Rule-based score with hand-set integer weights

**Assumption:** The risk score is a transparent integer sum of four factors with
weights set from the literature and the data (prior admissions heaviest), not fitted
by a model.

**Reasoning:** Interpretability is the point. A clinician must be able to read why a
patient was flagged. The score is used as an **ordinal ranking** for triage, where
exact calibration matters less than correct ordering — and the risk gradient
(5%→16% across tiers) confirms the ordering works.

**Alternative considered:** A fitted model (logistic regression, gradient boosting).
Rejected for this version because it sacrifices transparency; explicitly named as
the next step in the roadmap.

**Invalidating condition:** A deployment context that values marginal accuracy over
explainability, or evidence that the hand-set weights order patients worse than a
trained model.

---

## A5 — Tiers defined by percentile, not raw score

**Assumption:** Tiers are High = NTILE percentiles 1–15, Medium = 16–50, Low =
51–100, rather than fixed score thresholds.

**Reasoning:** Percentile cutoffs keep the tier sizes stable (always the riskiest
15% / next 35% / rest) even if the raw score distribution shifts between data
refreshes. The 15% cutoff is chosen because it's a realistic size for a targeted
follow-up program.

**Alternative considered:** Fixed score thresholds (e.g., score ≥5 = High).
Rejected because tier sizes would drift with the distribution, making the follow-up
program's workload unpredictable.

**Invalidating condition:** A fixed operational capacity that maps to a specific
score rather than a percentage of patients.

---

## A6 — The ~180-avoidable-readmissions figure uses a 20% reduction

**Assumption:** The illustrative payoff assumes a follow-up program reduces the
flagged tier's readmissions by 20%, giving ~180 avoided (907 × 0.20).

**Reasoning:** Published discharge-planning and care-transition programs (Coleman;
Shepperd) report reductions roughly in the 15–25% range. 20% is a mid-range,
defensible figure. It is presented explicitly as a projection with a stated
assumption, not a measured result.

**Alternative considered:** Omitting a payoff number entirely — rejected because a
quantified opportunity is what turns analysis into a business case. Claiming a
single "the project will save X" figure — rejected as overclaiming.

**Invalidating condition:** A local pilot measuring the actual reduction, which
would replace the assumption with a real effect size.

---

## A7 — Condition buckets from `diag_1` ICD-9 ranges

**Assumption:** The primary diagnosis code is grouped into seven readable
categories (Circulatory, Respiratory, Digestive, Diabetes, Genitourinary, Injury,
Other).

**Reasoning:** Raw ICD-9 codes are unreadable to a non-technical audience; buckets
make the dashboard human and enable condition-level slicing.

**Alternative considered:** Keeping raw codes — rejected as unusable for
stakeholders. A finer taxonomy — rejected as unnecessary detail for this scope.

**Invalidating condition:** A clinical requirement for specific sub-conditions
(e.g., separating heart failure from other circulatory diagnoses).
