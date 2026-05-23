{{ config(materialized='view') }}
WITH ranked AS (
    SELECT npi,
        CONCAT(COALESCE(provider_first_name,''), ' ', COALESCE(provider_last_name,'')) AS provider_name,
        provider_credential, provider_entity_type,
        specialty_description AS specialty,
        provider_city AS city, provider_state AS state,
        ROW_NUMBER() OVER (PARTITION BY npi ORDER BY _loaded_at DESC) AS rn
    FROM {{ source('raw', 'cms_prescribers') }}
    WHERE npi IS NOT NULL
)
SELECT npi, TRIM(provider_name) AS provider_name, provider_credential,
    provider_entity_type, COALESCE(specialty, 'Unknown') AS specialty,
    UPPER(TRIM(city)) AS city, UPPER(TRIM(state)) AS state
FROM ranked WHERE rn = 1
