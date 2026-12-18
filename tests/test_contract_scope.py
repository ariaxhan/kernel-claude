"""Exercise the registered hook against a real, isolated AgentDB database."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ContractScope(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        db = self.root / '_meta/agentdb/agent.db'
        db.parent.mkdir(parents=True)
        self.db = sqlite3.connect(db)
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT / 'orchestration/agentdb/schema.sql').read_text())
        self.contract({'files': ['src/*.py'], 'agent': 'lane-worker'})
        self.env = {**os.environ, 'CLAUDE_PROJECT_DIR': str(self.root), 'AGENTDB_ROOT': str(self.root)}
        self.cwd = self.root
        self.role = 'lane-worker'

    def contract(self, constraints):
        self.db.execute('DELETE FROM context')
        self.db.execute("INSERT INTO context(id,type,content) VALUES('CR-test','contract',?)",
                        (json.dumps({'constraints': constraints}),))
        self.db.commit()

    def call(self, tool, **inputs):
        config = json.loads((ROOT / 'hooks/hooks.json').read_text())
        entry = next(e for e in config['hooks']['PreToolUse']
                     if e['matcher'] == 'Write|Edit|Bash')
        command = entry['hooks'][0]['command'].replace('${CLAUDE_PLUGIN_ROOT}', str(ROOT))
        return subprocess.run([command], input=json.dumps({
            'cwd': str(self.cwd), 'tool_name': tool, 'tool_input': inputs,
            'agent_type': self.role}),
            text=True, capture_output=True, env=self.env)

    def test_live_denial(self):
        result = self.call('Edit', file_path=str(self.root / 'outside.py'), new_string='breach')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('outside contract', result.stderr)
        self.assertFalse((self.root / 'outside.py').exists())

    def test_allowed_write(self):
        self.assertEqual(self.call('Write', file_path='src/ok.py').returncode, 0)

    def test_traversal_and_nested_glob_denied(self):
        for path in ['src/../outside.py', 'src/deep/out.py']:
            self.assertEqual(self.call('Write', file_path=path).returncode, 2)

    def test_symlink_denied(self):
        (self.root / 'src').symlink_to(self.root.parent, target_is_directory=True)
        self.assertEqual(self.call('Write', file_path='src/out.py').returncode, 2)

    def test_lane_git_denied(self):
        for command in ['git commit -m hi', 'git -C . push', 'echo ok; git commit',
                        'bash -c "git push"', "git com''mit -m hi", r'git pu\sh', "g''it push", 'echo x#; git commit -m hi',
                        'bash -c "git com\'\'mit -m hi"']:
            self.assertEqual(self.call('Bash', command=command).returncode, 2, command)
        self.assertEqual(self.call('Bash', command='git diff --name-only').returncode, 0)

    def test_codex_shell_checked(self):
        self.assertEqual(self.call('shell', command='git push').returncode, 2)
        self.assertEqual(self.call('shell', command='git diff').returncode, 0)
        self.assertEqual(self.call('exec_command', cmd='git push').returncode, 2)
        self.assertEqual(self.call('exec_command', cmd='git diff').returncode, 0)

    def test_missing_files_denied(self):
        self.contract({})
        self.assertEqual(self.call('Write', file_path='any.py').returncode, 2)

    def test_patch_all_paths_checked(self):
        patch = '*** Begin Patch\n*** Update File: src/ok.py\n+x\n*** Add File: outside.py\n+x\n*** End Patch'
        self.assertEqual(self.call('Edit', COMMAND=patch).returncode, 2)

    def test_agentdb_override_used(self):
        shared = self.root / 'shared'
        shared_db = shared / '_meta/agentdb/agent.db'
        shared_db.parent.mkdir(parents=True)
        with sqlite3.connect(shared_db) as db:
            self.db.backup(db)
        self.db.execute('DELETE FROM context')
        self.db.commit()
        self.env['AGENTDB_ROOT'] = str(shared)
        self.assertEqual(self.call('Write', file_path='outside.py').returncode, 2)

    def test_nested_cwd_finds_ancestor_database(self):
        self.env.pop('AGENTDB_ROOT')
        self.cwd = self.root / 'nested'
        self.cwd.mkdir()
        self.assertEqual(self.call('Write', file_path='outside.py').returncode, 2)
        self.assertEqual(self.call('Write', file_path='../src/ok.py').returncode, 2)
        self.assertEqual(self.call('Write', file_path=str(self.root / 'src/ok.py')).returncode, 0)

    def test_corrupt_contract_denied(self):
        self.db.execute("UPDATE context SET content='not json'")
        self.db.commit()
        self.assertEqual(self.call('Write', file_path='src/ok.py').returncode, 2)

    def test_surgeon_can_commit(self):
        self.role = 'surgeon'
        self.contract({'files': ['src/*.py'], 'agent': 'surgeon'})
        self.assertEqual(self.call('Bash', command='git commit -m ok').returncode, 0)

    def test_no_contract_unrestricted(self):
        self.role = ''
        self.db.execute('DELETE FROM context')
        self.db.commit()
        self.assertEqual(self.call('Write', file_path='any.py').returncode, 0)

    def test_interactive_ignores_corrupt_worker_contract(self):
        self.role = ''
        self.db.execute("UPDATE context SET content='--help'")
        self.db.commit()
        self.assertEqual(self.call('Bash', command='agentdb contract close').returncode, 0)
        self.assertEqual(self.call('Write', file_path='outside.py').returncode, 0)

    def test_interactive_ignores_valid_worker_contract(self):
        self.role = ''
        self.assertEqual(self.call('Write', file_path='outside.py').returncode, 0)


if __name__ == '__main__':
    unittest.main()
