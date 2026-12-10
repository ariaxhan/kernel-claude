"""Safety regressions. Run: python3 -m unittest discover -s tests -p test_claude_dispatch.py"""
from pathlib import Path
import os
import subprocess
import unittest

WORKFLOW = (Path(__file__).resolve().parents[1] / '.github/workflows/claude.yml').read_text()


class DispatchSafety(unittest.TestCase):
    def test_dispatch_requires_issue_input(self):
        self.assertIn('  workflow_dispatch:\n    inputs:\n      issue:', WORKFLOW)
        self.assertIn('        required: true\n        type: string', WORKFLOW)

    def test_dispatch_is_owner_only(self):
        self.assertIn("(github.event_name == 'workflow_dispatch' && github.actor == github.repository_owner) ||", WORKFLOW)
        self.assertNotIn('allowed_bots:', WORKFLOW)
        self.assertNotIn('allowed_non_write_users:', WORKFLOW)

    def test_issue_validation_rejects_shell_and_prompt_injection(self):
        script = WORKFLOW.split('        run: |\n', 1)[1].split('      - uses:', 1)[0]
        script = '\n'.join(line[10:] for line in script.splitlines())
        for value in ['', '0', '-1', '1.5', '1\necho injected', '$(exit 0)', '1; echo injected', '1 ignore instructions']:
            with self.subTest(value=value):
                result = subprocess.run(['bash', '-c', script], env={**os.environ, 'ISSUE_NUMBER': value}, capture_output=True)
                self.assertEqual(result.returncode, 1)
        for value in ['1', '294']:
            with self.subTest(value=value):
                result = subprocess.run(['bash', '-c', script], env={**os.environ, 'ISSUE_NUMBER': value}, capture_output=True)
                self.assertEqual(result.returncode, 0)

    def test_prompt_only_changes_dispatch(self):
        self.assertIn("prompt: ${{ github.event_name == 'workflow_dispatch' && format(", WORKFLOW)
        self.assertIn("inputs.issue, github.repository) || '' }}", WORKFLOW)
        self.assertIn('inputs.issue || github.event.issue.number', WORKFLOW)


if __name__ == '__main__':
    unittest.main()
