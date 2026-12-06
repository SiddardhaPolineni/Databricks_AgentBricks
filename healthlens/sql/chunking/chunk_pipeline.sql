-- HealthLens: Databricks-native parsing and chunking.
-- Requires ai_parse_document and ai_prep_search access in the workspace.
-- Two stages so the expensive parse runs once and is stored:
--   1) ai_parse_document -> curated.parsed_documents
--   2) ai_prep_search    -> curated.document_chunks
-- Cost: both functions are billed under AI_FUNCTIONS. Parsing is the
-- larger cost, so re-run stage 2 on its own when only tuning chunking.

USE CATALOG healthlens;

-- Stage 1: parse. Skips files already parsed, so reruns are cheap.
CREATE TABLE IF NOT EXISTS curated.parsed_documents (
  document_id STRING NOT NULL,
  source_uri  STRING NOT NULL,
  parsed      VARIANT,
  parsed_at   TIMESTAMP
) USING DELTA
COMMENT 'Raw ai_parse_document output, one row per PDF';

INSERT INTO curated.parsed_documents
SELECT
  regexp_extract(path, '([^/]+)\\.pdf$', 1) AS document_id,
  path                                      AS source_uri,
  ai_parse_document(content, map('version', '2.0')) AS parsed,
  current_timestamp()                       AS parsed_at
FROM read_files(
  '/Volumes/healthlens/raw/documents/guidelines/',
  format => 'binaryFile',
  pathGlobFilter => '*.pdf')
WHERE path NOT IN (SELECT source_uri FROM curated.parsed_documents);

-- Stage 2: chunk into curated.document_chunks (defined in tables.sql, with
-- Change Data Feed on for the Vector Search index).
-- Incremental: only documents not yet in the chunk table.
-- To re-chunk one document after changing or re-parsing it, first run:
--   DELETE FROM curated.document_chunks WHERE document_id = '<name>';
INSERT INTO curated.document_chunks
  (chunk_id, document_id, source_path, title, page_number, chunk_index,
   content, chunk_to_embed, ingested_at)
WITH prepped AS (
  SELECT
    document_id,
    source_uri,
    ai_prep_search(parsed, map('version', '2.0')) AS r
  FROM curated.parsed_documents
  WHERE document_id NOT IN (SELECT document_id FROM curated.document_chunks)
)
SELECT
  concat(document_id, '_', lpad(CAST(c.value:chunk_position::INT AS STRING), 5, '0')) AS chunk_id,
  document_id,
  source_uri,
  document_id                        AS title,
  c.value:pages[0]:page_id::INT + 1  AS page_number,
  c.value:chunk_position::INT        AS chunk_index,
  c.value:chunk_to_retrieve::STRING  AS content,
  c.value:chunk_to_embed::STRING     AS chunk_to_embed,
  current_timestamp()                AS ingested_at
FROM prepped, LATERAL variant_explode(prepped.r:document:contents) AS c;

-- Sanity check: chunks per document.
SELECT document_id, count(*) AS chunks,
       round(avg(length(content))) AS avg_chars,
       max(page_number) AS last_page
FROM curated.document_chunks
GROUP BY document_id
ORDER BY document_id;
