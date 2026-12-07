"""Create (or update) the HealthLens Genie Agent.

Validates every example and benchmark SQL on the SQL warehouse first, so a
broken statement never reaches the space. If a space with the same title
exists, it is updated in place.

Usage (from the healthlens folder):
    uv run python -m genie.create_space
"""

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

from genie.space_config import DESCRIPTION, TITLE, all_sql, build_serialized_space


def pick_warehouse(w: WorkspaceClient) -> str:
    warehouses = [x for x in w.warehouses.list() if str(x.warehouse_type).endswith("PRO")]
    if not warehouses:
        raise SystemExit("No Pro or Serverless SQL warehouse found (Genie requires one)")
    return warehouses[0].id


def validate_sql(w: WorkspaceClient, warehouse_id: str) -> None:
    bad = 0
    for label, sql in all_sql():
        r = w.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=sql, wait_timeout="50s"
        )
        if r.status.error:
            bad += 1
            print(f"INVALID  {label}\n         {r.status.error.message[:200]}")
    if bad:
        raise SystemExit(f"{bad} SQL statement(s) failed validation; space not created")
    print(f"validated {len(all_sql())} SQL statements")


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    warehouse_id = pick_warehouse(w)
    validate_sql(w, warehouse_id)

    serialized = build_serialized_space()
    existing = [s for s in (w.genie.list_spaces().spaces or []) if s.title == TITLE]
    if existing:
        space = w.genie.update_space(
            existing[0].space_id,
            title=TITLE,
            description=DESCRIPTION,
            warehouse_id=warehouse_id,
            serialized_space=serialized,
        )
        print(f"updated space {space.space_id}")
    else:
        space = w.genie.create_space(
            warehouse_id=warehouse_id,
            serialized_space=serialized,
            title=TITLE,
            description=DESCRIPTION,
        )
        print(f"created space {space.space_id}")
    print(f"open: {w.config.host.rstrip('/')}/genie/rooms/{space.space_id}")


if __name__ == "__main__":
    main()
