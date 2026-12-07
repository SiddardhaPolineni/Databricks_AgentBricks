USE CATALOG healthlens;

-- Lab results with test names, abnormal flag and day of stay.
-- hadm_id is NULL for labs not tied to an admission. day_of_stay is 1 on the
-- admission date, and 0 or negative means drawn before admission.
CREATE OR REPLACE VIEW derived.v_labs
COMMENT 'Lab results with test name, units, reference range, abnormal flag and day_of_stay. hadm_id is NULL for labs outside an admission'
AS
SELECT
  e.labevent_id,
  e.subject_id,
  e.hadm_id,
  e.charttime,
  datediff(to_date(e.charttime), to_date(a.admittime)) + 1 AS day_of_stay,
  e.itemid,
  d.label AS lab_name,
  d.fluid,
  d.category,
  e.value,
  e.valuenum,
  e.valueuom AS unit,
  e.ref_range_lower,
  e.ref_range_upper,
  (e.flag IS NOT NULL) AS is_abnormal
FROM curated.mimic_labevents e
JOIN curated.mimic_d_labitems d USING (itemid)
LEFT JOIN curated.mimic_admissions a ON e.hadm_id = a.hadm_id;