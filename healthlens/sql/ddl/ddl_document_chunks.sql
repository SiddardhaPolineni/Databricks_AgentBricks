USE CATALOG healthlens;

-- Document chunks. Source table for the Vector Search Delta Sync index.
-- Change Data Feed is required for Delta Sync indexes.
CREATE TABLE IF NOT EXISTS curated.document_chunks (
  chunk_id     STRING    NOT NULL COMMENT 'Unique chunk id (document_id + chunk number)',
  document_id  STRING    NOT NULL COMMENT 'Source document id',
  source_path  STRING    COMMENT 'Volume path of the source file',
  title        STRING,
  page_number  INT,
  chunk_index  INT,
  content      STRING    NOT NULL COMMENT 'Chunk text returned to the agent (ai_prep_search chunk_to_retrieve)',
  chunk_to_embed STRING  COMMENT 'Context-enriched text that gets embedded (ai_prep_search chunk_to_embed)',
  token_count  INT,
  metadata     MAP<STRING, STRING>,
  ingested_at  TIMESTAMP DEFAULT current_timestamp(),
  CONSTRAINT document_chunks_pk PRIMARY KEY (chunk_id)
)
USING DELTA
TBLPROPERTIES (delta.enableChangeDataFeed = true)
COMMENT 'Chunked clinical documents for retrieval';