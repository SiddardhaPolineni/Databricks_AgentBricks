USE CATALOG healthlens;

-- Agent tool: diagnoses for one admission.
CREATE OR REPLACE FUNCTION agent.get_admission_diagnoses(
  p_hadm_id BIGINT COMMENT 'Hospital admission id (hadm_id)'
)
RETURNS TABLE (
  seq_num    INT     COMMENT 'Diagnosis order, 1 is the primary diagnosis',
  is_primary BOOLEAN,
  icd_code   STRING,
  diagnosis  STRING  COMMENT 'Readable diagnosis name'
)
COMMENT 'Returns the diagnoses recorded for one hospital admission, primary diagnosis first, with ICD code and readable name. Use it to answer what a patient was diagnosed with during an admission. Returns at most 50 rows.'
RETURN
  SELECT
    CAST(seq_num AS INT) AS seq_num,
    is_primary,
    icd_code,
    diagnosis
  FROM healthlens.derived.v_diagnoses
  WHERE hadm_id = p_hadm_id
  ORDER BY seq_num
  LIMIT 50;
