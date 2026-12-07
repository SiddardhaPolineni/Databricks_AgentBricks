USE CATALOG healthlens;

-- Diagnoses with readable names. seq_num 1 is the primary diagnosis.
CREATE OR REPLACE VIEW derived.v_diagnoses
COMMENT 'Diagnoses per admission with ICD code and readable name. seq_num 1 is the primary diagnosis'
AS
SELECT
  d.hadm_id,
  d.subject_id,
  d.seq_num,
  (d.seq_num = 1) AS is_primary,
  d.icd_code,
  d.icd_version,
  l.long_title AS diagnosis
FROM curated.mimic_diagnoses_icd d
JOIN curated.mimic_d_icd_diagnoses l
  ON d.icd_code = l.icd_code AND d.icd_version = l.icd_version;