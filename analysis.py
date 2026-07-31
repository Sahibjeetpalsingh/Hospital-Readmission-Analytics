"""
Run the analysis off the layered SQL views and print the headline numbers.

Everything the deck reports comes out of five named views in sql/views.sql:
    v_risk_scored    -> a transparent score on every discharge
    v_risk_ranked    -> ranked into High / Medium / Low tiers
    v_tier_summary   -> the concentration finding + the risk gradient
    v_site_benchmark -> each hospital vs the 8.5% target
    v_reality_check  -> modeled site rate vs the real CIHI rate

Run (after build_dataset.py):
    python analysis.py

Whatever it prints is the number to use. Don't round it up.
Also writes data/readmission_scored.csv for Power BI.
"""

from pathlib import Path

import duckdb
import pandas as pd

DATA = Path("data") / "readmission_fact.csv"
REAL = Path("data") / "real_fraser_health_rates.csv"
SCORED = Path("data") / "readmission_scored.csv"
VIEWS = Path("sql") / "views.sql"


def hr(title: str) -> None:
    print(f"\n{title}\n" + "-" * len(title))


def main() -> None:
    if not DATA.exists():
        raise SystemExit("data/readmission_fact.csv not found. Run build_dataset.py first.")

    con = duckdb.connect()
    con.execute(f"CREATE TABLE fact AS SELECT * FROM read_csv_auto('{DATA.as_posix()}')")
    # real CIHI benchmarks (comment lines stripped by pandas), registered for the views
    real_df = pd.read_csv(REAL, comment="#")
    con.register("real_src", real_df)
    con.execute("CREATE TABLE real_rates AS SELECT * FROM real_src")

    # build the five layered views
    con.execute(VIEWS.read_text())

    n, rate = con.execute("SELECT COUNT(*), AVG(readmit_30) FROM fact").fetchone()
    hr("Dataset")
    print(f"Discharges: {n:,}")
    print(f"Baseline 30-day readmission rate: {rate:.1%}")

    # Headline finding: what share of returns the flagged High tier captures.
    captured = con.execute(
        "SELECT share_of_returns_pct FROM v_tier_summary WHERE risk_band = 'High'"
    ).fetchone()[0]
    hr("Headline finding")
    print(f"Highest-risk 15% of discharges captured {captured:.1f}% of all 30-day returns.")
    print(f"  -> resume bullet: top 15% drives {captured:.0f}% of returns")

    # Risk tiers (concentration + gradient) straight from v_tier_summary.
    hr("Risk tiers (v_tier_summary)")
    tiers = con.execute("""
        SELECT risk_band, discharges, returns, readmit_rate_pct,
               share_of_patients_pct, share_of_returns_pct
        FROM v_tier_summary
        ORDER BY CASE risk_band WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END
    """).fetchdf()
    print(tiers.to_string(index=False))

    # Site benchmarking from v_site_benchmark.
    hr("Site benchmarking vs 8.5% target (v_site_benchmark)")
    sites = con.execute(
        "SELECT hospital, discharges, readmit_rate_pct, gap_vs_target_pct "
        "FROM v_site_benchmark ORDER BY readmit_rate_pct DESC"
    ).fetchdf()
    print(sites.to_string(index=False))

    # Reality check from v_reality_check + the real benchmarks table.
    hr("Constructed vs real Fraser Health rate (v_reality_check, CIHI 2024-25)")
    comp = con.execute(
        "SELECT hospital, modeled_pct, real_rate_pct FROM v_reality_check "
        "ORDER BY real_rate_pct DESC"
    ).fetchdf()
    print(comp.to_string(index=False))
    bench = con.execute(
        "SELECT name, real_rate_pct FROM real_rates "
        "WHERE level IN ('national', 'province', 'region')"
    ).fetchdf()
    hr("Real benchmarks (CIHI 2024-25)")
    print(bench.to_string(index=False))
    print(
        "\nNote: site labels were assigned at random, so the real rankings do not match\n"
        "the modeled ones. That is expected, and it is the point: the method transfers,\n"
        "while real site-level insight would need real patient-level data. Fraser Health's\n"
        "real overall rate is 9.7% (vs 9.9% BC, 9.4% Canada)."
    )

    # Export the scored + tiered table for Power BI.
    con.execute(
        f"COPY (SELECT * EXCLUDE (pct) FROM v_risk_ranked) "
        f"TO '{SCORED.as_posix()}' (HEADER, DELIMITER ',')"
    )
    print(f"\nWrote {SCORED} for Power BI.")


if __name__ == "__main__":
    main()
