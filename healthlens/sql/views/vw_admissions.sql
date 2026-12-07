USE CATALOG healthlens;

-- One row per hospital admission with patient info and ICU summary.
CREATE OR REPLACE VIEW derived.v_admissions
COMMENT 'One row per hospital admission with patient demographics, length of stay, outcome and ICU summary'
AS
WITH icu_summary AS (
  SELECT
    hadm_id,
    count(*)           AS icu_stay_count,
    round(sum(los), 1) AS icu_los_days
  FROM curated.mimic_icustays
  GROUP BY hadm_id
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
  coalesce(i.icu_los_days, 0.0) AS icu_los_days
FROM curated.mimic_admissions a
JOIN curated.mimic_patients p USING (subject_id)
LEFT JOIN icu_summary i USING (hadm_id);