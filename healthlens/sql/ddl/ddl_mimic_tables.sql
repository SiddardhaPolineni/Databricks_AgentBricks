-- HealthLens environment setup, step 5: load MIMIC-IV demo into Delta tables.
-- Run after ingestion/upload_mimic.py has uploaded the files to
-- /Volumes/healthlens/raw/structured/mimic/.
-- CREATE OR REPLACE makes this safe to re-run (it reloads the data).
-- ICD codes, NDC and GSN are forced to STRING to keep leading zeros.

USE CATALOG healthlens;

CREATE OR REPLACE TABLE curated.mimic_patients AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/patients.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, anchor_age INT, anchor_year INT, dod DATE');

CREATE OR REPLACE TABLE curated.mimic_admissions AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/admissions.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, hadm_id BIGINT, admittime TIMESTAMP, dischtime TIMESTAMP, deathtime TIMESTAMP, edregtime TIMESTAMP, edouttime TIMESTAMP, hospital_expire_flag INT');

CREATE OR REPLACE TABLE curated.mimic_diagnoses_icd AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/diagnoses_icd.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, hadm_id BIGINT, seq_num INT, icd_code STRING, icd_version INT');

CREATE OR REPLACE TABLE curated.mimic_d_icd_diagnoses AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/d_icd_diagnoses.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'icd_code STRING, icd_version INT');

CREATE OR REPLACE TABLE curated.mimic_procedures_icd AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/procedures_icd.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, hadm_id BIGINT, seq_num INT, chartdate DATE, icd_code STRING, icd_version INT');

CREATE OR REPLACE TABLE curated.mimic_d_icd_procedures AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/d_icd_procedures.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'icd_code STRING, icd_version INT');

CREATE OR REPLACE TABLE curated.mimic_labevents AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/labevents.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'labevent_id BIGINT, subject_id BIGINT, hadm_id BIGINT, specimen_id BIGINT, itemid INT, charttime TIMESTAMP, storetime TIMESTAMP, value STRING, valuenum DOUBLE, ref_range_lower DOUBLE, ref_range_upper DOUBLE');

CREATE OR REPLACE TABLE curated.mimic_d_labitems AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/d_labitems.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'itemid INT');

CREATE OR REPLACE TABLE curated.mimic_prescriptions AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/prescriptions.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, hadm_id BIGINT, starttime TIMESTAMP, stoptime TIMESTAMP, formulary_drug_cd STRING, gsn STRING, ndc STRING, dose_val_rx STRING, form_val_disp STRING, doses_per_24_hrs DOUBLE');

CREATE OR REPLACE TABLE curated.mimic_icustays AS
SELECT * FROM read_files(
  '/Volumes/healthlens/raw/structured/mimic/icustays.csv.gz',
  format => 'csv', header => true,
  schemaHints => 'subject_id BIGINT, hadm_id BIGINT, stay_id BIGINT, intime TIMESTAMP, outtime TIMESTAMP, los DOUBLE');
