{{ config(materialized='view') }}
WITH source AS (SELECT * FROM {{ source('raw', 'cms_prescribers') }})
SELECT
    npi,
    COALESCE(NULLIF(TRIM(provider_last_name),''), 'UNKNOWN') AS provider_last_name,
    COALESCE(NULLIF(TRIM(provider_first_name),''), 'UNKNOWN') AS provider_first_name,
    provider_credential,
    provider_entity_type,
    UPPER(TRIM(provider_city)) AS provider_city,
    UPPER(TRIM(provider_state)) AS provider_state,
    COALESCE(specialty_description, 'Unknown') AS specialty,
    UPPER(TRIM(drug_name)) AS drug_name,
    UPPER(TRIM(generic_name)) AS generic_name,
    COALESCE(total_claim_count, 0) AS total_claim_count,
    COALESCE(total_drug_cost, 0.0) AS total_drug_cost,
    COALESCE(total_day_supply, 0) AS total_day_supply,
    COALESCE(bene_count, 0) AS beneficiary_count,
    _loaded_at
FROM source
WHERE npi IS NOT NULL AND drug_name IS NOT NULL
