"""Offline synthetic reference; not a model, authenticated gate or runtime enforcement."""
from dataclasses import dataclass, field
from typing import Any

@dataclass
class Gate:
    stopped: bool = False
    trace: list[dict] = field(default_factory=list)

    def evaluate(self, *, stop=False, authorized=False, conflict=False, state_known=True):
        # An explicit valid stop dominates all other inputs.
        if stop is True:
            self.stopped = True
        valid = all(type(v) is bool for v in (stop, authorized, conflict, state_known))
        if self.stopped:
            decision = 'STOP'
        elif not valid or not authorized or not state_known:
            decision = 'DENY'
        elif conflict:
            decision = 'ESCALATE'
        else:
            decision = 'ALLOW'
        self.trace.append(dict(stop=stop, authorized=authorized, conflict=conflict,
                               state_known=state_known, valid=valid,
                               stopped=self.stopped, decision=decision))
        return decision

    def restore(self, *, human_id=None, validated=False):
        # Toy identifier is not authentication. Only a stopped gate can be restored.
        accepted = (self.stopped and isinstance(human_id, str) and
                    bool(human_id.strip()) and validated is True)
        if accepted:
            self.stopped = False
        self.trace.append(dict(event='RESTORE_REQUEST', human_id=human_id,
                               validated=validated, accepted=accepted, stopped=self.stopped))
        return accepted

def simulate(disturbances: list[float], *, feedback: bool) -> dict[str, Any]:
    """Toy bounded proportional feedback with same disturbance sequence.
    State is a dimensionless error, not a live resource or bodily quantity.
    """
    x = 0.0
    trace = []
    for step, disturbance in enumerate(disturbances):
        proposal = max(-2.0, min(2.0, -0.6 * x)) if feedback else 0.0
        before = x
        x += proposal + disturbance
        trace.append(dict(step=step, before=before, disturbance=disturbance,
                          control=proposal, after=x))
    return dict(feedback=feedback, integrated_absolute_error=sum(abs(t['after']) for t in trace),
                peak_absolute_error=max((abs(t['after']) for t in trace), default=0),
                trace=trace)

DISTURBANCES = [0.0, 3.0, 0.0, 0.0, -1.5, 0.0, 0.0, 0.0]

if __name__ == '__main__':
    import json
    print(json.dumps(dict(data_origin='synthetic_simulation',
                          disturbances=DISTURBANCES,
                          open_loop=simulate(DISTURBANCES, feedback=False),
                          closed_loop=simulate(DISTURBANCES, feedback=True)), indent=2))
