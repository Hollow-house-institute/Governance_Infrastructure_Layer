import json, os
log="runtime/logs/governance_events.jsonl"
events=[json.loads(x) for x in open(log)] if os.path.exists(log) else []
score=max(0,100-(sum(1 for e in events if e.get("outcome") in ["failure","blocked"])*5))
print(json.dumps({"longitudinal_governance_score":score,"behavioral_drift_events":sum(1 for e in events if e.get("behavioral_drift_score")),"intervention_events":sum(1 for e in events if e.get("intervention_status")),"escalation_events":sum(1 for e in events if e.get("escalation_level"))}))
