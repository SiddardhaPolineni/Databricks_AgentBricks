USE CATALOG healthlens;

-- Column descriptions for the derived views. Genie and the agent tools read
-- these to understand the data. Safe to re-run.

-- v_admissions
COMMENT ON COLUMN derived.v_admissions.hadm_id IS 'Hospital admission id. One row per admission';
COMMENT ON COLUMN derived.v_admissions.subject_id IS 'Patient id. A patient can have several admissions';
COMMENT ON COLUMN derived.v_admissions.gender IS 'Patient gender: M or F';
COMMENT ON COLUMN derived.v_admissions.age_at_admission IS 'Age in years at admission. Values above 89 are approximate';
COMMENT ON COLUMN derived.v_admissions.admittime IS 'Admission time. Dates are shifted into the years 2110-2201 and are not real dates';
COMMENT ON COLUMN derived.v_admissions.dischtime IS 'Discharge time, shifted like admittime';
COMMENT ON COLUMN derived.v_admissions.los_days IS 'Length of hospital stay in days';
COMMENT ON COLUMN derived.v_admissions.admission_type IS 'Type of admission, for example EW EMER. (emergency), ELECTIVE, URGENT, OBSERVATION ADMIT';
COMMENT ON COLUMN derived.v_admissions.admission_location IS 'Where the patient came from before admission';
COMMENT ON COLUMN derived.v_admissions.discharge_location IS 'Where the patient went after discharge, NULL if died in hospital or unknown';
COMMENT ON COLUMN derived.v_admissions.insurance IS 'Insurance type';
COMMENT ON COLUMN derived.v_admissions.race IS 'Recorded race';
COMMENT ON COLUMN derived.v_admissions.died_in_hospital IS 'true if the patient died during this admission';
COMMENT ON COLUMN derived.v_admissions.icu_stay_count IS 'Number of ICU stays during this admission, 0 means no ICU stay';
COMMENT ON COLUMN derived.v_admissions.icu_los_days IS 'Total ICU days during this admission';
COMMENT ON COLUMN derived.v_admissions.has_sepsis IS 'true if any diagnosis of the admission mentions sepsis or septic. Use for sepsis counts and rates, no join needed';
COMMENT ON COLUMN derived.v_admissions.has_aki IS 'true if any diagnosis of the admission is acute kidney failure (acute kidney injury)';
COMMENT ON COLUMN derived.v_admissions.has_heart_failure IS 'true if any diagnosis of the admission mentions heart failure';
COMMENT ON COLUMN derived.v_admissions.has_pneumonia IS 'true if any diagnosis of the admission mentions pneumonia';
COMMENT ON COLUMN derived.v_admissions.has_diabetes IS 'true if any diagnosis of the admission mentions diabetes';

-- v_diagnoses
COMMENT ON COLUMN derived.v_diagnoses.hadm_id IS 'Hospital admission id, joins to v_admissions';
COMMENT ON COLUMN derived.v_diagnoses.subject_id IS 'Patient id';
COMMENT ON COLUMN derived.v_diagnoses.seq_num IS 'Diagnosis order within the admission, 1 is the primary diagnosis';
COMMENT ON COLUMN derived.v_diagnoses.is_primary IS 'true for the primary diagnosis of the admission';
COMMENT ON COLUMN derived.v_diagnoses.icd_code IS 'ICD diagnosis code';
COMMENT ON COLUMN derived.v_diagnoses.icd_version IS 'ICD version, 9 or 10';
COMMENT ON COLUMN derived.v_diagnoses.diagnosis IS 'Readable diagnosis name. Match conditions with LIKE on this text, for example LIKE ''%sepsis%''';

-- v_labs
COMMENT ON COLUMN derived.v_labs.labevent_id IS 'Unique lab result id';
COMMENT ON COLUMN derived.v_labs.subject_id IS 'Patient id';
COMMENT ON COLUMN derived.v_labs.hadm_id IS 'Hospital admission id, NULL for about 26 percent of labs drawn outside an admission';
COMMENT ON COLUMN derived.v_labs.charttime IS 'Time the lab was recorded, shifted date';
COMMENT ON COLUMN derived.v_labs.day_of_stay IS 'Day of the admission when the lab was recorded, 1 is the admission day, 0 is the day before. NULL when hadm_id is NULL';
COMMENT ON COLUMN derived.v_labs.itemid IS 'Lab test id';
COMMENT ON COLUMN derived.v_labs.lab_name IS 'Lab test name, for example Creatinine, Lactate, Glucose, Hemoglobin';
COMMENT ON COLUMN derived.v_labs.fluid IS 'Specimen fluid, for example Blood, Urine';
COMMENT ON COLUMN derived.v_labs.category IS 'Lab category, for example Chemistry, Hematology, Blood Gas';
COMMENT ON COLUMN derived.v_labs.value IS 'Result as text. Can be non-numeric or redacted as ___';
COMMENT ON COLUMN derived.v_labs.valuenum IS 'Numeric result, NULL when the result is not numeric. Use this for averages and comparisons';
COMMENT ON COLUMN derived.v_labs.unit IS 'Unit of measure for the result';
COMMENT ON COLUMN derived.v_labs.ref_range_lower IS 'Lower bound of the normal range, can be NULL';
COMMENT ON COLUMN derived.v_labs.ref_range_upper IS 'Upper bound of the normal range, can be NULL';
COMMENT ON COLUMN derived.v_labs.is_abnormal IS 'true if the lab flagged the result as abnormal. false means normal or not flagged';

-- v_medications
COMMENT ON COLUMN derived.v_medications.subject_id IS 'Patient id';
COMMENT ON COLUMN derived.v_medications.hadm_id IS 'Hospital admission id, joins to v_admissions';
COMMENT ON COLUMN derived.v_medications.drug IS 'Drug name as prescribed';
COMMENT ON COLUMN derived.v_medications.drug_type IS 'MAIN for medications, BASE for IV base solutions and containers, ADDITIVE for additives';
COMMENT ON COLUMN derived.v_medications.route IS 'Route of administration, for example IV, PO, PO/NG';
COMMENT ON COLUMN derived.v_medications.dose IS 'Prescribed dose value';
COMMENT ON COLUMN derived.v_medications.dose_unit IS 'Unit of the dose';
COMMENT ON COLUMN derived.v_medications.starttime IS 'Start time of the order, shifted date';
COMMENT ON COLUMN derived.v_medications.stoptime IS 'Stop time of the order, can be NULL';
COMMENT ON COLUMN derived.v_medications.start_day_of_stay IS 'Day of the admission when the order started, 1 is the admission day';
COMMENT ON COLUMN derived.v_medications.is_medication IS 'true for real medications. Always filter on is_medication = true when asking about drugs, because false rows are IV fluids, containers and flushes';
