USE CATALOG healthlens;

-- Agent tool: medications given during one admission (IV base solutions and flushes excluded).
CREATE OR REPLACE FUNCTION agent.get_admission_medications(
  p_hadm_id BIGINT COMMENT 'Hospital admission id (hadm_id)'
)
RETURNS TABLE (
  drug         STRING,
  route        STRING  COMMENT 'Route of administration, for example IV, PO',
  order_count  BIGINT  COMMENT 'Number of orders for this drug and route',
  first_day    INT     COMMENT 'Day of stay when first ordered, 1 is the admission day'
)
COMMENT 'Returns the medications prescribed during one hospital admission, grouped by drug and route, with order count and the day first ordered. IV base solutions, containers and flushes are excluded. Use it for questions about what a patient was given, such as antibiotics, insulin or vasopressors. Returns at most 100 rows.'
RETURN
  SELECT
    drug,
    route,
    count(*)                              AS order_count,
    CAST(min(start_day_of_stay) AS INT)   AS first_day
  FROM healthlens.derived.v_medications
  WHERE hadm_id = p_hadm_id
    AND is_medication
  GROUP BY drug, route
  ORDER BY first_day, drug
  LIMIT 100;
