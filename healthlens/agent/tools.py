"""Tools for the HealthLens agent.

Settings read from .env (next to pyproject.toml):
  DATABRICKS_HOST, DATABRICKS_TOKEN   workspace credentials
  GENIE_SPACE_ID                      Genie Agent used by ask_genie
  AI_SEARCH_ENDPOINT, AI_SEARCH_INDEX guideline index used by search_clinical_guidelines
  EMBEDDING_MODEL_SERVICE             model service that embeds the query (must match the
                                      model that embedded the chunks)
  UC_FUNCTIONS_SCHEMA                 catalog.schema that holds the lookup functions
"""

import os
import time
from functools import lru_cache

import requests
from databricks.ai_search.client import AISearchClient
from databricks.sdk import WorkspaceClient
from databricks_langchain import UCFunctionToolkit
from dotenv import load_dotenv
from langchain_core.tools import tool
from unitycatalog.ai.core.databricks import DatabricksFunctionClient

load_dotenv()

# Size limits for what is passed back to the model.
MAX_TOOL_ROWS = 20  # rows of a Genie result
MAX_CHUNK_CHARS = 900  # characters of each guideline passage
GUIDELINE_RESULTS = 5  # passages returned per search
EMBEDDING_DIM = 1024

UC_FUNCTION_NAMES = [
    "get_patient_summary",
    "get_admission_diagnoses",
    "get_lab_results",
    "get_admission_medications",
    "find_admissions_by_diagnosis",
]


def _env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Add it to the .env file.")
    return value


@lru_cache(maxsize=1)
def _workspace() -> WorkspaceClient:
    return WorkspaceClient()


@lru_cache(maxsize=1)
def _index():
    """AI Search index handle, created once and reused across queries."""
    client = AISearchClient(disable_notice=True)
    return client.get_index(_env("AI_SEARCH_ENDPOINT"), _env("AI_SEARCH_INDEX"))


def _embed_query(text: str) -> list[float]:
    """Embed a query with the same model service that embedded the chunks."""
    w = _workspace()
    url = f"{w.config.host.rstrip('/')}/ai-gateway/mlflow/v1/embeddings"
    for attempt in range(6):
        resp = requests.post(
            url,
            headers={**w.config.authenticate(), "Content-Type": "application/json"},
            json={"model": _env("EMBEDDING_MODEL_SERVICE"), "input": [text]},
            timeout=60,
        )
        if resp.status_code == 429:  # workspace rate limit: back off and retry
            time.sleep(min(30, 2**attempt))
            continue
        resp.raise_for_status()
        vector = resp.json()["data"][0]["embedding"]
        if len(vector) != EMBEDDING_DIM:
            raise ValueError(f"Expected {EMBEDDING_DIM} dimensions, got {len(vector)}")
        return vector
    raise RuntimeError("Embedding request kept returning 429 (rate limited)")


@tool
def ask_genie(question: str) -> str:
    """Answer an open-ended question about the whole hospital dataset in natural language.

    Use it for counts, averages, rates, rankings and comparisons across many
    patients or admissions, for example "mortality rate for sepsis admissions"
    or "average length of stay by admission type". Genie writes and runs the SQL
    and returns the SQL, the result rows and a short explanation. Do not use it
    for the details of one specific patient or admission, use the lookup tools.

    Args:
        question: The question in plain English, with all the context needed.
    """
    w = _workspace()
    space_id = _env("GENIE_SPACE_ID")
    msg = w.genie.start_conversation_and_wait(space_id, question)
    out: list[str] = []
    for att in msg.attachments or []:
        if att.text is not None and att.text.content:
            out.append(att.text.content.strip())
        if att.query is not None:
            res = w.genie.get_message_query_result_by_attachment(
                space_id, msg.conversation_id, msg.message_id, att.attachment_id
            )
            stmt = res.statement_response
            cols = [c.name for c in stmt.manifest.schema.columns] if stmt.manifest else []
            rows = (stmt.result.data_array or []) if stmt.result else []
            out.append("SQL used:\n" + (att.query.query or "").strip())
            out.append("Result columns: " + ", ".join(cols))
            for r in rows[:MAX_TOOL_ROWS]:
                out.append(" | ".join("NULL" if v is None else str(v) for v in r))
            if len(rows) > MAX_TOOL_ROWS:
                out.append(f"... {len(rows) - MAX_TOOL_ROWS} more rows not shown")
    return "\n".join(out) if out else "Genie returned no answer."


@tool
def search_clinical_guidelines(query: str) -> str:
    """Search the clinical practice guidelines and return the most relevant passages.

    Covers sepsis (Surviving Sepsis Campaign 2021), heart failure (AHA/ACC/HFSA
    2022), acute kidney injury (KDIGO 2012), community-acquired pneumonia
    (ATS/IDSA 2019) and part of the ADA Standards of Care (2026, no hospital care
    chapter). Each passage starts with [document, p.N] for citation.
    Use it for what a guideline recommends, thresholds, definitions and drug choices.

    Args:
        query: What to look for, phrased like a guideline sentence or question.
    """
    result = _index().similarity_search(
        query_vector=_embed_query(query),
        columns=["document_id", "page_number", "content"],
        num_results=GUIDELINE_RESULTS,
    )
    cols = [c["name"] for c in result["manifest"]["columns"]]
    hits = [dict(zip(cols, row)) for row in result["result"]["data_array"]]
    if not hits:
        return "No guideline passages found."
    blocks = []
    for h in hits:
        page = int(h["page_number"]) if h.get("page_number") is not None else "?"
        text = " ".join(str(h["content"]).split())[:MAX_CHUNK_CHARS]
        blocks.append(f"[{h['document_id']}, p.{page}] {text}")
    return "\n\n".join(blocks)


@lru_cache(maxsize=1)
def get_tools() -> list:
    """Genie, guideline search and the Unity Catalog lookup functions (built once)."""
    schema = _env("UC_FUNCTIONS_SCHEMA")
    uc_tools = UCFunctionToolkit(
        function_names=[f"{schema}.{name}" for name in UC_FUNCTION_NAMES],
        client=DatabricksFunctionClient(),
    ).tools
    return [ask_genie, search_clinical_guidelines, *uc_tools]
