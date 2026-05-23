{{ config(materialized='view') }}
WITH source AS (SELECT * FROM {{ source('raw', 'fda_adverse_events') }})
SELECT
    safety_report_id,
    TRY_TO_DATE(receive_date, 'YYYYMMDD') AS receive_date,
    CASE WHEN serious = '1' THEN TRUE ELSE FALSE END AS is_serious,
    TRY_CAST(patient_age AS FLOAT) AS patient_age,
    CASE patient_sex WHEN '1' THEN 'Male' WHEN '2' THEN 'Female' ELSE 'Unknown' END AS patient_sex,
    UPPER(TRIM(drug_name)) AS drug_name,
    drug_indication,
    reaction_description,
    CASE outcome WHEN '1' THEN 'Recovered' WHEN '2' THEN 'Not Recovered'
        WHEN '3' THEN 'Recovering' WHEN '4' THEN 'Recovered with Sequelae'
        WHEN '5' THEN 'Fatal' WHEN '6' THEN 'Unknown' ELSE 'Unknown' END AS outcome,
    country,
    _loaded_at
FROM source WHERE safety_report_id IS NOT NULL
