#!/usr/bin/env python3
"""Validates that a SQL string is a read-only SELECT with subquery nesting depth ≤ 2."""
import sys
import json
import re


def validate_sql(sql: str) -> dict:
    sql_clean = sql.strip()
    sql_upper = sql_clean.upper()

    if not re.match(r'\s*SELECT\b', sql_upper):
        return {"valid": False, "error": "Query must begin with SELECT"}

    # Forbidden write/DDL keywords
    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP", "CREATE",
        "ALTER", "TRUNCATE", "GRANT", "REVOKE", "REPLACE",
    ]
    for kw in forbidden:
        if re.search(rf'\b{kw}\b', sql_upper):
            return {"valid": False, "error": f"Forbidden keyword: {kw}"}

    # Forbidden advanced features
    if re.search(r'\bOVER\s*\(', sql_upper):
        return {"valid": False, "error": "Window functions (OVER) are not allowed"}

    # CTE: WITH ... AS ( at top level
    if re.match(r'\s*WITH\b', sql_upper) and re.search(r'\bAS\s*\(', sql_upper):
        return {"valid": False, "error": "CTEs (WITH … AS) are not allowed"}

    if re.search(r'\bRECURSIVE\b', sql_upper):
        return {"valid": False, "error": "Recursive queries are not allowed"}

    # Subquery nesting: count SELECTs inside parentheses
    # Total SELECT count minus the outer one gives nesting depth
    select_count = len(re.findall(r'\bSELECT\b', sql_upper))
    nesting_depth = select_count - 1  # outer SELECT doesn't count

    if nesting_depth > 2:
        return {
            "valid": False,
            "error": f"Subquery nesting depth {nesting_depth} exceeds maximum of 2",
        }

    return {"valid": True, "error": None, "nesting_depth": nesting_depth}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raw = " ".join(sys.argv[1:])
    else:
        raw = sys.stdin.read()

    # Accept bare SQL string or JSON envelope {"sql": "..."}
    try:
        data = json.loads(raw)
        sql = data.get("sql", raw)
    except (json.JSONDecodeError, AttributeError):
        sql = raw

    print(json.dumps(validate_sql(sql)))
