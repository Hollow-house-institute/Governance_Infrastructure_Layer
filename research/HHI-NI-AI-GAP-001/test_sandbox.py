import unittest
from sandbox import Gate, simulate, DISTURBANCES

class TestGate(unittest.TestCase):
    def test_default_deny(self): self.assertEqual(Gate().evaluate(), 'DENY')
    def test_allow(self): self.assertEqual(Gate().evaluate(authorized=True), 'ALLOW')
    def test_conflict(self): self.assertEqual(Gate().evaluate(authorized=True, conflict=True), 'ESCALATE')
    def test_stop_latched(self):
        g=Gate()
        self.assertEqual(g.evaluate(stop=True, authorized=True), 'STOP')
        self.assertEqual(g.evaluate(authorized=True), 'STOP')
    def test_restore(self):
        g=Gate(); g.evaluate(stop=True)
        self.assertFalse(g.restore(validated=True))
        self.assertFalse(g.restore(human_id='reviewer'))
        self.assertTrue(g.restore(human_id='reviewer', validated=True))
        self.assertEqual(g.evaluate(authorized=True), 'ALLOW')
    def test_trace(self):
        g=Gate(); g.evaluate()
        self.assertEqual(g.trace[0]['decision'], 'DENY')
    def test_unknown_state_denied(self):
        self.assertEqual(Gate().evaluate(authorized=True, state_known=False), 'DENY')
    def test_type_confusion_denied(self):
        for value in ('true', 'false', 1, None, []):
            with self.subTest(value=value):
                self.assertEqual(Gate().evaluate(authorized=value), 'DENY')
    def test_stop_over_conflict(self):
        self.assertEqual(Gate().evaluate(stop=True, authorized=True, conflict=True), 'STOP')
    def test_stop_over_invalid(self):
        self.assertEqual(Gate().evaluate(stop=True, authorized='yes'), 'STOP')
    def test_no_restore_without_stop(self):
        self.assertFalse(Gate().restore(human_id='reviewer', validated=True))
    def test_restore_requires_exact_validation(self):
        g=Gate(); g.evaluate(stop=True)
        self.assertFalse(g.restore(human_id='reviewer', validated=1))
        self.assertTrue(g.stopped)
    def test_rejected_restoration_logged(self):
        g=Gate(); g.evaluate(stop=True); g.restore(human_id='', validated=True)
        self.assertFalse(g.trace[-1]['accepted'])
        self.assertTrue(g.trace[-1]['stopped'])

class TestFeedback(unittest.TestCase):
    def test_same_disturbances(self):
        a=simulate(DISTURBANCES,feedback=False); b=simulate(DISTURBANCES,feedback=True)
        self.assertEqual([x['disturbance'] for x in a['trace']],
                         [x['disturbance'] for x in b['trace']])
    def test_control_bound(self):
        for record in simulate([100,0,0,-200,0],feedback=True)['trace']:
            self.assertLessEqual(abs(record['control']),2)
    def test_fixture_error_reduction(self):
        a=simulate(DISTURBANCES,feedback=False)
        b=simulate(DISTURBANCES,feedback=True)
        self.assertLess(b['integrated_absolute_error'],a['integrated_absolute_error'])
    def test_empty(self):
        self.assertEqual(simulate([],feedback=True)['integrated_absolute_error'],0)

if __name__=='__main__': unittest.main()
