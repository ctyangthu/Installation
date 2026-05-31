#!/usr/bin/env python3
"""
Executes a SQL query against an in-memory SQLite database built from the provided schema.
Input (stdin): JSON with keys "schema" (DDL string) and "sql" (SELECT query).
Output (stdout): JSON with execution results or error details.
"""
import sys
import json
import sqlite3


def run_query(schema: str, sql: str) -> dict:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        # Create tables from schema (split on semicolons)
        for stmt in (s.strip() for s in schema.split(";") if s.strip()):
            cur.execute(stmt)
        conn.commit()

        cur.execute(sql)
        columns = [d[0] for d in cur.description] if cur.description else []
        rows = [list(row) for row in cur.fetchall()]

        return {
            "success": True,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}
    finally:
        conn.close()


if __name__ == "__main__":
    data = json.loads(sys.stdin.read())
    result = run_query(data.get("schema", ""), data.get("sql", ""))
    print(json.dumps(result, indent=2))
