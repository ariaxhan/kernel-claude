#!/usr/bin/env python3
"""Private verbatim requests. Hook: JSON stdin; backfill: --backfill ROLLOUT --session ID.
Only response_item user content is backfilled (event_msg duplicates are ignored).
Override --ledger for fixtures; default is outside Git under ~/.local/share/kernel.
Observational hook errors are visible on stderr and exit zero; backfill errors exit one.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import uuid

DEFAULT = Path.home() / '.local/share/kernel/user-requests/requests.jsonl'


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def append(path, record):
    path = Path(path).expanduser()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory = path.parent.lstat()
    if not stat.S_ISDIR(directory.st_mode) or directory.st_uid != os.getuid():
        raise ValueError('ledger directory must be owned by current user and not a symlink')
    os.chmod(path.parent, 0o700)
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'r+', encoding='utf-8') as stream:
        if os.fstat(stream.fileno()).st_uid != os.getuid():
            raise ValueError('ledger must be owned by current user')
        os.fchmod(stream.fileno(), 0o600)
        fcntl.flock(stream, fcntl.LOCK_EX)
        records = [json.loads(line) for line in stream if line.strip()]
        if any(r.get('dedupe_key') == record['dedupe_key'] for r in records):
            return False
        stream.write(json.dumps(record, ensure_ascii=False) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
        return True


def record(session, parts, source, locator, original=None):
    if not isinstance(session, str) or not session:
        raise ValueError('missing session_id')
    if not isinstance(parts, list) or not parts or not all(isinstance(p, str) for p in parts):
        raise ValueError('missing or invalid prompt text')
    identity = json.dumps([session, source, locator, parts], ensure_ascii=False, sort_keys=True)
    return {'kind': 'user-request/verbatim-v1', 'session_id': session,
            'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'source': source, 'locator': locator, 'request_parts_verbatim': parts,
            'part_sha256': [digest(p) for p in parts], 'dedupe_key': digest(identity),
            'original_content': original}


def hook(event, ledger):
    if event.get('hook_event_name', 'UserPromptSubmit') != 'UserPromptSubmit':
        return 0
    prompt = event.get('prompt')
    if not isinstance(prompt, str):
        raise ValueError('UserPromptSubmit requires string prompt')
    locator = {k: event[k] for k in ('event_id', 'message_id', 'turn_id', 'line') if k in event}
    # Without a stable event ID, identical words may be a new user request.
    # Never erase repeated messages merely because their text matches.
    if not locator:
        locator['observation_id'] = str(uuid.uuid4())
    return int(append(ledger, record(event.get('session_id') or event.get('thread_id'),
        [prompt], event.get('transcript_path') or 'UserPromptSubmit', locator)))


def backfill(path, session, ledger):
    count = 0
    with Path(path).open(encoding='utf-8') as stream:
        for number, line in enumerate(stream, 1):
            event = json.loads(line)
            payload = event.get('payload', {})
            if event.get('type') != 'response_item' or payload.get('role') != 'user':
                continue
            content = payload.get('content', [])
            parts = [p['text'] for p in content if isinstance(p, dict) and isinstance(p.get('text'), str)]
            item = record(session, parts, str(Path(path).resolve()),
                          {'line': number, 'event_sha256': digest(line),
                           'message_id': payload.get('id'), 'timestamp': event.get('timestamp')}, content)
            count += int(append(ledger, item))
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger', type=Path, default=DEFAULT)
    parser.add_argument('--backfill', type=Path)
    parser.add_argument('--session')
    args = parser.parse_args()
    try:
        if args.backfill:
            count = backfill(args.backfill, args.session, args.ledger)
            print(json.dumps({'added': count, 'ledger': str(args.ledger)}))
        else:
            hook(json.load(sys.stdin), args.ledger)
    except Exception as exc:
        # Never echo payloads, exceptions, or paths: those may contain private content.
        detail = str(exc) if isinstance(exc, ValueError) and not isinstance(exc, json.JSONDecodeError) else ('errno=' + str(exc.errno) if isinstance(exc, OSError) else 'invalid JSON or ledger record')
        print('preserve-user-request: preservation failed (' + type(exc).__name__ +
              '): ' + detail, file=sys.stderr)
        return 1 if args.backfill else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
