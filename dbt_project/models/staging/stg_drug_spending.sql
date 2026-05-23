{{ config(materialized='view') }}
WITH source AS (SELECT * FROM {{ source('raw', 'cms_drug_spending') }}),
deduped AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY generic_name, year ORDER BY _loaded_at DESC
    ) AS rn
    FROM source
)
SELECT
    UPPER(TRIM(brand_name)) AS brand_name,
    UPPER(TRIM(generic_name)) AS generic_name,
    TRIM(manufacturer) AS manufacturer,
    COALESCE(total_spending, 0) AS total_spending,
    COALESCE(total_claims, 0) AS total_claims,
    COALESCE(total_beneficiaries, 0) AS total_beneficiaries,
    COALESCE(avg_spending_per_claim, 0) AS avg_spending_per_claim,
    year,
    _loaded_at
FROM deduped WHERE rn = 1
