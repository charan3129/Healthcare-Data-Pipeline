{{ config(materialized='table') }}
SELECT
    drug_name,
    COUNT(*) AS total_adverse_events,
    SUM(CASE WHEN is_serious THEN 1 ELSE 0 END) AS serious_events,
    SUM(CASE WHEN NOT is_serious THEN 1 ELSE 0 END) AS non_serious_events,
    MODE(reaction_description) AS most_common_reaction,
    AVG(patient_age) AS avg_patient_age,
    SUM(CASE WHEN patient_sex = 'Male' THEN 1 ELSE 0 END) AS male_count,
    SUM(CASE WHEN patient_sex = 'Female' THEN 1 ELSE 0 END) AS female_count,
    SUM(CASE WHEN outcome = 'Fatal' THEN 1 ELSE 0 END) AS death_count,
    SUM(CASE WHEN outcome = 'Not Recovered' THEN 1 ELSE 0 END) AS hospitalization_count,
    MIN(receive_date) AS report_period_start,
    MAX(receive_date) AS report_period_end
FROM {{ ref('stg_adverse_events') }}
GROUP BY drug_name
