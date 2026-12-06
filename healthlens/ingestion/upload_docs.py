"""Upload guideline PDFs to the raw.documents volume.

Parsing and chunking run in Databricks (sql/08_ai_chunk_pipeline.sql).
Auth: same as upload_mimic.py (DATABRICKS_HOST / DATABRICKS_TOKEN in .env).

Usage (from the healthlens folder):
    uv run python -m ingestion.upload_docs
"""

from pathlib import Path

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

DOCS_DIR = Path(__file__).parent / "data" / "docs"
GUIDELINES_DIR = "/Volumes/healthlens/raw/documents/guidelines"


def main() -> None:
    load_dotenv()
    pdfs = sorted(DOCS_DIR.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No PDFs found in {DOCS_DIR}")

    w = WorkspaceClient()
    w.files.create_directory(GUIDELINES_DIR)
    for pdf in pdfs:
        target = f"{GUIDELINES_DIR}/{pdf.name}"
        with pdf.open("rb") as f:
            w.files.upload(target, f, overwrite=True)
        print(f"uploaded {pdf.name} -> {target}")


if __name__ == "__main__":
    main()
