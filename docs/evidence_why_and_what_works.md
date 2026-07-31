# Why readmissions happen, and what reduces them (real evidence)

Source: CIHI, *All Patients Readmitted to Hospital* indicator methodology, and the
peer-reviewed references it cites. This is the real-world backing for the project:
the score finds **who** is high-risk; this is the **why** and the **what to do**.

## What the indicator measures
Risk-adjusted rate of **urgent** readmission within **30 days** of discharge, across
four patient groups: obstetric, pediatric, surgical, medical. Risk-adjusted with
**logistic regression** (Observed ÷ Expected × Canadian average). Data from DAD, HMDB,
NACRS. Lower is better.

## The real drivers (CIHI rationale, verbatim sense)
Readmission rates are influenced by:
1. the quality of inpatient and outpatient care;
2. the effectiveness of the **care transition and coordination** (the discharge handoff);
3. the availability and use of effective **community-based disease-management programs**.

"While not all unplanned readmissions are avoidable, **interventions during and after a
hospitalization can be effective in reducing readmission rates.**"

So a return is largely a **system signal** (how well the handoff and follow-up worked),
not just a sick patient. That is why targeting and then acting matters.

## What actually reduces readmissions (cited levers)
- **Structured discharge planning** - Shepperd et al., Cochrane review of discharge
  planning from hospital to home. A tailored plan lowers readmissions.
- **Timely primary-care follow-up** - Misky, Wald & Coleman: patients who see a primary
  care provider soon after discharge are readmitted less (basis of the Care Transitions
  Intervention).
- **Medication reconciliation** at discharge - cuts the adverse-drug events that drive
  many returns.
- **Target potentially avoidable / ambulatory-care-sensitive conditions** - Friedman &
  Basu; Halfon et al.: focus effort on the conditions most preventable.
- **Community-based chronic-disease management** for high-risk patients.

## The real BC / Fraser Health picture (CIHI, 2024-2025, risk-adjusted per 100)
| Level | Rate | Note |
|:---|---:|:---|
| Canada | 9.4 | reference |
| British Columbia | 9.9 | flagged **below-average performance**, trend **weakening** |
| Fraser Health (overall) | 9.7 | fairly flat near 10 over five years |

## How this plugs into the project (the interview line)
The rule-based score answers **who** to focus on (the riskiest 15%, which carried 28%
of returns). The evidence answers **what to do** with them: structured discharge
planning, early primary-care follow-up, and medication reconciliation, concentrated on
that high-risk group. Then **close the loop** and measure whether the intervention
lowered their return rate - which is the project's stated next step.

Sources: CIHI *All Patients Readmitted to Hospital* (indicator methodology and
references): https://www.cihi.ca/en/indicators/all-patients-readmitted-to-hospital

## The specific reason (what the data actually shows)
Two conditions drive most 30-day readmissions in Canada:
- **Heart failure (CHF)** has the **highest readmission rate** - the national all-cause
  30-day heart-failure readmission rate is about **20.6%**, and most of those patients
  are readmitted for heart failure again.
- **COPD** drives the **highest volume** of readmissions (the most total returns),
  because it is so prevalent.
Both are **ambulatory-care-sensitive**: good primary care and early follow-up prevent
many returns. A systematic review found early post-discharge follow-up specifically
lowers HF and COPD readmissions; lower socioeconomic status independently raises COPD
readmission. Patient-level risk rises with multiple comorbidities, prior admissions,
older age, and polypharmacy.

In this project's terms, heart failure falls in the **Circulatory** condition bucket and
COPD in **Respiratory** - the same dimensions the dashboard already segments by.

## Where to get this data
- **CIHI "Your Health System" tool** - yourhealthsystem.cihi.ca - readmission
  indicators; filter by BC or Fraser Health and download the numbers.
- **CIHI indicator pages** - *All Patients Readmitted to Hospital*, plus the four
  sub-indicators (obstetric, pediatric, surgical, medical) that show which group drives it:
  https://www.cihi.ca/en/indicators/all-patients-readmitted-to-hospital
- **CIHI report** *All-Cause Readmission to Acute Care and Return to the Emergency
  Department* (PDF) - condition-level breakdowns.
- **CIHI Model Specification (PDF)** for the indicator - the exact risk-adjustment
  covariates (age, sex, comorbidity, diagnosis groups), i.e. the data-backed predictors.
- **Condition-specific CIHI indicators** - e.g. 30-day readmission after PCI, and
  heart-failure readmission reporting.
- **BC-specific** - BC Ministry of Health / PHSA, and BC Medical Journal readmission
  studies.
- **Insight+** (CIHI) has hospital-level detail but is restricted to health-system
  organizations, not the public.
