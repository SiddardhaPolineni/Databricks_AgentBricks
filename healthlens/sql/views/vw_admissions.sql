USE CATALOG healthlens;

-- One row per hospital admission with patient info, ICU summary and condition flags.
-- The has_* flags exist so that rates and counts for a condition are a plain
-- filter on this view. Joining v_diagnoses (several rows per admission) to this
-- view duplicates admissions and corrupts rates, so the flags remove that need.
CREATE OR REPLACE VIEW derived.v_admissions
COMMENT 'One row per hospital admission with patient demographics, length of stay, outcome, ICU summary and condition flags (has_sepsis, has_aki, has_heart_failure, has_pneumonia, has_diabetes)'
AS
WITH icu_summary AS (
  SELECT
    hadm_id,
    count(*)           AS icu_stay_count,
    round(sum(los), 1) AS icu_los_days
  FROM curated.mimic_icustays
  GROUP BY hadm_id
),
condition_flags AS (
  SELECT
    d.hadm_id,
    max(lower(l.long_title) LIKE '%sepsis%' OR lower(l.long_title) LIKE '%septic%') AS has_sepsis,
    max(lower(l.long_title) LIKE '%acute kidney failure%')                          AS has_aki,
    max(lower(l.long_title) LIKE '%heart failure%')                                 AS has_heart_failure,
    max(lower(l.long_title) LIKE '%pneumonia%')                                     AS has_pneumonia,
    max(lower(l.long_title) LIKE '%diabetes%')                                      AS has_diabetes
  FROM curated.mimic_diagnoses_icd d
  JOIN curated.mimic_d_icd_diagnoses l
    ON d.icd_code = l.icd_code AND d.icd_version = l.icd_version
  GROUP BY d.hadm_id
)
SELECT
  a.hadm_id,
  a.subject_id,
  p.gender,
  p.anchor_age + (year(a.admittime) - p.anchor_year) AS age_at_admission,
  a.admittime,
  a.dischtime,
  round((unix_timestamp(a.dischtime) - unix_timestamp(a.admittime)) / 86400, 1) AS los_days,
  a.admission_type,
  a.admission_location,
  a.discharge_location,
  a.insurance,
  a.race,
  (a.hospital_expire_flag = 1) AS died_in_hospital,
  coalesce(i.icu_stay_count, 0) AS icu_stay_count,
  coalesce(i.icu_los_days, 0.0) AS icu_los_days,
  coalesce(c.has_sepsis, false)        AS has_sepsis,
  coalesce(c.has_aki, false)           AS has_aki,
  coalesce(c.has_heart_failure, false) AS has_heart_failure,
  coalesce(c.has_pneumonia, false)     AS has_pneumonia,
  coalesce(c.has_diabetes, false)      AS has_diabetes
FROM curated.mimic_admissions a
JOIN curated.mimic_patients p USING (subject_id)
LEFT JOIN icu_summary i USING (hadm_id)
LEFT JOIN condition_flags c USING (hadm_id);
