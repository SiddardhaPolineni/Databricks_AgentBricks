"""Upload local MIMIC-IV demo files to the Unity Catalog volume.

Auth: set DATABRICKS_HOST and DATABRICKS_TOKEN in healthlens/.env
(.env is git-ignored), or use any other databricks-sdk auth method.

Usage (from the healthlens folder):
    uv run python -m ingestion.upload_mimic
"""

from pathlib import Path

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

DATA_DIR = Path(__file__).parent / "data"
VOLUME_DIR = "/Volumes/healthlens/raw/structured/mimic"

EXPECTED = [
    "patients",
    "admissions",
    "diagnoses_icd",
    "d_icd_diagnoses",
    "labevents",
    "d_labitems",
    "prescriptions",
    "procedures_icd",
    "d_icd_procedures",
    "icustays",
]


def main() -> None:
    load_dotenv()
    missing = [n for n in EXPECTED if not (DATA_DIR / f"{n}.csv.gz").exists()]
    if missing:
        raise SystemExit(f"Missing files in {DATA_DIR}: {missing}")

    w = WorkspaceClient()
    # Idempotent: creates the folder (and parents) if missing. The volume
    # itself must already exist (sql/01_catalog_schemas.sql).
    w.files.create_directory(VOLUME_DIR)
    for name in EXPECTED:
        local = DATA_DIR / f"{name}.csv.gz"
        target = f"{VOLUME_DIR}/{name}.csv.gz"
        with local.open("rb") as f:
            w.files.upload(target, f, overwrite=True)
        print(f"uploaded {local.name} -> {target}")


if __name__ == "__main__":
    main()
