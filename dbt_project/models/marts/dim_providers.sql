{{ config(materialized='table') }}
SELECT
    {{ generate_surrogate_key(['npi']) }} AS provider_key,
    npi, provider_name, provider_credential AS credential,
    provider_entity_type AS entity_type,
    specialty, city, state
FROM {{ ref('stg_providers') }}
