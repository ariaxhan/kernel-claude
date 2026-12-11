"""Safety regressions. Run: python3 -m unittest discover -s tests -p test_claude_dispatch.py"""
from pathlib import Path
import os
import subprocess
import unittest

import yaml

WF = Path(__file__).resolve().parents[1] / '.github/workflows'
WORKFLOW = (Path(__file__).resolve().parents[1] / '.github/workflows/claude.yml').read_text()


class DispatchSafety(unittest.TestCase):
    def test_dispatch_requires_issue_input(self):
        self.assertIn('  workflow_dispatch:\n    inputs:\n      issue:', WORKFLOW)
        self.assertIn('        required: true\n        type: string', WORKFLOW)

    def test_dispatch_is_owner_or_workflow_bot(self):
        self.assertIn("(github.event_name == 'workflow_dispatch' && (github.actor == github.repository_owner || github.actor == 'github-actions[bot]')) ||", WORKFLOW)
        self.assertIn("allowed_bots: ${{ github.event_name == 'workflow_dispatch' && 'github-actions[bot]' || '' }}", WORKFLOW)
        self.assertNotIn("allowed_bots: '*'", WORKFLOW)
        self.assertEqual(WORKFLOW.count('["OWNER", "MEMBER", "COLLABORATOR"]'), 3)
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

    def test_all_workflows_parse_and_prompt_not_truncated(self):
        for name in ['claude', 'maintenance', 'research-scout', 'self-improve']:
            with self.subTest(name=name):
                self.assertIsInstance(yaml.safe_load((WF / f'{name}.yml').read_text()), dict)
        with_ = yaml.safe_load(WORKFLOW)['jobs']['claude']['steps'][-1]['with']
        for text in ['${{', '}}', 'Implement issue #{0}']:
            self.assertIn(text, with_['prompt'])
        self.assertIn('inputs.issue || github.event.issue.number', WORKFLOW)

    def test_filing_workflows_dispatch_claude(self):
        for name in ['maintenance', 'research-scout', 'self-improve']:
            with self.subTest(name=name):
                text = (WF / f'{name}.yml').read_text()
                data = yaml.safe_load(text)
                self.assertEqual(data['permissions']['actions'], 'write')
                self.assertIn('gh workflow run claude.yml --repo "$GITHUB_REPOSITORY" --ref main -f issue="$ISSUE_NUMBER"', text)
                self.assertIn('exit $status', text)
                self.assertNotIn('auto-trigger', text)


if __name__ == '__main__':
    unittest.main()
