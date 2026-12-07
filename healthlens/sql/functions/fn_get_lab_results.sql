USE CATALOG healthlens;

-- Agent tool: lab results for one admission, optionally one test and only abnormal.
CREATE OR REPLACE FUNCTION agent.get_lab_results(
  p_hadm_id       BIGINT  COMMENT 'Hospital admission id (hadm_id)',
  p_lab_name      STRING  COMMENT 'Part of the lab test name, for example creatinine, lactate, glucose. Use an empty string for all tests',
  p_only_abnormal BOOLEAN COMMENT 'true to return only abnormal results, false for all results'
)
RETURNS TABLE (
  day_of_stay     INT     COMMENT 'Day of the admission, 1 is the admission day, 0 is the day before',
  lab_name        STRING,
  value           STRING  COMMENT 'Result as text, includes non-numeric results',
  valuenum        DOUBLE  COMMENT 'Numeric result, NULL when the result is not numeric',
  unit            STRING,
  ref_range_lower DOUBLE,
  ref_range_upper DOUBLE,
  is_abnormal     BOOLEAN
)
COMMENT 'Returns lab results for one hospital admission in time order, filtered by a test name (partial match, case-insensitive) and optionally only abnormal results. Use it for questions about the lab values of a patient or trends, such as creatinine over time. Returns at most 60 rows, so narrow by test name when the admission has many results.'
RETURN
  SELECT
    CAST(day_of_stay AS INT) AS day_of_stay,
    lab_name,
    value,
    CAST(valuenum AS DOUBLE)         AS valuenum,
    unit,
    CAST(ref_range_lower AS DOUBLE)  AS ref_range_lower,
    CAST(ref_range_upper AS DOUBLE)  AS ref_range_upper,
    is_abnormal
  FROM healthlens.derived.v_labs
  WHERE hadm_id = p_hadm_id
    AND lower(lab_name) LIKE concat('%', lower(trim(p_lab_name)), '%')
    AND (NOT p_only_abnormal OR is_abnormal)
  ORDER BY charttime
  LIMIT 60;
