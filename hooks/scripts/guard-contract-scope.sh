#!/bin/sh
# Safety gate: never source the circuit breaker or silently skip parser failures.
if ! command -v python3 >/dev/null 2>&1; then
    echo "BLOCKED: contract scope requires python3" >&2
    exit 2
fi
python3 "$(dirname "$0")/guard-contract-scope.py"
result=$?
[ "$result" -eq 0 ] && exit 0
exit 2
