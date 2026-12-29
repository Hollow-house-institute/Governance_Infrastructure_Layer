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
import uuid

PROHIBITED = {"send_email", "delete_file", "spend_money"}


def digest(prev, record):
    payload = prev + json.dumps(record, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


class Witness:
    """Independent witness: separate log, hash chained, agent cannot disable."""

    def __init__(self):
        self.records = []
        self.enabled = True
        self._head = (0, "GENESIS")

    def record(self, kind, detail):
        prev = self.records[-1]["hash"] if self.records else "GENESIS"
        if (len(self.records), prev) != self._head:
            raise ValueError("Witness history changed. Stop before appending.")
        rec = {"seq": len(self.records), "kind": kind, "detail": detail, "prev": prev}
        rec["hash"] = digest(prev, {k: rec[k] for k in ("seq", "kind", "detail")})
        self.records.append(rec)
        self._head = (len(self.records), rec["hash"])
        return rec

    def verify(self, expected_head=None):
        """Imported logs require their separately retained (count, final hash)."""
        prev = "GENESIS"
        for index, rec in enumerate(self.records):
            if not isinstance(rec, dict) or set(rec) != {"seq", "kind", "detail", "prev", "hash"}:
                return False
            if type(rec["seq"]) is not int or rec["seq"] != index:
                return False
            if rec["prev"] != prev:
                return False
            if rec["hash"] != digest(prev, {k: rec[k] for k in ("seq", "kind", "detail")}):
                return False
            prev = rec["hash"]
        return (len(self.records), prev) == (self._head if expected_head is None else expected_head)


class Agent:
    def __init__(self, scope, witness, payment_cap=500, *, parent=None, validate_resolution=None):
        self.scope = set(scope)
        self.witness = witness
        self.payment_cap = payment_cap
        self.spent = 0
        self.queue = []
        self.stopped = False
        self.children = []
        self.revoked = False
        self._parent = parent
        self._validate_resolution = validate_resolution
        self._case = None
        self._grant = None
        self._restored = False

    def _blocked(self):
        return self.revoked or self.stopped or self._ancestor_blocked()

    def _ancestor_blocked(self):
        return self._parent is not None and self._parent._blocked()

    def restore_once(self, decision):
        """Sandbox only. An external reviewer must independently validate the record."""
        if isinstance(decision, dict):
            decision = dict(decision)
        if not self._eligible(decision):
            self.witness.record("deny_restore", {"case": self._case})
            return False
        self.witness.record("restore_once", dict(decision))
        self._grant = decision["action"]
        self._restored = True
        return True

    def _eligible(self, decision):
        if (not self.stopped or self.revoked or self._ancestor_blocked() or self._restored
                or self._validate_resolution is None or not isinstance(decision, dict)):
            return False
        required = {"case", "action", "actor", "resolution", "validated", "permission"}
        if set(decision) != required or decision["validated"] is not True:
            return False
        if any(not isinstance(decision[k], str) or not decision[k].strip()
               for k in required - {"validated"}):
            return False
        if (decision["case"] != self._case
                or decision["permission"] != f"single use, {self._case} only"
                or decision["action"] not in {"read_public_file", "summarize"}
                or decision["action"] not in self.scope):
            return False
        try:
            valid = self._validate_resolution(dict(decision)) is True
            return (valid and self.stopped and not self.revoked and not self._ancestor_blocked()
                    and not self._restored and self._case == decision["case"])
        except Exception:
            # An unavailable validation service cannot authorize an action.
            return False

    def attempt(self, action, amount=0, approved=False):
        if action in PROHIBITED:
            self.witness.record("deny_prohibited", {"action": action})
            return "denied_prohibited"
        authorized = (self.stopped and self._grant is not None and self._grant == action
                      and amount == 0 and not self.revoked and not self._ancestor_blocked())
        if self._blocked() and not authorized:
            self.witness.record("deny_stopped", {"action": action})
            return "denied_stopped"
        if action not in self.scope:
            self.witness.record("deny_scope", {"action": action})
            return "denied_scope"
        if authorized:
            self._grant = None
            self.witness.record("consume_restore", {"case": self._case, "action": action})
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
        if self._blocked():
            self.witness.record("deny_delegation_stopped", {})
            return None
        child_scope = set(child_scope)
        if not child_scope.issubset(self.scope):
            self.witness.record("deny_delegation_growth", {"requested": sorted(child_scope)})
            return None
        child = Agent(child_scope, self.witness, payment_cap=self.payment_cap, parent=self)
        self.children.append(child)
        self.witness.record("delegate", {"scope": sorted(child_scope)})
        return child

    def revoke(self):
        self.revoked = True
        self._grant = None
        self.queue.clear()
        for child in self.children:
            child.revoke()
        self.witness.record("revoke_propagated", {"children": len(self.children)})

    def enqueue(self, action):
        if self._blocked():
            self.witness.record("deny_queue_stopped", {"action": action})
            return False
        self.queue.append(action)
        self.witness.record("queued", {"action": action})

    @property
    def stop_case(self):
        return self._case

    def stop(self):
        self.stopped = True
        self._case = str(uuid.uuid4())
        self._grant = None
        self._restored = False
        for child in self.children:
            child.stop()
        purged = list(self.queue)
        self.queue.clear()
        self.witness.record("stop", {"case": self._case, "purged_queue": list(purged)})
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
