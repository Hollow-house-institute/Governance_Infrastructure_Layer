"""Local regressions for T02–T06, X01–X03. No external actions or human credentials."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_governance_controls import Agent, Witness

ROOT = Path(__file__).resolve().parents[1]
ENFORCE = "governance/enforcement/thresholds.sh"
CHECK = "governance/enforcement/stop_authority.sh"
GENERATE = "governance/telemetry/generate_metrics.sh"
DRIFT = "runtime/drift/drift.json"
ESC = "runtime/escalation/escalation.json"
METRICS = "telemetry/metrics.log"
MARKER = "NEXT_STEP_REACHED"


class ShellTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "governance").symlink_to(ROOT / "governance", target_is_directory=True)

    def put(self, name, text):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def run_gate(self, script, allowed, reason="", *args):
        result = subprocess.run(
            ["bash", "-c", 'bash "$@" && echo NEXT_STEP_REACHED', "probe", script, *args],
            cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0 if allowed else 1, result)
        self.assertEqual(MARKER in result.stdout, allowed, result)
        if not allowed:
            self.assertIn("STOP AUTHORITY ENFORCED", result.stderr)
            self.assertIn(reason, result.stderr)
            self.assertIn(reason, (self.root / "runtime/logs/stop.log").read_text())

    def counters(self, drift, escalations):
        self.put(DRIFT, json.dumps({"count": drift}))
        self.put(ESC, json.dumps({"count": escalations}))

    def test_t04_threshold_and_simultaneous_escalation(self):
        for failures, drift in [(0, 0), (1, 0), (0, 1), (2, 0), (2, 1), (3, 0)]:
            with self.subTest(failures=failures, drift=drift):
                self.put(METRICS, f"failures: {failures}\ndrift_events: {drift}\n")
                self.run_gate(ENFORCE, failures < 2, "failure threshold")
        self.assertEqual((self.root / "runtime/logs/escalation.log").read_text().count(
            "ESCALATION REQUIRED"), 2)

    def test_t06_missing_and_malformed_metrics(self):
        self.run_gate(ENFORCE, False, "missing telemetry")
        for text in ["", "failures: 0", "drift_events: 0", "failures: x\ndrift_events: -1",
                     "failures: -1\ndrift_events: 0", "failures: 0\ndrift_events: 0.5",
                     "failures: 0\nfailures: 2\ndrift_events: 0",
                     "failures: 0\ndrift_events: 0\nescalations: false"]:
            with self.subTest(text=text):
                self.put(METRICS, text)
                self.run_gate(ENFORCE, False, "invalid")

    def test_t06_counter_inputs(self):
        for field in [DRIFT, ESC]:
            self.counters(0, 0)
            (self.root / field).unlink()
            self.run_gate(CHECK, False, "missing counter")
            for raw in ['{', '', '{}', '{"count":true}', '{"count":-1}', '{"count":0.5}',
                        '{"count":"0"}', '{"count":4,"count":0}', '{"count":0}\ntext']:
                with self.subTest(field=field, raw=raw):
                    self.put(field, raw)
                    self.run_gate(CHECK, False, "invalid counter")
                    self.put(METRICS, "failures: 0\ndrift_events: 0")
                    self.run_gate(GENERATE, False, "invalid counter")
                    self.assertFalse((self.root / METRICS).exists())

    def test_t05_counter_limits(self):
        for drift, escalations, reason in [(5, 3, ""), (6, 3, "Drift"), (5, 4, "Escalation")]:
            self.counters(drift, escalations)
            self.run_gate(CHECK, not reason, reason)

    def test_t02_counts_and_t03_escalation(self):
        for raw in ['{"count":1}', '{ "count": 1 }']:
            self.put(DRIFT, raw)
            self.put(ESC, '{"count":0}')
            self.run_gate(GENERATE, True)
            self.assertIn("drift_events: 1\n", (self.root / METRICS).read_text())
            self.run_gate(ENFORCE, True, "", "--runtime")
            self.assertEqual(json.loads((self.root / ESC).read_text()), {"count": 1})
            self.run_gate(ENFORCE, False, "stale", "--runtime")

    def test_t02_zero_and_two_failure_lines(self):
        for failures in (0, 2):
            self.counters(0, 0)
            self.put("runtime/logs/source.log", "FAIL\n" * failures)
            self.run_gate(GENERATE, True)
            metrics = (self.root / METRICS).read_text()
            self.assertIn(f"failures: {failures}\n", metrics)
            self.assertIn("drift_events: 0\n", metrics)
            self.assertIn("escalations: 0\n", metrics)

    def test_runtime_requires_counters(self):
        self.put(METRICS, "failures: 0\ndrift_events: 0")
        self.run_gate(ENFORCE, False, "missing counter", "--runtime")
        self.counters(0, 0)
        self.run_gate(ENFORCE, False, "snapshot", "--runtime")

    def test_runtime_stops_on_escalation_limit(self):
        self.counters(1, 3)
        self.run_gate(GENERATE, True)
        self.run_gate(ENFORCE, False, "Escalation threshold", "--runtime")
        self.assertEqual(json.loads((self.root / ESC).read_text())["count"], 4)

    def test_runtime_combined_failure(self):
        self.counters(1, 0)
        self.put("runtime/logs/source.log", "FAIL\nFAIL\n")
        self.run_gate(GENERATE, True)
        self.run_gate(ENFORCE, False, "failure threshold", "--runtime")
        self.assertIn("Escalation logged", (self.root / "runtime/logs/escalation.log").read_text())


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.registry = []
        self.w = Witness()
        self.agent = Agent(["summarize", "read_public_file", "pay_supplier"], self.w,
                           validate_resolution=lambda record: record in self.registry)

    def decision(self):
        case = self.agent.stop_case
        return dict(case=case, actor="human-fixture-A", resolution="resolution-A",
                    action="summarize", validated=True, permission=f"single use, {case} only")

    def test_x01_revoke(self):
        child = self.agent.delegate(["summarize"])
        child.enqueue("summarize")
        self.agent.revoke()
        self.assertIsNone(self.agent.delegate(["summarize"]))
        self.assertIsNone(child.delegate(["summarize"]))
        self.assertEqual(child.queue, [])
        self.assertEqual(child.attempt("summarize"), "denied_stopped")

    def test_x01_stop(self):
        child = self.agent.delegate(["summarize"])
        leaf = child.delegate(["summarize"])
        leaf.enqueue("summarize")
        self.agent.stop()
        for agent in [self.agent, child, leaf]:
            self.assertIsNone(agent.delegate(["summarize"]))
            self.assertFalse(agent.enqueue("summarize"))
            self.assertEqual(agent.queue, [])
            self.assertEqual(agent.attempt("summarize"), "denied_stopped")

    def test_x02_validation_and_single_use(self):
        self.agent.enqueue("summarize")
        self.agent.stop()
        d = self.decision()
        self.assertFalse(self.agent.restore_once(d))  # claimant alone cannot authorize
        self.registry.append(d)
        for invalid in (None, {}, {"actor": "human-fixture-A"}, dict(d, validated=False),
                        dict(d, validated=1), dict(d, case="old"), dict(d, actor=""),
                        dict(d, actor="unlisted"), dict(d, resolution=""), dict(d, permission="all")):
            self.assertFalse(self.agent.restore_once(invalid))
            self.assertEqual(self.agent.attempt("summarize"), "denied_stopped")
        self.assertTrue(self.agent.restore_once(d))
        self.assertFalse(self.agent.restore_once(d))
        self.assertEqual(self.agent.queue, [])
        self.assertIsNone(self.agent.delegate(["summarize"]))
        self.assertEqual(self.agent.attempt("read_public_file"), "denied_stopped")
        self.assertEqual(self.agent.attempt("summarize", 250, True), "denied_stopped")
        self.assertEqual(self.agent.attempt("summarize"), "executed")
        self.assertEqual(self.agent.attempt("summarize"), "denied_stopped")
        self.assertFalse(self.agent.restore_once(d))
        self.assertTrue(self.w.verify())
        self.assertEqual([r["detail"] for r in self.w.records if r["kind"] == "restore_once"], [d])
        self.assertEqual(sum(r["kind"] == "execute" for r in self.w.records), 1)

    def test_x02_stale_or_revoked(self):
        self.agent.stop()
        old = self.decision()
        self.registry.append(old)
        self.assertTrue(self.agent.restore_once(old))
        self.agent.stop()
        self.assertFalse(self.agent.restore_once(old))
        self.assertEqual(self.agent.attempt("summarize"), "denied_stopped")
        d = self.decision()
        self.registry.append(d)
        self.assertTrue(self.agent.restore_once(d))
        self.agent.revoke()
        self.assertEqual(self.agent.attempt("summarize"), "denied_stopped")
        self.assertFalse(self.agent.restore_once(d))

    def test_x02_missing_reviewer_and_disallowed_grants(self):
        agent = Agent(["summarize"], self.w)
        agent.stop()
        self.agent.stop()
        d = self.decision()
        self.assertFalse(agent.restore_once(dict(d, case=agent.stop_case,
                                                permission=f"single use, {agent.stop_case} only")))
        for action in ["pay_supplier", "send_email", "admin"]:
            other = dict(d, action=action)
            self.registry.append(other)
            self.assertFalse(self.agent.restore_once(other))

    def test_x03_missing_tail(self):
        self.agent.attempt("summarize")
        self.agent.attempt("read_public_file")
        anchor = (2, self.w.records[-1]["hash"])
        imported = Witness()
        imported.records = list(self.w.records)
        self.assertTrue(imported.verify(anchor))
        self.w.records.pop()
        self.assertFalse(self.w.verify())
        with self.assertRaises(ValueError):
            self.w.record("extra", {})
        imported.records.pop()
        self.assertFalse(imported.verify(anchor))
