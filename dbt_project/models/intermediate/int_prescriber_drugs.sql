{{ config(materialized='ephemeral') }}
SELECT
    p.npi, p.provider_name, p.specialty, p.state,
    rx.drug_name, rx.generic_name,
    rx.total_claim_count, rx.total_drug_cost, rx.total_day_supply,
    rx.beneficiary_count,
    CASE WHEN rx.total_claim_count > 0
        THEN ROUND(rx.total_drug_cost / rx.total_claim_count, 2) ELSE 0 END AS avg_cost_per_claim,
    ds.manufacturer, ds.total_spending AS national_spending
FROM {{ ref('stg_prescribers') }} rx
LEFT JOIN {{ ref('stg_providers') }} p ON rx.npi = p.npi
LEFT JOIN {{ ref('stg_drug_spending') }} ds ON rx.generic_name = ds.generic_name
