USE CATALOG healthlens;

-- Stage 1: parse. Skips files already parsed, so reruns are cheap.
CREATE TABLE IF NOT EXISTS curated.parsed_documents (
  document_id STRING NOT NULL,
  source_uri  STRING NOT NULL,
  parsed      VARIANT,
  parsed_at   TIMESTAMP
) USING DELTA
COMMENT 'Raw ai_parse_document output, one row per PDF';