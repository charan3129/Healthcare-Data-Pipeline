USE DATABASE HEALTHCARE_ANALYTICS;
USE SCHEMA ANALYTICS;

-- Top prescribed drugs by state
CREATE OR REPLACE VIEW ANALYTICS.V_TOP_DRUGS_BY_STATE AS
SELECT
    p.state,
    d.brand_name,
    d.generic_name,
    SUM(f.total_claim_count) AS total_claims,
    SUM(f.total_drug_cost) AS total_cost,
    SUM(f.beneficiary_count) AS total_beneficiaries,
    RANK() OVER (PARTITION BY p.state ORDER BY SUM(f.total_drug_cost) DESC) AS cost_rank
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
JOIN ANALYTICS.DIM_DRUGS d ON f.drug_key = d.drug_key
GROUP BY p.state, d.brand_name, d.generic_name;

-- Drug spending trends
CREATE OR REPLACE VIEW ANALYTICS.V_DRUG_SPENDING_TRENDS AS
SELECT
    d.generic_name,
    d.manufacturer,
    dt.year,
    dt.quarter,
    SUM(f.total_drug_cost) AS total_spending,
    SUM(f.total_claim_count) AS total_claims,
    AVG(f.avg_cost_per_claim) AS avg_cost_per_claim
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_DRUGS d ON f.drug_key = d.drug_key
JOIN ANALYTICS.DIM_DATE dt ON f.date_key = dt.date_key
GROUP BY d.generic_name, d.manufacturer, dt.year, dt.quarter
ORDER BY dt.year, dt.quarter;

-- Adverse event heatmap by drug class
CREATE OR REPLACE VIEW ANALYTICS.V_ADVERSE_EVENT_HEATMAP AS
SELECT
    drug_name,
    total_adverse_events,
    serious_events,
    ROUND(serious_events * 100.0 / NULLIF(total_adverse_events, 0), 2) AS serious_pct,
    death_count,
    hospitalization_count,
    most_common_reaction
FROM ANALYTICS.AGG_DRUG_SAFETY
ORDER BY total_adverse_events DESC;

-- Provider prescribing patterns
CREATE OR REPLACE VIEW ANALYTICS.V_PROVIDER_PATTERNS AS
SELECT
    p.npi,
    p.provider_name,
    p.specialty,
    p.state,
    COUNT(DISTINCT f.drug_key) AS unique_drugs_prescribed,
    SUM(f.total_claim_count) AS total_claims,
    SUM(f.total_drug_cost) AS total_cost,
    AVG(f.avg_cost_per_claim) AS avg_cost_per_claim,
    SUM(f.beneficiary_count) AS total_patients
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
GROUP BY p.npi, p.provider_name, p.specialty, p.state;

-- Specialty-level summary
CREATE OR REPLACE VIEW ANALYTICS.V_SPECIALTY_SUMMARY AS
SELECT
    p.specialty,
    COUNT(DISTINCT p.npi) AS provider_count,
    SUM(f.total_claim_count) AS total_claims,
    SUM(f.total_drug_cost) AS total_cost,
    AVG(f.avg_cost_per_claim) AS avg_cost_per_claim,
    SUM(f.beneficiary_count) AS total_patients
FROM ANALYTICS.FACT_PRESCRIPTIONS f
JOIN ANALYTICS.DIM_PROVIDERS p ON f.provider_key = p.provider_key
GROUP BY p.specialty
ORDER BY total_cost DESC;
