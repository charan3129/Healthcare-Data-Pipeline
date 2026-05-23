USE DATABASE HEALTHCARE_ANALYTICS;
USE SCHEMA ANALYTICS;

-- Fact: Prescriptions
CREATE TABLE IF NOT EXISTS ANALYTICS.FACT_PRESCRIPTIONS (
    prescription_key        VARCHAR(256) NOT NULL,
    provider_key            VARCHAR(256) NOT NULL,
    drug_key                VARCHAR(256) NOT NULL,
    date_key                INTEGER NOT NULL,
    total_claim_count       INTEGER,
    total_drug_cost         FLOAT,
    total_day_supply        INTEGER,
    beneficiary_count       INTEGER,
    avg_cost_per_claim      FLOAT,
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    CONSTRAINT pk_fact PRIMARY KEY (prescription_key)
) CLUSTER BY (date_key, provider_key);

-- Dim: Providers
CREATE TABLE IF NOT EXISTS ANALYTICS.DIM_PROVIDERS (
    provider_key            VARCHAR(256) NOT NULL,
    npi                     VARCHAR(20) NOT NULL,
    provider_name           VARCHAR(500),
    credential              VARCHAR(50),
    entity_type             VARCHAR(10),
    specialty               VARCHAR(200),
    city                    VARCHAR(100),
    state                   VARCHAR(10),
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    CONSTRAINT pk_provider PRIMARY KEY (provider_key)
) CLUSTER BY (state, specialty);

-- Dim: Drugs
CREATE TABLE IF NOT EXISTS ANALYTICS.DIM_DRUGS (
    drug_key                VARCHAR(256) NOT NULL,
    brand_name              VARCHAR(500),
    generic_name            VARCHAR(500),
    drug_class              VARCHAR(200),
    manufacturer            VARCHAR(500),
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    CONSTRAINT pk_drug PRIMARY KEY (drug_key)
);

-- Aggregate: Drug Safety (from openFDA)
CREATE TABLE IF NOT EXISTS ANALYTICS.AGG_DRUG_SAFETY (
    drug_name               VARCHAR(500),
    total_adverse_events    INTEGER,
    serious_events          INTEGER,
    non_serious_events      INTEGER,
    most_common_reaction    VARCHAR(500),
    avg_patient_age         FLOAT,
    male_count              INTEGER,
    female_count            INTEGER,
    death_count             INTEGER,
    hospitalization_count   INTEGER,
    report_period_start     DATE,
    report_period_end       DATE,
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Dim: Date
CREATE TABLE IF NOT EXISTS ANALYTICS.DIM_DATE (
    date_key    INTEGER NOT NULL,
    full_date   DATE NOT NULL,
    year        INTEGER,
    quarter     INTEGER,
    month       INTEGER,
    month_name  VARCHAR(20),
    week_of_year INTEGER,
    day_of_month INTEGER,
    day_of_week  INTEGER,
    day_name    VARCHAR(20),
    is_weekend  BOOLEAN,
    CONSTRAINT pk_date PRIMARY KEY (date_key)
);
