USE CATALOG healthlens;

-- Evaluation results per run.
CREATE TABLE IF NOT EXISTS agent.eval_results (
  run_id       STRING    NOT NULL COMMENT 'MLflow run id',
  question_id  STRING    NOT NULL,
  question     STRING,
  expected     STRING,
  answer       STRING,
  scores       MAP<STRING, DOUBLE>,
  evaluated_at TIMESTAMP DEFAULT current_timestamp(),
  CONSTRAINT eval_results_pk PRIMARY KEY (run_id, question_id)
)
USING DELTA
COMMENT 'Agent evaluation outputs';