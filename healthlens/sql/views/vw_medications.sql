USE CATALOG healthlens;

-- Prescriptions with day of stay and a flag separating real medications from
-- IV base solutions and flushes.
CREATE OR REPLACE VIEW derived.v_medications
COMMENT 'Prescriptions per admission with route, dose, day_of_stay. Filter is_medication = true to exclude IV base solutions, containers and flushes'
AS
SELECT
  r.subject_id,
  r.hadm_id,
  r.drug,
  r.drug_type,
  r.route,
  r.dose_val_rx AS dose,
  r.dose_unit_rx AS dose_unit,
  r.starttime,
  r.stoptime,
  datediff(to_date(r.starttime), to_date(a.admittime)) + 1 AS start_day_of_stay,
  (r.drug_type = 'MAIN' AND lower(r.drug) NOT LIKE '%flush%') AS is_medication
FROM curated.mimic_prescriptions r
JOIN curated.mimic_admissions a USING (hadm_id);