USE CATALOG healthlens;

-- Long-term agent memory (per patient/session facts).
CREATE TABLE IF NOT EXISTS agent.memory (
  memory_id   STRING    NOT NULL,
  thread_id   STRING    NOT NULL COMMENT 'Conversation thread',
  user_id     STRING,
  role        STRING    COMMENT 'user | assistant | tool | summary',
  content     STRING,
  created_at  TIMESTAMP DEFAULT current_timestamp(),
  CONSTRAINT memory_pk PRIMARY KEY (memory_id)
)
USING DELTA
COMMENT 'Agent conversation and long-term memory';