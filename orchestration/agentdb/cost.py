#!/usr/bin/env python3
"""Provider cost snapshots at write-end; no token-to-dollar estimation."""
import argparse
import json
import math
import os
from pathlib import Path
import sqlite3
import sys

FIELDS = ("session_id", "agent_id", "scope", "run_id", "lane_id", "source", "cost_usd", "tokens_in", "tokens_out", "max_budget_usd")

def normalize(item, agent):
    if not isinstance(item, dict):
        raise ValueError("cost must be an object or list of objects")
    row = dict(item)
    row.setdefault("session_id", os.environ.get("AGENTDB_SESSION_ID") or os.environ.get("CLAUDE_SESSION_ID"))
    row.setdefault("agent_id", agent)
    row.setdefault("scope", "agent")
    validate_identity(row)
    validate_numbers(row)
    return tuple(row.get(key) for key in FIELDS)

def validate_identity(row):
    for key in ("session_id", "agent_id", "source"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"cost.{key} must be a nonempty string")
    if row["scope"] not in ("agent", "session"):
        raise ValueError("cost.scope must be agent or session")
    if row["scope"] == "session":
        row["agent_id"] = "session"
    for key in ("run_id", "lane_id"):
        if row.get(key) is not None and not isinstance(row[key], str):
            raise ValueError(f"cost.{key} must be a string or null")

def validate_numbers(row):
    for key in ("cost_usd", "max_budget_usd", "tokens_in", "tokens_out"):
        value = row.get(key)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"cost.{key} must be finite and nonnegative or null")
        if key.startswith("tokens_") and (not isinstance(value, int) or value > 9223372036854775807):
            raise ValueError(f"cost.{key} must be a SQLite integer or null")

def write(db, payload, agent):
    content = json.loads(payload)
    if not isinstance(content, dict) or "cost" not in content:
        return
    items = content["cost"]
    rows = [normalize(item, agent) for item in (items if isinstance(items, list) else [items])]
    columns = ",".join(FIELDS)
    updates = ",".join(f"{key}=excluded.{key}" for key in FIELDS[3:])
    with db:
        db.executemany(f"INSERT INTO cost_tracking ({columns}) VALUES ({','.join('?' for _ in FIELDS)}) ON CONFLICT(session_id,agent_id,scope) DO UPDATE SET {updates},updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now')", rows)

def sum_known(rows):
    values = [row["cost_usd"] for row in rows if row["cost_usd"] is not None]
    return sum(values) if values else None

def summarize(rows):
    totals = {row["session_id"] for row in rows if row["scope"] == "session"}
    counted = [r for r in rows if r["scope"] == "session" or r["session_id"] not in totals]
    agents = [r for r in rows if r["scope"] == "agent"]
    return {"known_cost_usd": sum_known(counted), "unknown_rows": sum(r["cost_usd"] is None for r in counted), "agent_cost_usd": sum_known(agents), "rows": rows}

def dollars(value):
    return "unknown" if value is None else f"${value:.6f}"

def render_row(row):
    budget = row["max_budget_usd"]
    cost = row["cost_usd"]
    alert = " | BUDGET EXCEEDED" if budget is not None and cost is not None and cost >= budget else ""
    print(f"    {row['session_id']}/{row['agent_id']} [{row['scope']}] lane={row['lane_id'] or 'unknown'}: {dollars(cost)} ({row['source']}){alert}")

def report(db, days, as_json):
    rows = [dict(row) for row in db.execute("SELECT * FROM cost_tracking WHERE datetime(updated_at) >= datetime('now', ?)", (f"-{days} days",))]
    result = summarize(rows)
    if as_json:
        print(json.dumps(result, allow_nan=False))
        return
    print(f"  Provider-reported cost: {dollars(result['known_cost_usd'])} | Unknown cost rows: {result['unknown_rows']} | Snapshots: {len(rows)}")
    print("  Session totals supersede child snapshots; agent/lane breakdown is not additive.")
    for row in rows:
        render_row(row)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("db")
    parser.add_argument("mode", choices=("write", "report"))
    parser.add_argument("payload", nargs="?")
    parser.add_argument("--agent", default="orchestrator")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.days < 0:
        parser.error("days must be nonnegative")
    try:
        with sqlite3.connect(args.db, timeout=5) as db:
            db.row_factory = sqlite3.Row
            db.executescript(Path(__file__).with_name("migrations").joinpath("018_cost_tracking.sql").read_text())
            if args.mode == "write":
                write(db, args.payload, args.agent)
            else:
                report(db, args.days, args.json)
    except (ValueError, sqlite3.Error, OverflowError) as exc:
        print(f"agentdb cost: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
