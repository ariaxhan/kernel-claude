#!/bin/bash
# KERNEL: Interrupt hook. Records who stopped a turn (user|session|system) as a
# one-line breadcrumb that session-start.sh surfaces to the resuming session.
# Backs invariant I0.13 (external triggers are canonical). Interrupt hooks cannot
# block and their output is ignored, so this is fail-open: always exit 0, local
# write only, no network, no git.
trap 'exit 0' ERR
IN=$(cat 2>/dev/null) || IN=""
field() { printf '%s' "$IN" | sed -n "s/.*\"$1\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p" | head -n1; }
SRC=$(field interrupt_source); SID=$(field session_id); CWD=$(field cwd)
case "$SRC" in user|session|system) ;; *) SRC="unknown" ;; esac
SID=$(printf '%s' "$SID" | tr -cd 'A-Za-z0-9_-' | cut -c1-64)
ROOT="${CLAUDE_PROJECT_DIR:-${CWD:-$PWD}}"
[ -d "$ROOT/_meta" ] || exit 0
printf '%s|%s|%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$SRC" "${SID:-unknown}" >> "$ROOT/_meta/.interrupts.log" 2>/dev/null
# keep the log bounded
if [ "$(wc -l < "$ROOT/_meta/.interrupts.log" 2>/dev/null || echo 0)" -gt 200 ]; then
  tail -n 50 "$ROOT/_meta/.interrupts.log" > "$ROOT/_meta/.interrupts.log.tmp" 2>/dev/null && mv "$ROOT/_meta/.interrupts.log.tmp" "$ROOT/_meta/.interrupts.log"
fi
exit 0
