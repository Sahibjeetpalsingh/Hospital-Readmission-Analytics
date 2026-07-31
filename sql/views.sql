-- ---------------------------------------------------------------------------
-- Layered analytical views for the readmission risk model (DuckDB).
--
-- The whole analysis is built from five named, inspectable views instead of
-- ad-hoc queries. Each view has one job and builds on the one before it, so a
-- reviewer can read them top to bottom and see exactly how a discharge goes
-- from raw row -> risk score -> tier -> the numbers on every dashboard page.
--
-- Prerequisites (created in analysis.py before this file runs):
--   fact        one row per discharge (the cleaned dataset)
--   real_rates  CIHI real readmission rates by level / name
-- ---------------------------------------------------------------------------


-- 1) v_risk_scored ----------------------------------------------------------
-- Transparent, rule-based score on every discharge. Each patient earns points
-- for the things that actually push readmission risk up. A clinician can read
-- the rules and see exactly why someone was flagged.
CREATE OR REPLACE VIEW v_risk_scored AS
SELECT
    *,
    (
        CASE WHEN number_inpatient >= 3 THEN 4
             WHEN number_inpatient BETWEEN 1 AND 2 THEN 2
             ELSE 0 END
      + CASE WHEN time_in_hospital >= 8 THEN 2
             WHEN time_in_hospital BETWEEN 4 AND 7 THEN 1
             ELSE 0 END
      + CASE WHEN discharge_disposition_id = 1 THEN 0
             WHEN discharge_disposition_id IN (2, 3, 4, 5, 22, 23) THEN 2
             ELSE 1 END
      + CASE WHEN number_emergency >= 1 THEN 1 ELSE 0 END
    ) AS risk_score
FROM fact;


-- 2) v_risk_ranked ----------------------------------------------------------
-- Rank every discharge by score and assign a tier: High = riskiest 15%,
-- Medium = next 35%, Low = the rest. This is the reusable ranking the whole
-- deck stands on.
CREATE OR REPLACE VIEW v_risk_ranked AS
SELECT
    *,
    CASE WHEN pct <= 15 THEN 'High'
         WHEN pct <= 50 THEN 'Medium'
         ELSE 'Low' END AS risk_band
FROM (
    SELECT *, NTILE(100) OVER (ORDER BY risk_score DESC) AS pct
    FROM v_risk_scored
);


-- 3) v_tier_summary ---------------------------------------------------------
-- Per-tier rollup that drives both findings on the deck: the concentration
-- (share of returns) and the risk gradient (readmit rate per tier).
CREATE OR REPLACE VIEW v_tier_summary AS
SELECT
    risk_band,
    COUNT(*)                                              AS discharges,
    SUM(readmit_30)                                       AS returns,
    ROUND(100.0 * AVG(readmit_30), 1)                     AS readmit_rate_pct,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)    AS share_of_patients_pct,
    ROUND(100.0 * SUM(readmit_30)
          / SUM(SUM(readmit_30)) OVER (), 1)              AS share_of_returns_pct
FROM v_risk_ranked
GROUP BY risk_band;


-- 4) v_site_benchmark -------------------------------------------------------
-- Each hospital against the 8.5% target. Feeds the "Site" dashboard page.
CREATE OR REPLACE VIEW v_site_benchmark AS
SELECT
    hospital,
    COUNT(*)                                    AS discharges,
    SUM(readmit_30)                             AS returns,
    ROUND(100.0 * AVG(readmit_30), 1)           AS readmit_rate_pct,
    ROUND(100.0 * AVG(readmit_30) - 8.5, 1)     AS gap_vs_target_pct
FROM v_risk_scored
GROUP BY hospital;


-- 5) v_reality_check --------------------------------------------------------
-- Honest sanity check: the project's modeled site rate next to Fraser Health's
-- real CIHI rate. Site labels were assigned at random, so the point is that the
-- method transfers, not that the site rankings match.
CREATE OR REPLACE VIEW v_reality_check AS
SELECT
    s.hospital,
    s.readmit_rate_pct       AS modeled_pct,
    r.real_rate_pct
FROM v_site_benchmark s
JOIN real_rates r
  ON r.level = 'site' AND r.name = s.hospital;
