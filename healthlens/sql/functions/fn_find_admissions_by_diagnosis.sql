USE CATALOG healthlens;

-- Agent tool: find admissions by diagnosis keyword.
CREATE OR REPLACE FUNCTION agent.find_admissions_by_diagnosis(
  p_keyword STRING COMMENT 'Diagnosis keyword of at least 3 characters, for example sepsis, kidney failure, pneumonia'
)
RETURNS TABLE (
  hadm_id          BIGINT  COMMENT 'Hospital admission id',
  subject_id       BIGINT  COMMENT 'Patient id',
  diagnosis        STRING,
  is_primary       BOOLEAN COMMENT 'true when this is the primary diagnosis of the admission',
  age_at_admission INT,
  los_days         DOUBLE,
  died_in_hospital BOOLEAN
)
COMMENT 'Finds hospital admissions that have a diagnosis matching a keyword (partial match, case-insensitive) and returns the matching diagnosis with age, stay length and outcome. Primary diagnoses are listed first. Use it only to find example admissions or patients for a condition. Do NOT use it to count admissions or compute rates: it returns at most 25 rows, one per matching diagnosis, so the list is incomplete and can repeat an admission. For counts, percentages and comparisons use a question over the whole dataset instead. Returns nothing if the keyword is shorter than 3 characters.'
RETURN
  SELECT
    d.hadm_id,
    d.subject_id,
    d.diagnosis,
    d.is_primary,
    CAST(a.age_at_admission AS INT) AS age_at_admission,
    CAST(a.los_days AS DOUBLE)      AS los_days,
    a.died_in_hospital
  FROM healthlens.derived.v_diagnoses d
  JOIN healthlens.derived.v_admissions a USING (hadm_id)
  WHERE length(trim(p_keyword)) >= 3
    AND lower(d.diagnosis) LIKE concat('%', lower(trim(p_keyword)), '%')
  ORDER BY d.is_primary DESC, d.hadm_id
  LIMIT 25;
