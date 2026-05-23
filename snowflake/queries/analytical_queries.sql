USE DATABASE HEALTHCARE_ANALYTICS;
USE SCHEMA ANALYTICS;

-- 1. Top 20 highest-cost drugs with YoY growth
WITH yearly AS (
    SELECT d.generic_name, dt.year, SUM(f.total_drug_cost) AS annual_cost,
        LAG(SUM(f.total_drug_cost)) OVER (PARTITION BY d.generic_name ORDER BY dt.year) AS prev_year
    FROM FACT_PRESCRIPTIONS f
    JOIN DIM_DRUGS d ON f.drug_key = d.drug_key
    JOIN DIM_DATE dt ON f.date_key = dt.date_key
    GROUP BY d.generic_name, dt.year
)
SELECT generic_name, year, annual_cost,
    CASE WHEN prev_year > 0 THEN ROUND((annual_cost - prev_year) / prev_year * 100, 2) END AS yoy_growth_pct
FROM yearly ORDER BY annual_cost DESC LIMIT 20;

-- 2. Prescribers with unusual prescribing patterns (z-score)
WITH provider_stats AS (
    SELECT p.npi, p.provider_name, p.specialty, p.state,
        SUM(f.total_drug_cost) AS total_cost, SUM(f.total_claim_count) AS total_claims,
        AVG(f.avg_cost_per_claim) AS avg_claim_cost
    FROM FACT_PRESCRIPTIONS f JOIN DIM_PROVIDERS p ON f.provider_key = p.provider_key
    GROUP BY p.npi, p.provider_name, p.specialty, p.state
),
specialty_stats AS (
    SELECT specialty, AVG(avg_claim_cost) AS spec_avg, STDDEV(avg_claim_cost) AS spec_std
    FROM provider_stats GROUP BY specialty
)
SELECT ps.npi, ps.provider_name, ps.specialty, ps.state, ps.avg_claim_cost,
    ss.spec_avg, ROUND((ps.avg_claim_cost - ss.spec_avg) / NULLIF(ss.spec_std, 0), 2) AS z_score
FROM provider_stats ps JOIN specialty_stats ss ON ps.specialty = ss.specialty
WHERE ABS((ps.avg_claim_cost - ss.spec_avg) / NULLIF(ss.spec_std, 0)) > 2
ORDER BY z_score DESC;

-- 3. Drug safety correlation: spending vs adverse events
SELECT d.generic_name, ds.total_spending, ds.total_claims,
    ae.total_adverse_events, ae.serious_events,
    ROUND(ae.serious_events * 1000.0 / NULLIF(ds.total_claims, 0), 4) AS serious_events_per_1k_claims
FROM V_DRUG_SPENDING_TRENDS ds
JOIN AGG_DRUG_SAFETY ae ON LOWER(ds.generic_name) = LOWER(ae.drug_name)
JOIN DIM_DRUGS d ON LOWER(d.generic_name) = LOWER(ds.generic_name)
ORDER BY serious_events_per_1k_claims DESC LIMIT 30;

-- 4. State-level prescribing heatmap
SELECT p.state, COUNT(DISTINCT p.npi) AS providers,
    SUM(f.total_claim_count) AS total_claims, SUM(f.total_drug_cost) AS total_cost,
    SUM(f.total_drug_cost) / NULLIF(SUM(f.total_claim_count), 0) AS avg_cost_per_claim,
    SUM(f.beneficiary_count) AS total_patients
FROM FACT_PRESCRIPTIONS f JOIN DIM_PROVIDERS p ON f.provider_key = p.provider_key
GROUP BY p.state ORDER BY total_cost DESC;

-- 5. Top adverse reactions by drug (window function)
WITH ranked AS (
    SELECT drug_name, most_common_reaction, total_adverse_events, serious_events,
        ROW_NUMBER() OVER (ORDER BY serious_events DESC) AS severity_rank
    FROM AGG_DRUG_SAFETY WHERE serious_events > 0
)
SELECT * FROM ranked WHERE severity_rank <= 25;
