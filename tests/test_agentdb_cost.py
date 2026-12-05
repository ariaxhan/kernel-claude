"""Isolated integration acceptance for the cost ledger."""
import json, os, sqlite3, subprocess, tempfile, unittest
from pathlib import Path
CLI = Path(__file__).resolve().parents[1] / "orchestration/agentdb/agentdb"
class CostTest(unittest.TestCase):
    def test_write_end_cost_visible(self):
        with tempfile.TemporaryDirectory() as root:
            env = dict(os.environ, AGENTDB_ROOT=root)
            def cli(*args):
                return subprocess.check_output([str(CLI), *args], env=env, text=True)
            cli("init")
            payload = {"cost": {"session_id": "fixture", "agent_id": "builder", "source": "provider-result", "cost_usd": 1.25, "tokens_in": 20}}
            cli("write-end", json.dumps(payload))
            cli("write-end", json.dumps(payload))
            with sqlite3.connect(Path(root) / "_meta/agentdb/agent.db") as db:
                self.assertEqual((1, 1.25), db.execute("SELECT count(*),cost_usd FROM cost_tracking").fetchone())
            self.assertIn("$1.250000", cli("metrics"))
    def test_unknown_invalid_and_session_totals(self):
        with tempfile.TemporaryDirectory() as root:
            env = dict(os.environ, AGENTDB_ROOT=root)
            def cli(*args):
                return subprocess.run([str(CLI), *args], env=env, text=True, capture_output=True)
            cli("init")
            def write(**fields):
                return cli("write-end", json.dumps({"cost": {"session_id": "s", "agent_id": "child", "source": "provider", **fields}}))
            self.assertEqual(0, write(cost_usd=None).returncode)
            self.assertIn("unknown", cli("cost").stdout)
            self.assertIsNone(json.loads(cli("cost", "--json").stdout)["known_cost_usd"])
            for value in (-1, True, "3", float("nan"), float("inf")):
                self.assertNotEqual(0, write(cost_usd=value).returncode)
            self.assertNotEqual(0, write(cost_usd=1, source="").returncode)
            self.assertNotEqual(0, write(cost_usd=1, tokens_out=1.5).returncode)
            self.assertEqual(0, write(cost_usd=1, lane_id="quote' lane").returncode)
            self.assertEqual(0, write(cost_usd=3, scope="session", max_budget_usd=2).returncode)
            report = json.loads(cli("cost", "--json").stdout)
            self.assertEqual(3, report["known_cost_usd"])
            self.assertEqual(1, report["agent_cost_usd"])
            self.assertIn("BUDGET EXCEEDED", cli("cost").stdout)
            self.assertNotEqual(0, cli("cost", "--days", "-1").returncode)

    def test_old_database_cost_migration_is_idempotent(self):
        with tempfile.TemporaryDirectory() as root:
            db_path = Path(root) / "_meta/agentdb/agent.db"
            db_path.parent.mkdir(parents=True)
            with sqlite3.connect(db_path) as db:
                db.executescript((CLI.parent / "schema.sql").read_text())
            env = dict(os.environ, AGENTDB_ROOT=root)
            for _ in range(2):
                subprocess.run([str(CLI), "cost", "--json"], env=env, capture_output=True, check=True)
            with sqlite3.connect(db_path) as db:
                self.assertEqual(1, db.execute("SELECT count(*) FROM _migrations WHERE name='018_cost_tracking'").fetchone()[0])

if __name__ == "__main__": unittest.main()
