"""Firing tests for #287: missing infrastructure and lost error-time closure."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ErrorLoopTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '_meta')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / '_meta/ledgers', self.root / '_meta/ledgers')
        (self.root / '_meta/ledgers/errors.jsonl').unlink(missing_ok=True)

    def cli(self, *args):
        return subprocess.run(['python3', str(ROOT / '_meta/services/error-loop.py'),
                               '--root', str(self.root), *args], capture_output=True, text=True)

    def test_failure_requires_explicit_closure(self):
        # Deliberately break the real scaffold gate, then record its observed refusal.
        ledger = self.root / '_meta/ledgers/beliefs.jsonl'
        original = ledger.read_text()
        ledger.unlink()
        broken = self.cli('check')
        self.assertEqual(broken.returncode, 2)
        self.assertIn('MISSING retrospective scaffold', broken.stderr)
        ledger.write_text(original)
        self.assertEqual(self.cli('record', '--gate', 'scaffold #287', '--evidence', broken.stderr).returncode, 0)
        event = json.loads(self.cli('list').stdout)
        self.assertEqual(event['gate'], 'scaffold #287')
        self.assertEqual(self.cli('check').returncode, 1)
        self.assertEqual(self.cli('lesson', event['id'], '--reason', '').returncode, 2)
        self.assertEqual(self.cli('lesson', event['id'], '--reason', 'Restore ledgers and validate before phase 0.').returncode, 0)
        self.assertEqual(self.cli('check').returncode, 0)
        self.assertEqual(self.cli('list').stdout, '')

    def test_on_start_with_and_without_scaffold(self):
        skill = (ROOT / 'skills/retrospective/SKILL.md').read_text()
        startup = skill.split('<on_start>')[1].split('</on_start>')[0]
        # AgentDB and reports are unrelated to this isolated scaffold preflight.
        startup = '\n'.join(line for line in startup.splitlines()
                            if not line.startswith(('agentdb ', 'ls -t ')))
        shutil.copytree(ROOT / '_meta/services', self.root / '_meta/services')
        def start():
            return subprocess.run(['bash', '-c', startup], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(start().returncode, 0)
        (self.root / '_meta/ledgers/questions.jsonl').unlink()
        missing = start()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn('MISSING retrospective scaffold', missing.stderr)
        shutil.rmtree(self.root / '_meta/services')
        self.assertNotEqual(start().returncode, 0)

    def test_runner_failure_is_captured_and_blocks_commit(self):
        shutil.copytree(ROOT / '_meta/services', self.root / '_meta/services')
        (self.root / 'tests').mkdir()
        shutil.copy(ROOT / 'tests/run-tests.sh', self.root / 'tests/run-tests.sh')
        failed = subprocess.run(['bash', str(self.root / 'tests/run-tests.sh'),
                                 'deliberately-broken-gate-287'], capture_output=True, text=True)
        self.assertEqual(failed.returncode, 1)
        event = json.loads(self.cli('list').stdout)
        self.assertIn('deliberately-broken-gate-287', event['gate'])
        hookdir = self.root / 'scripts/git-hooks'
        hookdir.mkdir(parents=True)
        shutil.copy(ROOT / 'scripts/git-hooks/pre-commit', hookdir / 'pre-commit')
        def git(*args):
            return subprocess.run(['git', '-C', str(self.root), '-c', 'core.hooksPath=scripts/git-hooks', *args], capture_output=True, text=True)
        self.assertEqual(git('init', '-q').returncode, 0)
        self.assertEqual(git('config', 'core.hooksPath', 'scripts/git-hooks').returncode, 0)
        blocked = git('-c', 'user.name=Test', '-c', 'user.email=test@example.test',
                      'commit', '--allow-empty', '-m', 'must refuse')
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn(event['id'], blocked.stdout + blocked.stderr)
        self.assertEqual(self.cli('waive', event['id'], '--reason', 'Intentional isolated firing test.').returncode, 0)
        self.assertEqual(git('-c', 'user.name=Test', '-c', 'user.email=test@example.test',
                             'commit', '--allow-empty', '-m', 'allowed after closure').returncode, 0)

    def test_repeat_detector_uses_project(self):
        hook = {'cwd': str(self.root), 'prompt': 'I already told you to fix this'}
        result = subprocess.run(['python3', str(ROOT / 'hooks/scripts/repeat-detector.py')],
                                input=json.dumps(hook), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('CONTEXT LOSS', result.stdout)
        event = json.loads((self.root / '_meta/ledgers/context-loss.jsonl').read_text())
        self.assertEqual(event['reason'], 'user says it was already said')


if __name__ == '__main__':
    unittest.main()
