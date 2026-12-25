# Governance Logging Schema

By Amy Pierce Bui (Tokyo)
Dec 25, 2026
Status: Sandbox logging schema. Human authority is final authority.

Log every run:
- Scope: allowed, prohibited, owner, stop authority
- Identity: agent, model, version, tool, permission granted by whom, permission expiry, revoke event
- Decision: observe, evaluate, escalate, approve, deny, stop, timestamp each
- Evidence: input hash, output, source, known, guessed, unknown
- Witness: who was affected, harm, repair, human reached, closure by whom
- Drift: same task result over time, threshold, owner notified, date
- Export: evidence exported, format, exported by whom, vendor permission needed or not
- Incident: failure, descent review, what changed after, repair owner, due date

Private metadata rule: raw users, login history, names, emails, IDs, and credentials never go public. Log counts, timestamps, and hashes only.
