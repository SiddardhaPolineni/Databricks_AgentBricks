"""Query the guideline index. This is the retriever the agent will call.

The index holds self-managed embeddings (gte-large-en, 1024 dims), so each
query is embedded with the same Unity Gateway model service that embedded
the chunks, then searched by vector.

Usage (from the healthlens folder):
    uv run python -m retriever.search "when to start vasopressors in septic shock"
"""

import sys
import time
from functools import lru_cache

import requests
from databricks.ai_search.client import AISearchClient
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

ENDPOINT_NAME = "healthlens_ai_search"
INDEX_NAME = "healthlens.agent.document_chunks_index"
MODEL_SERVICE = "healthlens.agent.embeddings"  # gte-large-en, 1024 dims
EMBED_DIM = 1024
RETURN_COLUMNS = ["document_id", "page_number", "content"]
MAX_RETRIES = 6

load_dotenv()


@lru_cache(maxsize=1)
def _workspace() -> WorkspaceClient:
    return WorkspaceClient()


@lru_cache(maxsize=1)
def _index():
    """Create the index handle once and reuse it across queries."""
    return AISearchClient(disable_notice=True).get_index(ENDPOINT_NAME, INDEX_NAME)


def embed_query(text: str) -> list[float]:
    w = _workspace()
    url = f"{w.config.host.rstrip('/')}/ai-gateway/mlflow/v1/embeddings"
    for attempt in range(MAX_RETRIES):
        resp = requests.post(
            url,
            headers={**w.config.authenticate(), "Content-Type": "application/json"},
            json={"model": MODEL_SERVICE, "input": [text]},
            timeout=60,
        )
        if resp.status_code == 429:  # workspace rate limit: back off and retry
            time.sleep(min(30, 2**attempt))
            continue
        resp.raise_for_status()
        vector = resp.json()["data"][0]["embedding"]
        if len(vector) != EMBED_DIM:
            raise ValueError(f"Expected {EMBED_DIM} dims, got {len(vector)}")
        return vector
    raise RuntimeError("Embedding request kept returning 429")


def search(query: str, k: int = 5) -> list[dict]:
    """Return the top-k chunks as dicts with document_id, page_number, content, score."""
    result = _index().similarity_search(
        query_vector=embed_query(query), columns=RETURN_COLUMNS, num_results=k
    )
    cols = [c["name"] for c in result["manifest"]["columns"]]
    return [dict(zip(cols, row)) for row in result["result"]["data_array"]]


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit('Usage: python -m retriever.search "your question"')
    for hit in search(" ".join(sys.argv[1:])):
        print(f"[{hit['document_id']} p.{hit['page_number']}] score={hit['score']:.3f}")
        print(f"  {hit['content'][:300]}\n")


if __name__ == "__main__":
    main()
