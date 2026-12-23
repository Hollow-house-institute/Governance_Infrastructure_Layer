# Descent Before Deployment

By Amy Pierce Bui (Tokyo)
Date: 2026-12-23
Status: Draft standard for review. Not a certification, audit result, or claim of live enforcement.

Descent Before Deployment is a Hollow House Institute governance frame for AI systems. It uses Inanna's descent through seven gates as a modern symbolic structure. The gates are from the ancient Sumerian story. The governance meanings in this folder are a contemporary HHI interpretation, not a historical claim about the myth.

## Rule

Ascension is seeing it. Descent is feeling it. Governance is what you change when you come back up.

Human authority is final authority. Governance must be operational, observable, auditable, and accountable. Time turns behavior into infrastructure, so behavior must leave replayable evidence.

## When to use it

1. Before an AI system, agent, model feature, or automated workflow is deployed.
2. After a real failure, harm report, drift event, or near miss.
3. Before a major model, vendor, data, policy, or permission change.
4. On a regular review cycle for systems that keep running.

## Files

- `STANDARD.md` defines the seven gates, evidence, decisions, and stop rules.
- `AUDIT_SHEET.md` is the one-review worksheet.
- `INCIDENT_DESCENT_REVIEW.md` is the after-failure review.
- `WITNESS_BEFORE_REPAIR.md` defines how harm is recorded and heard before repair claims are made.
- `evidence-record.schema.json` defines a machine-readable evidence record.
- `gate-checklist.csv` is a simple tracker for gate status and evidence links.

## Decision outcomes

- `pass`: evidence supports deployment or continued operation within stated limits.
- `pass_with_limits`: deployment may proceed only inside named limits, with named owner and review date.
- `hold`: do not deploy or expand until named evidence or repair exists.
- `stop`: stop the system or feature because authority, safety, accountability, or evidence is missing.

No gate may be passed by title, brand, intention, or confidence alone.
