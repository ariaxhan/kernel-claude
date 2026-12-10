#!/usr/bin/env python3
"""Repo-local error-time closure. JSONL events are append-only and lock protected."""
import argparse
import datetime
import fcntl
import hashlib
import json
from pathlib import Path
import sys

LEDGERS = ('beliefs', 'patterns', 'anomalies', 'questions')


def scaffold(root):
    for name in LEDGERS:
        path = root / '_meta/ledgers' / (name + '.jsonl')
        if not path.is_file():
            raise ValueError(f'MISSING retrospective scaffold: {path}')
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        if not rows or any(not isinstance(row, dict) for row in rows):
            raise ValueError(f'Invalid or empty ledger: {path}')


def state(events):
    result = {}
    for event in events:
        if event['event'] == 'open':
            result[event['id']] = event
        elif event['event'] in ('lesson', 'waive'):
            result.pop(event['id'], None)
    return result


def run(args):
    root = Path(args.root).resolve()
    scaffold(root)
    path = root / '_meta/ledgers/errors.jsonl'
    with path.open('a+', encoding='utf8') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        events = [json.loads(line) for line in stream if line.strip()]
        pending = state(events)
        if args.command in ('list', 'check'):
            for event in pending.values():
                print(json.dumps(event, ensure_ascii=False))
            return int(args.command == 'check' and bool(pending))
        event = {'event': args.command, 'ts': datetime.datetime.now(datetime.timezone.utc).isoformat()}
        if args.command == 'record':
            if not args.gate.strip() or not args.evidence.strip():
                raise ValueError('gate and evidence must be nonempty')
            key = hashlib.sha256(args.gate.encode()).hexdigest()[:16]
            if key in pending:
                return 0
            event.update(event='open', id=key, gate=args.gate, evidence=args.evidence)
        else:
            if args.id not in pending:
                raise ValueError('No open defect with that id')
            if not args.reason.strip():
                raise ValueError('A lesson or waiver requires a nonempty reason')
            event.update(id=args.id, reason=args.reason)
        stream.write(json.dumps(event, ensure_ascii=False) + '\n')
        stream.flush()
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=Path(__file__).resolve().parents[2])
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('list', 'check'):
        commands.add_parser(name)
    record = commands.add_parser('record')
    record.add_argument('--gate', required=True)
    record.add_argument('--evidence', required=True)
    for name in ('lesson', 'waive'):
        close = commands.add_parser(name)
        close.add_argument('id')
        close.add_argument('--reason', required=True)
    try:
        return run(parser.parse_args())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'error-loop: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
