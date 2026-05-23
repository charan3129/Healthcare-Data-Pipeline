SELECT prescription_key, total_drug_cost FROM {{ ref('fact_prescriptions') }} WHERE total_drug_cost < 0
