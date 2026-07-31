# Power BI dashboard

Three pages built on `data/readmission_scored.csv` (the output of `analysis.py`,
which already has `risk_score` and `risk_band` columns).

## Load the data
1. Open Power BI Desktop -> Get Data -> Text/CSV.
2. Point it at `data/readmission_scored.csv`.
3. Check `readmit_30`, `risk_score`, `time_in_hospital`, `number_inpatient`,
   and `number_emergency` come in as whole numbers, not text.

## Measures
Create these in a measures table (or on the `fact` table directly):

```DAX
Discharges   = COUNTROWS(fact)
Returns      = SUM(fact[readmit_30])
Readmit Rate = DIVIDE([Returns], [Discharges])
Target Rate  = 0.085
Gap vs Target = [Readmit Rate] - [Target Rate]
```

## Page 1: Executive
- Card: `Discharges` (total).
- Card: `Readmit Rate`, formatted as %. Drop `Target Rate` next to it so the 8.5%
  benchmark sits right beside the actual.
- Clustered bar: `Readmit Rate` by `condition`, sorted descending.
- One text box with the takeaway sentence (e.g. "Circulatory and respiratory
  cases run above the 8.5% target and account for most of the returns").

## Page 2: Operational (the risk story)
- Clustered column: `Discharges` by `risk_band` (order High, Medium, Low).
- Second column or line on the same axis: share of `Returns` by `risk_band`.
  This is where "the riskiest 15% drives ~X% of returns" lives. The High bar is
  small on discharges but tall on returns.
- Table: `risk_band`, `Discharges`, `Returns`, `Readmit Rate`.

## Page 3: Site benchmarking
- Bar chart: `Readmit Rate` by `hospital`, sorted descending.
- Add a constant line at `0.085` (Analytics pane -> Constant Line) labelled
  "Internal target". Sites above the line are the ones to look at.
- Optional: colour bars red when `Readmit Rate` > 0.085, grey otherwise.

## Slicers (put on every page)
- `condition`
- `age`
- `risk_band`

So the whole report filters live, e.g. click "Circulatory" and watch every
page recompute.

## Screenshot for the README
Once it looks right, export or snip page 1 and save it as
`powerbi/dashboard.png`, then it shows up in the README.
