{{ config(materialized='table', cluster_by=['date_key', 'provider_key']) }}
SELECT
    {{ generate_surrogate_key(['npi', 'drug_name', 'generic_name']) }} AS prescription_key,
    {{ generate_surrogate_key(['npi']) }} AS provider_key,
    {{ generate_surrogate_key(['generic_name']) }} AS drug_key,
    20240101 AS date_key,
    total_claim_count,
    total_drug_cost,
    total_day_supply,
    beneficiary_count,
    avg_cost_per_claim
FROM {{ ref('int_prescriber_drugs') }}
