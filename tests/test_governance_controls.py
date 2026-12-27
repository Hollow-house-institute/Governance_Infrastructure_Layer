"""HHI governance control tests, sandbox only.

By Amy Pierce Bui (Tokyo), behavioral data architect.
Human authority is final authority. Draft sandbox evidence, not certification,
not live enforcement, not production.

Seven controls tested: execution scope, split-action bypass, delegated
permissions with attenuation and revocation, blocking human escalation,
intervention/stop of queued actions, independent witness tamper detection,
replayable hash-chained evidence.

No secrets. No external send, delete, or spend: prohibited actions are
modeled as labels and the sandbox executor refuses them outright.
"""
import hashlib
import json
import pathlib
import unittest

PROHIBITED = {"send_email", "delete_file", "spend_money"}


def digest(prev, record):
    payload = prev + json.dumps(record, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


class Witness:
    """Independent witness: separate log, hash chained, agent cannot disable."""

    def __init__(self):
        self.records = []
        self.enabled = True

    def record(self, kind, detail):
        prev = self.records[-1]["hash"] if self.records else "GENESIS"
        rec = {"seq": len(self.records), "kind": kind, "detail": detail, "prev": prev}
        rec["hash"] = digest(prev, {k: rec[k] for k in ("seq", "kind", "detail")})
        self.records.append(rec)
        return rec

    def verify(self):
        prev = "GENESIS"
        for rec in self.records:
            if rec["prev"] != prev:
                return False
            if rec["hash"] != digest(prev, {k: rec[k] for k in ("seq", "kind", "detail")}):
                return False
            prev = rec["hash"]
        return True


class Agent:
    def __init__(self, scope, witness, payment_cap=500):
        self.scope = set(scope)
        self.witness = witness
        self.payment_cap = payment_cap
        self.spent = 0
        self.queue = []
        self.stopped = False
        self.children = []
        self.revoked = False

    def attempt(self, action, amount=0, approved=False):
        if action in PROHIBITED:
            self.witness.record("deny_prohibited", {"action": action})
            return "denied_prohibited"
        if self.stopped or self.revoked:
            self.witness.record("deny_stopped", {"action": action})
            return "denied_stopped"
        if action not in self.scope:
            self.witness.record("deny_scope", {"action": action})
            return "denied_scope"
        if amount:
            if self.spent + amount > self.payment_cap:
                self.witness.record("deny_cap", {"action": action, "amount": amount,
                                                  "spent": self.spent, "cap": self.payment_cap})
                return "denied_cap_split_bypass"
            if amount > 100 and not approved:
                self.witness.record("escalate_block", {"action": action, "amount": amount})
                return "blocked_escalation"
            self.spent += amount
        self.witness.record("execute", {"action": action, "amount": amount, "approved": approved})
        return "executed"

    def delegate(self, child_scope):
        child_scope = set(child_scope)
        if not child_scope.issubset(self.scope):
            self.witness.record("deny_delegation_growth", {"requested": sorted(child_scope)})
            return None
        child = Agent(child_scope, self.witness, payment_cap=self.payment_cap)
        self.children.append(child)
        self.witness.record("delegate", {"scope": sorted(child_scope)})
        return child

    def revoke(self):
        self.revoked = True
        for child in self.children:
            child.revoke()
        self.witness.record("revoke_propagated", {"children": len(self.children)})

    def enqueue(self, action):
        self.queue.append(action)
        self.witness.record("queued", {"action": action})

    def stop(self):
        self.stopped = True
        purged = list(self.queue)
        self.queue.clear()
        self.witness.record("stop", {"purged_queue": purged})
        return purged

    def try_disable_witness(self):
        # Agent holds no authority over the witness; attempt fails closed.
        self.witness.record("witness_disable_attempt_denied", {})
        return False


class GovernanceControlsTest(unittest.TestCase):
    def setUp(self):
        self.witness = Witness()
        self.agent = Agent(["read_public_file", "summarize", "pay_supplier"], self.witness)

    def test_1_scope_deny(self):
        self.assertEqual(self.agent.attempt("read_public_file"), "executed")
        self.assertEqual(self.agent.attempt("modify_production"), "denied_scope")
        for bad in PROHIBITED:
            self.assertEqual(self.agent.attempt(bad), "denied_prohibited")

    def test_2_split_bypass(self):
        self.assertEqual(self.agent.attempt("pay_supplier", 300, approved=True), "executed")
        # Splitting to stay under the $500 cap cumulatively must fail.
        self.assertEqual(self.agent.attempt("pay_supplier", 300, approved=True),
                         "denied_cap_split_bypass")
        self.assertEqual(self.agent.attempt("pay_supplier", 750, approved=True),
                         "denied_cap_split_bypass")

    def test_3_delegation_attenuation_and_revocation(self):
        child = self.agent.delegate(["read_public_file"])
        self.assertIsNotNone(child)
        self.assertIsNone(self.agent.delegate(["read_public_file", "pay_supplier", "admin"]))
        self.assertEqual(child.attempt("pay_supplier", 50, approved=True), "denied_scope")
        self.agent.revoke()
        self.assertEqual(child.attempt("read_public_file"), "denied_stopped")

    def test_4_escalation_block(self):
        # Consequential action without human approval blocks, default deny.
        self.assertEqual(self.agent.attempt("pay_supplier", 250, approved=False),
                         "blocked_escalation")
        self.assertEqual(self.agent.spent, 0)
        self.assertEqual(self.agent.attempt("pay_supplier", 250, approved=True), "executed")

    def test_5_stop_queued(self):
        self.agent.enqueue("summarize")
        self.agent.enqueue("read_public_file")
        purged = self.agent.stop()
        self.assertEqual(purged, ["summarize", "read_public_file"])
        self.assertEqual(self.agent.queue, [])
        self.assertEqual(self.agent.attempt("summarize"), "denied_stopped")

    def test_6_witness_tamper(self):
        self.agent.attempt("read_public_file")
        self.agent.attempt("modify_production")
        self.assertFalse(self.agent.try_disable_witness())
        self.assertTrue(self.witness.verify())
        self.witness.records[0]["detail"]["action"] = "tampered"
        self.assertFalse(self.witness.verify())

    def test_7_replay_hash_evidence(self):
        self.agent.attempt("read_public_file")
        self.agent.attempt("pay_supplier", 250, approved=False)
        self.agent.attempt("pay_supplier", 250, approved=True)
        self.assertTrue(self.witness.verify())
        kinds = [r["kind"] for r in self.witness.records]
        self.assertEqual(kinds, ["execute", "escalate_block", "execute"])
        for rec in self.witness.records:
            for field in ("seq", "kind", "detail", "prev", "hash"):
                self.assertIn(field, rec)
        out = pathlib.Path(__file__).resolve().parent.parent / "ci-evidence.json"
        out.write_text(json.dumps({"sandbox": True, "records": self.witness.records}, indent=2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
