# AI Risk Assessment, Clause 6.1.2 and 6.1.3

By Amy Pierce Bui (Tokyo), behavioral data architect
Date: December 27, 2026
Status: ISO/IEC 42001 readiness draft. Not certified. Not a compliance claim. Human authority is final authority. Sandbox evidence only where linked.

Method draft: identify risk, affected party, likelihood, impact, existing control, treatment, residual risk, owner, review trigger. Score 1 low to 5 high. Reassess after material change, incident, or failed test.

| Risk | Who is harmed | L | I | Treatment | Residual |
|---|---|---:|---:|---|---|
| Agent acts outside scope, including split-action bypass | Account holder, third parties | 3 | 5 | Scope gateway, cap tests, denial log | Medium, sandbox only |
| Delegation grows authority across sub-agents | Owner, affected people | 3 | 5 | Attenuation, expiry, revocation propagation tests | Medium |
| Human approval rubber-stamped or bypassed | Affected people | 3 | 4 | Blocking gate, default deny, approval tied to action | Medium |
| Stop command misses queued or delegated work | Owner, third parties | 2 | 5 | Queue purge, credential revoke, stop test | Medium |
| Agent alters or disables its own witness log | Reviewers, affected people | 2 | 5 | Independent witness, separate credentials, tamper test | Medium |
| Evidence cannot reconstruct what happened | Everyone relying on record | 3 | 4 | Hash-chained replay records, retention gap open | Medium |
| Passive sensing infers health, identity, behavior without consent | Occupants | 3 | 5 | Precautionary inference control, consent architecture, threat model | High outside HHI control |
| Public claim drift, badge implies certification | Readers, buyers, Tokyo | 4 | 3 | Readiness wording, canonical status, claim checks | Low after badge fix |
| Dependency erodes human agency and skill | Users | 3 | 4 | Agency-preservation experiments proposed, not yet run | High, unmeasured |
| Supplier model or platform changes behavior silently | Owner, users | 4 | 4 | Version pinning where possible, retest triggers, supplier register gap | Medium |

Risk treatment feeds the Statement of Applicability. No risk is accepted as closed on narrative alone. Evidence or it stays open.

Gap: scoring is draft judgment, no signed risk acceptance, no risk register review record yet.
