# Data Dictionary

## Raw Layer (RAW Schema)

### CMS_PRESCRIBERS
| Column | Type | Description |
|--------|------|-------------|
| npi | VARCHAR(20) | National Provider Identifier (10-digit) |
| provider_last_name | VARCHAR(200) | Provider last name |
| provider_first_name | VARCHAR(200) | Provider first name |
| specialty_description | VARCHAR(200) | Medical specialty |
| drug_name | VARCHAR(500) | Brand drug name |
| generic_name | VARCHAR(500) | Generic drug name |
| total_claim_count | INTEGER | Total Part D claims |
| total_drug_cost | FLOAT | Total cost in USD |
| total_day_supply | INTEGER | Total days of supply |
| bene_count | INTEGER | Total unique beneficiaries |

### CMS_DRUG_SPENDING
| Column | Type | Description |
|--------|------|-------------|
| brand_name | VARCHAR(500) | Brand name |
| generic_name | VARCHAR(500) | Generic name |
| manufacturer | VARCHAR(500) | Drug manufacturer |
| total_spending | FLOAT | National total spending |
| total_claims | INTEGER | National claim count |
| avg_spending_per_claim | FLOAT | Average cost per claim |
| year | INTEGER | Reporting year |

### FDA_ADVERSE_EVENTS
| Column | Type | Description |
|--------|------|-------------|
| safety_report_id | VARCHAR(50) | Unique FDA report ID |
| receive_date | VARCHAR(20) | Date FDA received report |
| serious | VARCHAR(5) | 1=serious, 2=not serious |
| patient_age | VARCHAR(20) | Patient age |
| patient_sex | VARCHAR(5) | 1=Male, 2=Female |
| drug_name | VARCHAR(500) | Suspect drug |
| reaction_description | VARCHAR(2000) | Adverse reaction |
| outcome | VARCHAR(10) | 1=Recovered, 5=Fatal, etc. |

## Analytics Layer (Star Schema)

### FACT_PRESCRIPTIONS
| Column | Type | Description |
|--------|------|-------------|
| prescription_key | VARCHAR(256) | Surrogate PK (SHA-256) |
| provider_key | VARCHAR(256) | FK to DIM_PROVIDERS |
| drug_key | VARCHAR(256) | FK to DIM_DRUGS |
| date_key | INTEGER | FK to DIM_DATE (YYYYMMDD) |
| total_claim_count | INTEGER | Claims for this provider+drug |
| total_drug_cost | FLOAT | Cost in USD |
| beneficiary_count | INTEGER | Unique patients |

### DIM_PROVIDERS
| Column | Type | Description |
|--------|------|-------------|
| provider_key | VARCHAR(256) | Surrogate PK |
| npi | VARCHAR(20) | National Provider Identifier |
| provider_name | VARCHAR(500) | Full name |
| specialty | VARCHAR(200) | Medical specialty |
| state | VARCHAR(10) | US state |

### DIM_DRUGS
| Column | Type | Description |
|--------|------|-------------|
| drug_key | VARCHAR(256) | Surrogate PK |
| brand_name | VARCHAR(500) | Brand name |
| generic_name | VARCHAR(500) | Generic name |
| manufacturer | VARCHAR(500) | Manufacturer |

### AGG_DRUG_SAFETY
| Column | Type | Description |
|--------|------|-------------|
| drug_name | VARCHAR(500) | Drug name |
| total_adverse_events | INTEGER | Total FDA reports |
| serious_events | INTEGER | Serious reports |
| death_count | INTEGER | Fatal outcomes |
| most_common_reaction | VARCHAR(500) | Most frequent reaction |

## Analytical Views
- V_TOP_DRUGS_BY_STATE: Drug ranking by cost per state
- V_DRUG_SPENDING_TRENDS: Quarterly spending trends by drug
- V_ADVERSE_EVENT_HEATMAP: Adverse events severity by drug
- V_PROVIDER_PATTERNS: Provider prescribing behavior
- V_SPECIALTY_SUMMARY: Specialty-level aggregations
