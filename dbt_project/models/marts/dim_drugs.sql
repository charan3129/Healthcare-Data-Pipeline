{{ config(materialized='table') }}
SELECT
    {{ generate_surrogate_key(['generic_name']) }} AS drug_key,
    brand_name, generic_name, manufacturer,
    NULL AS drug_class
FROM {{ ref('stg_drug_spending') }}
