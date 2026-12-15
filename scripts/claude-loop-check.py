#!/usr/bin/env python3
"""Retrospective phase 0, step 0: did the implementation loop actually run?

Finds the most recent bot-filed issue carrying the `claude` label and checks
that claude.yml has a run (native `issues` event or explicit `workflow_dispatch` from the filing
workflow, kernel-claude#295), not skipped, started within WINDOW
seconds of that issue's creation. A later run caused by a human relabel does
not count: that is the gap kernel-claude#283 describes.

Usage: claude-loop-check.py [--repo OWNER/NAME] [--fixture FILE.json]
  --fixture reads {"issues": [...], "runs": [...]} in `gh` JSON shape instead
  of calling the API (used to prove both verdicts).
Exit: 0 LIVE, 1 DEAD (missing or skipped), 2 cannot check.
"""
import argparse, json, subprocess, sys
from datetime import datetime

WINDOW = 300

def gh(*args):
    return json.loads(subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout)

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo")
    p.add_argument("--fixture")
    a = p.parse_args()
    try:
        if a.fixture:
            data = json.load(open(a.fixture))
            issues, runs = data["issues"], data["runs"]
        else:
            r = ["-R", a.repo] if a.repo else []
            issues = gh("issue", "list", *r, "--state", "all", "--label", "claude", "-L", "50",
                        "--json", "number,author,createdAt")
            runs = gh("run", "list", *r, "--workflow", "claude.yml", "-L", "100",
                      "--json", "conclusion,createdAt,databaseId")
    except (subprocess.CalledProcessError, OSError, KeyError, ValueError) as e:
        print(f"CANNOT CHECK: {e}")
        return 2
    bot = [i for i in issues if i["author"].get("is_bot") or i["author"]["login"].startswith("app/")
           or i["author"]["login"].endswith("[bot]")]
    if not bot:
        print("CANNOT CHECK: no bot-filed claude-labeled issue")
        return 2
    last = max(bot, key=lambda i: i["createdAt"])
    t0 = ts(last["createdAt"])
    hits = [r for r in runs if 0 <= (ts(r["createdAt"]) - t0).total_seconds() <= WINDOW]
    ok = [r for r in hits if r.get("conclusion") not in ("skipped", "cancelled")]
    if ok:
        print(f"LIVE: issue #{last['number']} -> claude.yml run {ok[0]['databaseId']} ({ok[0]['conclusion']})")
        return 0
    why = "skipped" if hits else "missing"
    print(f"DEAD: issue #{last['number']} filed {last['createdAt']} by {last['author']['login']}: "
          f"claude.yml run (issues or workflow_dispatch) {why} within {WINDOW}s. The implementation loop is not running.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
