# Limitations Disclosure

Limitations to communicate alongside any finding from this project. Written for
stakeholders and dashboard consumers. Stating these openly is what makes the rest
of the work trustworthy — it is a strength, not an apology.

---

## 1. The site labels are illustrative, not real

The 12 Fraser Health site labels were **assigned at random**, because the public
source dataset has no hospital field. The site-benchmarking view demonstrates the
*mechanic* (each site vs the 8.5% target), but the specific site-by-site rankings do
**not** reflect real facility performance.

**Practical implication:** Never present the modeled site rankings as a real finding
about which Fraser Health hospitals run hot. Real site insight requires Fraser
Health's own patient-level data.

**Disclosure required for:** The Site dashboard page, and any site-level comparison.

---

## 2. It is a modeled cohort, not real local data

The analysis is built on public US data (UCI Diabetes 130-US, 1999–2008) shaped to
Canadian benchmarks. The risk-score **weights** were set from the literature and the
data, not fitted or validated on local outcomes.

**Practical implication:** The *method* transfers — the same four routine fields
exist in any Canadian discharge record, and the output was benchmarked against real
CIHI rates (Fraser Health 9.7%). But the exact numbers need local validation before
they drive real decisions.

**Disclosure required for:** Any headline number (the 28%, the tier rates) presented
as if it were measured on Fraser Health patients.

---

## 3. It ranks who, not why — and it is not causal

The score is a **predictive ranking**, built from factors *correlated* with
readmission. It identifies which patients are likely to return; it does **not**
establish the clinical cause for any individual, and it does not prove causation.

**Practical implication:** The population-level drivers shown (care transition,
follow-up, medication, heart failure/COPD) come from **external research** (CIHI;
Coleman; Shepperd), not from this model. Use the ranking to prioritise; use the
patient's chart to understand the individual reason.

**Disclosure required for:** Any statement that pairs the ranking with a cause.

---

## 4. Rules trade accuracy for transparency

The score is a transparent rule set, not a trained model. This is a deliberate
choice for explainability, but it leaves predictive power on the table.

**Practical implication:** A fitted model (with proper handling of the ~8.5%
class imbalance — class weighting, precision-recall evaluation) would likely rank
somewhat better. The rule-based version should be treated as an interpretable
baseline, with a trained model as the benchmark to beat.

**Disclosure required for:** Any claim about the score's accuracy.

---

## 5. The source data is old and condition-specific

The UCI dataset covers 1999–2008 and is diabetes-focused, US inpatient care.

**Practical implication:** Present-day Canadian acute-care patterns may differ. The
project demonstrates a transferable method, not current epidemiology.

**Disclosure required for:** Any temporal or population-generalisation claim.

---

## 6. The ~180 avoidable readmissions is a projection

The payoff figure assumes a 20% reduction on the flagged tier's 907 returns, based
on published discharge-planning effect sizes (15–25%).

**Practical implication:** It is an illustrative business case, not a measured
result. A local pilot would replace the assumption with a real effect size.

**Disclosure required for:** Any presentation of the ~180 figure.
