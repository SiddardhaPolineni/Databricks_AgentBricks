USE CATALOG healthlens;

-- Agent tool: list a patient's hospital admissions.
CREATE OR REPLACE FUNCTION agent.get_patient_summary(
  p_subject_id BIGINT COMMENT 'Patient id (subject_id), for example 10014729'
)
RETURNS TABLE (
  admission_no       INT     COMMENT 'Order of the admission for this patient, 1 is the earliest',
  hadm_id            BIGINT  COMMENT 'Hospital admission id, use it with the other tools',
  gender             STRING,
  age_at_admission   INT     COMMENT 'Age in years. Values above 89 are approximate',
  admission_type     STRING,
  los_days           DOUBLE  COMMENT 'Length of hospital stay in days',
  icu_stay_count     BIGINT  COMMENT 'Number of ICU stays during this admission',
  discharge_location STRING,
  died_in_hospital   BOOLEAN
)
COMMENT 'Lists all hospital admissions for one patient with age, stay length, ICU use and outcome. Use this first when the question names a patient (subject_id) and you need the admission ids (hadm_id) for other tools. Returns at most 50 rows.'
RETURN
  SELECT
    CAST(row_number() OVER (ORDER BY admittime) AS INT) AS admission_no,
    hadm_id,
    gender,
    CAST(age_at_admission AS INT)    AS age_at_admission,
    admission_type,
    CAST(los_days AS DOUBLE)         AS los_days,
    CAST(icu_stay_count AS BIGINT)   AS icu_stay_count,
    discharge_location,
    died_in_hospital
  FROM healthlens.derived.v_admissions
  WHERE subject_id = p_subject_id
  ORDER BY admittime
  LIMIT 50;
