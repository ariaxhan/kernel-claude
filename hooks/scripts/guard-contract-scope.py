"""PreToolUse contract boundary. AgentDB contract close deletes the context row.

The latest project contract is authoritative (AgentDB has no session binding).
Paths are project-relative globs; * matches one component, ** matches many.
This gate covers Write/Edit and literal git commit/push Bash invocations, not a
shell sandbox. Arbitrary programs and indirect shell writes need OS isolation.
"""
import fnmatch
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import sys


def deny(reason):
    print('BLOCKED: contract scope: ' + reason, file=sys.stderr)
    raise SystemExit(2)


def matches(parts, pattern):
    if not pattern:
        return not parts
    if pattern[0] == '**':
        return matches(parts, pattern[1:]) or bool(parts) and matches(parts[1:], pattern)
    return bool(parts) and fnmatch.fnmatchcase(parts[0], pattern[0]) and matches(parts[1:], pattern[1:])


def database_root(cwd):
    if os.environ.get('AGENTDB_ROOT'):
        return Path(os.environ['AGENTDB_ROOT']).resolve()
    vaults = os.environ.get('KERNEL_VAULTS')
    vaults = Path(vaults).resolve() if vaults else None
    for directory in (cwd, *cwd.parents):
        if directory == Path('/'):
            break
        if (directory / '_meta').is_dir() or (directory / '.claude').is_dir():
            if vaults and directory != vaults and directory.parent == vaults:
                continue
            return directory
    return cwd


def git_publication(command):
    # shlex removes shell quoting/escapes, including com''mit and pu\sh.
    normalized = command
    for _ in range(8):
        tokens = shlex.split(normalized, comments=False)
        expanded = ' '.join(tokens)
        if re.search(r'\bgit\b', expanded) and re.search(r'\b(commit|push)\b', expanded):
            return True
        if expanded == normalized:
            return False
        normalized = expanded
    deny('shell quoting exceeds inspection limit')


def main():
    payload = json.load(sys.stdin)
    tool = payload['tool_name']
    inputs = payload['tool_input']
    # Project-wide contracts belong to delegated agents, not the interactive
    # coordinator. A stale or corrupt worker record must not lock out its owner.
    if not payload.get('agent_type') and not payload.get('agent_id'):
        return
    root = Path(os.environ.get('CLAUDE_PROJECT_DIR') or payload['cwd']).resolve()
    cwd = Path(payload.get('cwd', str(root))).resolve()
    db_path = database_root(cwd) / '_meta/agentdb/agent.db'
    role = payload.get('agent_type', '').split(':')[-1]
    if not db_path.exists():
        if role in ('surgeon', 'lane-worker'):
            deny('scoped agent requires an active AgentDB contract')
        return
    with sqlite3.connect(db_path.as_uri() + '?mode=ro', uri=True, timeout=1) as db:
        row = db.execute("SELECT content FROM context WHERE type='contract' ORDER BY ts DESC, rowid DESC LIMIT 1").fetchone()
    if row is None:
        if role in ('surgeon', 'lane-worker'):
            deny('scoped agent requires an active AgentDB contract')
        return
    contract = json.loads(row[0])
    constraints = contract['constraints']
    files = constraints['files']
    if not isinstance(files, list) or not files or any(not isinstance(p, str) or not p for p in files):
        deny('constraints.files must be a nonempty array of paths')
    for pattern in files:
        if Path(pattern).is_absolute() or '..' in Path(pattern).parts:
            deny('allowlist must contain project-relative paths without traversal')
    if tool in ('Bash', 'shell', 'exec_command'):
        command = inputs.get('command', inputs.get('COMMAND', inputs.get('cmd')))
        if not isinstance(command, str):
            deny('missing Bash command')
        lane = 'lane-worker' in (role, constraints.get('agent'), contract.get('agent'), contract.get('role'))
        # Conservative across shell wrappers, separators, options and quoted tokens.
        if (lane or constraints.get('no_commit') is True) and git_publication(command):
            deny('lane-worker/no_commit contract forbids git commit and git push')
        return
    paths = []
    if isinstance(inputs.get('file_path'), str):
        paths.append(inputs['file_path'])
    patch = inputs.get('patch') or inputs.get('COMMAND') or inputs.get('command')
    if isinstance(patch, str) and patch.startswith('*** Begin Patch'):
        paths.extend(re.findall(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$', patch, re.M))
    if not paths:
        deny('no inspectable Write/Edit path')
    for name in paths:
        path = Path(name)
        resolved = (cwd / path).resolve()
        try:
            relative = resolved.relative_to(root)
        except ValueError:
            deny('path outside contract project: ' + name)
        if '..' in path.parts or not any(matches(relative.parts, Path(p).parts) for p in files):
            deny('path outside contract allowlist: ' + name)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:  # A safety gate must deny on any validation failure.
        deny('cannot validate active contract: ' + str(error))
