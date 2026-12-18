import concurrent.futures
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'hooks/scripts/preserve-user-request.py'
spec = importlib.util.spec_from_file_location('preserve', SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Preservation(unittest.TestCase):
    def test_verbatim_dedupe_concurrency_permissions(self):
        with tempfile.TemporaryDirectory() as root:
            ledger = Path(root) / 'private/requests.jsonl'
            text = ' 안녕\n日本語\n  exact spaces  \n'
            event = {'session_id': 'fixture', 'prompt': text, 'event_id': 'one'}
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _: m.hook(event, ledger), range(20)))
            self.assertEqual(sum(results), 1)
            records = [json.loads(l) for l in ledger.read_text().splitlines()]
            self.assertEqual(records[0]['request_parts_verbatim'], [text])
            self.assertEqual(records[0]['part_sha256'], [m.digest(text)])
            self.assertEqual(ledger.stat().st_mode & 0o777, 0o600)
            self.assertEqual(ledger.parent.stat().st_mode & 0o777, 0o700)

    def test_backfill_ignores_event_duplicates(self):
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / 'native.jsonl'
            ledger = Path(root) / 'private/requests.jsonl'
            content = [{'type': 'input_text', 'text': 'a\nb'}, {'type': 'input_text', 'text': '한국어'}]
            source.write_text(json.dumps({'type': 'response_item', 'payload': {'role': 'user', 'content': content}}) + '\n' + json.dumps({'type': 'event_msg', 'payload': {'type': 'user_message', 'message': 'a\nb'}}) + '\n')
            self.assertEqual(m.backfill(source, 'session', ledger), 1)
            self.assertEqual(m.backfill(source, 'session', ledger), 0)
            self.assertEqual(json.loads(ledger.read_text())['original_content'], content)

    def test_repeated_words_without_ids_are_preserved(self):
        with tempfile.TemporaryDirectory() as root:
            ledger = Path(root) / 'private/requests.jsonl'
            for _ in range(2):
                m.hook({'session_id': 's', 'prompt': 'same words'}, ledger)
            self.assertEqual(len(ledger.read_text().splitlines()), 2)

    def test_missing_payload_visible_nonblocking(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], input='{}', text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('preservation failed (ValueError)', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_unwritable_destination_visible_nonblocking(self):
        result = subprocess.run([sys.executable, str(SCRIPT), '--ledger', '/dev/null/requests.jsonl'], input=json.dumps({'session_id': 's', 'prompt': 'private sentinel'}), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('preservation failed', result.stderr)
        self.assertNotIn('private sentinel', result.stderr)


if __name__ == '__main__':
    unittest.main()
