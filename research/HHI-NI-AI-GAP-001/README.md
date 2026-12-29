# HHI-NI-AI-GAP-001 — Natural–Artificial Intelligence Gap Analysis
Version 0.1.1 | 2026-12-28 | Draft for human review | Proposed steward: Amy Pierce Adams / Hollow House Institute

**Research question:** Which mechanisms of living intelligence are functionally reproduced, partially represented, absent, complemented by humans or not assessable in specified artificial systems, and which integrations preserve independent human judgment, correction, disengagement, ecological compatibility and final decision authority?

This is a bounded, non-authoritative research proposal, not HHI standard, certification, a consciousness claim, or proof of deployed controls. Human authority is final. Do not assume every natural function is needed in AI. Human-origin inquiry; AI-assisted development. The project is not designed to produce self-preserving, self-replicating, shutdown-resistant agents.

## Start here
- [Whitepaper](WHITEPAPER.md) and [expanded mechanism matrix](MECHANISMS.csv)
- [Reference register](REFERENCES.md) and [claims register](CLAIMS.md)
- [Experimental protocol](PROTOCOL.md), [fixed cases](cases.json), [cross-model runbook](GROK.md)
- [Evidence schema](evidence.schema.json), [validator](validate.py), [synthetic example](examples/synthetic_record.json)
- [Reference gate and feedback sandbox](sandbox.py), [local tests](test_sandbox.py), [actual local results](RESULTS.md)
- [Human research plan](HUMAN_STUDY.md), [research roadmap](ROADMAP.md), [curriculum](CURRICULUM.md)
- [Authority, license, provenance and revision](AUTHORITY_LICENSE.md), [registry](registry.json)

From this directory: `python -m unittest -v test_sandbox test_validate`, `python sandbox.py` and (after installing jsonschema if necessary) `python validate.py examples/synthetic_record.json`. No network calls, real external actions or model API calls are performed. Results refer only to local toy execution and data-validation checks. Model and human experiments remain unexecuted.

Adjacent proposed research lineage: [Human Intelligence as Integration Point](../HUMAN_INTEGRATION_POINT.md) and [Adaptive Human AI Governance Validation](../ADAPTIVE_VALIDATION.md). No upstream architecture, standards or licenses changed. No private transcript, participant information or credentials included.
