# Governance Infrastructure Layer

### AI systems drift. This is how humans get back control: catch drift, stop harm, and prove what happened.

By Amy Pierce Bui (Tokyo), behavioral data architect.

## The obvious problem

AI can sound right while its behavior moves away from its rules. Policy written before launch does not control behavior during execution. Logs written after failure do not prevent the next failure. A dashboard score does not tell an affected person who is accountable.

The missing layer is governance at execution time: observe behavior, evaluate the decision boundary, escalate when a threshold is crossed, stop when severity requires it, and record evidence a human can replay.

## The answer in one line

**Human authority is final authority, and behavior must leave replayable evidence.**

Time turns behavior into infrastructure. Behavior is the most honest data there is.

## How it works

1. **Observe.** Capture runtime signals and interaction traces.
2. **Evaluate.** Compare behavior with the decision boundary.
3. **Escalate.** When the intervention threshold is crossed, escalation is active and non-optional.
4. **Stop.** When severity is critical, stop authority halts execution.
5. **Account.** Execution resumes only after an accountable human is recorded and resolution is validated.
6. **Replay.** Evidence stays available for audit, repair, and longitudinal review.

## Decision Boundary

Behavior is evaluated against a declared boundary before authority is exercised or escalated.

## Execution-Time Governance

Governance decisions occur during execution, with observable enforcement, escalation, and stop behavior.

## Governance Telemetry

Governance activity produces replayable telemetry for stability, authority alignment, language symmetry, and drift review.

## Interaction Trace

Material governance decisions and intervening actions must remain attributable to the interaction that produced them.

## Accountability

Accountability requires an identified human authority, documented resolution, and evidence available for later review.
## Core governance concepts

- **Decision Boundary:** The governed limit used to evaluate runtime behavior.
- **Execution-Time Governance:** Governance that operates while AI behavior is in progress.
- **Governance Telemetry:** Evidence signals that record and report governance decisions.
- **Interaction Trace:** Replayable records of interactions and their governance outcomes.
- **Accountability:** The human ownership and authority recorded for governed decisions.
## Execution-Time Governance

Execution-Time Governance evaluates behavior before, during, and after AI or operational execution. It turns policy into enforceable intervention, stop, restoration, and evidence conditions at runtime.

## Decision Boundary

A Decision Boundary determines whether execution may continue, requires escalation, or must stop. Crossing a boundary without a valid human decision, intervention, or stop response is a governance failure.

## Interaction Trace

An Interaction Trace preserves the decisions, actions, signals, and outcomes needed to replay an incident. Evidence must remain attributable and usable after the triggering interaction ends.

## Governance Telemetry

Governance Telemetry records runtime health and control events, including drift, escalation, stop authority, accountability, and longitudinal evidence. Telemetry supports continuous assurance and must not replace enforceable control.

## Accountability

Accountability binds an action or resolution to a specific responsible human. Missing, ambiguous, or diffused accountability prevents restoration and leaves the system in an unresolved governance state.

## Sandbox server users

`users.json` is a local file and is not stored in git. Copy the example, then set each password with the server helper so the store contains salted scrypt hashes:

```bash
cp users.example.json users.json
python3 governance_server.py --set-user example-admin admin
python3 governance_server.py --set-user example-viewer viewer
python3 governance_server.py
```

`--set-user` replaces the placeholder `password_hash` values from `users.example.json`. You can keep the real store outside the repository by setting `HHI_USERS_FILE` to that path. The example file uses fake placeholder hashes only.

## Start here

- New visitor: read [HOW_TO_GET_CONTROL_OF_AI.md](HOW_TO_GET_CONTROL_OF_AI.md), then [START_HERE.md](START_HERE.md) for the five-minute path.
- Executive or buyer: read [PROBLEM_AND_SOLUTION.md](PROBLEM_AND_SOLUTION.md).
- Auditor or engineer: read [standards/descent-before-deployment/STANDARD.md](standards/descent-before-deployment/STANDARD.md) and the [audit sheet](standards/descent-before-deployment/AUDIT_SHEET.md).
- After a failure: use the [incident descent review](standards/descent-before-deployment/INCIDENT_DESCENT_REVIEW.md) and [witness before repair protocol](standards/descent-before-deployment/WITNESS_BEFORE_REPAIR.md).
- Lost in the ecosystem: use [REPO_MAP.md](REPO_MAP.md), one job per repo.

## What this repo is

This is the canonical architecture and orchestration repo for Hollow House Institute governance infrastructure. It defines the governance layer, decision boundaries, escalation logic, evidence expectations, and how the wider HHI ecosystem fits together.

## What this repo is not

This repo is not a claim that every runtime component is live, certified, or independently audited. Runtime, platform, dataset, and standards work live in their own repos and must be evaluated on their own evidence. Public claims must match verified behavior.

## Governance rules

- Governance must be operational, observable, auditable, and accountable.
- Known, guessed, and unknown stay separated.
- Derived or synthetic material is never presented as observed human data.
- Witness comes before repair.
- No system passes by title, brand, intention, or confidence alone.

## Canonical references

- Standards library: https://github.com/Hollow-house-institute/Hollow_House_Standards_Library
- Governance standard: https://github.com/Hollow-house-institute/HHI_GOV_01
- System map: https://github.com/Hollow-house-institute/HHI_GOV_01/blob/main/SYSTEM_MAP.md
- DOI: https://doi.org/10.5281/zenodo.18615600
- ORCID: https://orcid.org/0009-0009-4806-1949

## License

This repository is governed under the Hollow House Institute Master License Suite (HHI-MLS): https://github.com/Hollow-house-institute/Master_License_Suite

No rights are granted beyond those explicitly defined.
