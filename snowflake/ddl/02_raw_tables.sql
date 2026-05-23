USE DATABASE HEALTHCARE_ANALYTICS;
USE SCHEMA RAW;

-- CMS Part D Prescribers
CREATE TABLE IF NOT EXISTS RAW.CMS_PRESCRIBERS (
    npi                     VARCHAR(20),
    provider_last_name      VARCHAR(200),
    provider_first_name     VARCHAR(200),
    provider_credential     VARCHAR(50),
    provider_entity_type    VARCHAR(10),
    provider_city           VARCHAR(100),
    provider_state          VARCHAR(10),
    specialty_description   VARCHAR(200),
    drug_name               VARCHAR(500),
    generic_name            VARCHAR(500),
    total_claim_count       INTEGER,
    total_drug_cost         FLOAT,
    total_day_supply        INTEGER,
    bene_count              INTEGER,
    total_claim_count_ge65  INTEGER,
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    _source_file            VARCHAR(500)
);

-- CMS Drug Spending
CREATE TABLE IF NOT EXISTS RAW.CMS_DRUG_SPENDING (
    brand_name              VARCHAR(500),
    generic_name            VARCHAR(500),
    manufacturer            VARCHAR(500),
    total_spending           FLOAT,
    total_dosage_units       FLOAT,
    total_claims             INTEGER,
    total_beneficiaries      INTEGER,
    avg_spending_per_claim   FLOAT,
    avg_spending_per_dosage  FLOAT,
    change_in_spending       FLOAT,
    year                    INTEGER,
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    _source_file            VARCHAR(500)
);

-- CMS Provider Utilization
CREATE TABLE IF NOT EXISTS RAW.CMS_PROVIDER_UTILIZATION (
    npi                     VARCHAR(20),
    provider_type           VARCHAR(200),
    provider_state          VARCHAR(10),
    hcpcs_code              VARCHAR(20),
    hcpcs_description       VARCHAR(500),
    total_services          INTEGER,
    total_beneficiaries     INTEGER,
    total_submitted_charges FLOAT,
    total_medicare_allowed  FLOAT,
    total_medicare_payment  FLOAT,
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    _source_file            VARCHAR(500)
);

-- openFDA Adverse Events
CREATE TABLE IF NOT EXISTS RAW.FDA_ADVERSE_EVENTS (
    safety_report_id        VARCHAR(50),
    receive_date            VARCHAR(20),
    serious                 VARCHAR(5),
    patient_age             VARCHAR(20),
    patient_sex             VARCHAR(5),
    patient_weight          VARCHAR(20),
    drug_name               VARCHAR(500),
    drug_indication         VARCHAR(500),
    drug_characterization   VARCHAR(10),
    reaction_description    VARCHAR(2000),
    outcome                 VARCHAR(10),
    country                 VARCHAR(50),
    _loaded_at              TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    _source_file            VARCHAR(500)
);

-- S3 Stage
CREATE STAGE IF NOT EXISTS RAW.HEALTHCARE_STAGE
    FILE_FORMAT = (TYPE = 'JSON' STRIP_OUTER_ARRAY = TRUE);

-- COPY commands
-- COPY INTO RAW.CMS_PRESCRIBERS FROM @RAW.HEALTHCARE_STAGE/cms/
--     FILE_FORMAT = (TYPE='JSON') ON_ERROR='CONTINUE';
