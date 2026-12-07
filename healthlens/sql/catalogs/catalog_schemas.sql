-- HealthLens environment setup, step 1: catalog and schemas.
-- Safe to re-run (IF NOT EXISTS everywhere).

CREATE CATALOG IF NOT EXISTS healthlens
  COMMENT 'HealthLens clinical intelligence multi-agent system';

USE CATALOG healthlens;

CREATE SCHEMA IF NOT EXISTS raw
  COMMENT 'Landing zone: unprocessed source files and bronze tables';

CREATE SCHEMA IF NOT EXISTS curated
  COMMENT 'Cleaned clinical data and document chunks used for retrieval';

CREATE SCHEMA IF NOT EXISTS derived
  COMMENT 'Views derived from curated tables: decoded, joined and shaped for agent tools';

CREATE SCHEMA IF NOT EXISTS agent
  COMMENT 'Agent state: memory, traces, evaluation results, registered models and tools';

-- Storage for source files (PDFs, guidelines, MIMIC extracts).
CREATE VOLUME IF NOT EXISTS raw.documents
  COMMENT 'Clinical guideline PDFs and other unstructured documents';

CREATE VOLUME IF NOT EXISTS raw.structured
  COMMENT 'Structured extracts (e.g. MIMIC CSV files). Do not commit to git';

-- Volume for MLflow evaluation datasets and artifacts.
CREATE VOLUME IF NOT EXISTS agent.artifacts
  COMMENT 'Evaluation datasets and agent artifacts';
