"""Ask the Genie Agent each benchmark question and compare with ground truth.

For every benchmark, the expected SQL runs on the warehouse. Genie answers the
same question in natural language. A question passes when every value in the
expected result also appears in Genie's result (Genie may add extra columns).
Mismatches print Genie's SQL so you can judge them.

Usage (from the healthlens folder):
    uv run python -m genie.run_benchmarks
"""

from collections import Counter

from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

from genie.create_space import pick_warehouse
from genie.space_config import BENCHMARKS, TITLE


def norm(v) -> str:
    if v is None:
        return "null"
    s = str(v).strip().lower()
    try:
        return str(round(float(s), 1))
    except ValueError:
        return s


def cells(rows) -> Counter:
    return Counter(norm(c) for r in rows for c in r)


def run_sql(w, warehouse_id, sql):
    r = w.statement_execution.execute_statement(warehouse_id=warehouse_id, statement=sql, wait_timeout="50s")
    if r.status.error:
        raise RuntimeError(r.status.error.message[:200])
    return r.result.data_array or []


def ask_genie(w, space_id, question):
    msg = w.genie.start_conversation_and_wait(space_id, question)
    sql, rows, text = None, None, None
    for att in msg.attachments or []:
        if att.query is not None:
            sql = att.query.query
            res = w.genie.get_message_query_result_by_attachment(
                space_id, msg.conversation_id, msg.message_id, att.attachment_id
            )
            rows = (res.statement_response.result.data_array or []) if res.statement_response.result else []
        if att.text is not None:
            text = att.text.content
    return sql, rows, text


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    warehouse_id = pick_warehouse(w)
    space = next(s for s in (w.genie.list_spaces().spaces or []) if s.title == TITLE)
    passed = 0
    for i, (question, expected_sql) in enumerate(BENCHMARKS, 1):
        expected = run_sql(w, warehouse_id, expected_sql)
        try:
            sql, rows, text = ask_genie(w, space.space_id, question)
        except Exception as ex:  # keep going so one failure doesn't hide the rest
            print(f"[{i}] ERROR  {question}\n      {type(ex).__name__}: {str(ex)[:200]}")
            continue
        ok = rows is not None and not (cells(expected) - cells(rows))
        passed += ok
        print(f"[{i}] {'PASS' if ok else 'FAIL'}  {question}")
        if not ok:
            print(f"      expected: {expected[:3]}")
            print(f"      genie   : {(rows or [])[:3]}  text={text!r}")
            print(f"      genie sql: {(sql or '')[:400]!r}")
    print(f"\n{passed}/{len(BENCHMARKS)} benchmark questions passed")


if __name__ == "__main__":
    main()
