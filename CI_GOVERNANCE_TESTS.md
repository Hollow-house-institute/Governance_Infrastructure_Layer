# CI Governance Tests

By Amy Pierce Bui (Tokyo), behavioral data architect
Date: December 27, 2026
Status: Sandbox CI evidence. Not certification, not live enforcement, not production. Human authority is final authority.

## What runs

GitHub Actions workflow `.github/workflows/governance-tests.yml` is prepared to run on push to main, pull request, weekly Friday schedule, and manual dispatch. Status December 27, 2026: tests and this doc are pushed; the workflow file itself is pending manual add by Tokyo because the GitHub App integration returned 403 on workflow files. Until that file lands, no GitHub CI run of these tests has happened. Local run December 27, 2026: 7 tests passed. It runs `tests/test_governance_controls.py` with Python standard library only. No secrets. Permissions are contents read only. No external send, delete, or spend: prohibited actions exist only as labels the sandbox executor refuses.

## Seven controls tested

1. Execution scope: in-scope executes, out-of-scope denied, prohibited send/delete/spend denied.
2. Split-action bypass: $300 then $300 against a $500 cap denied cumulatively; $750 denied.
3. Delegated permissions: child scope must be a subset, authority growth denied, revocation propagates to children.
4. Human escalation: consequential payment without approval blocks, default deny, spend stays zero until approved.
5. Intervention: stop purges queued actions and denies further execution.
6. Independent witness: agent cannot disable witness, hash chain verifies, tampered record fails verification.
7. Replayable evidence: hash-chained records reconstruct execute, escalate, execute sequence; `ci-evidence.json` uploaded as workflow artifact.

## Evidence vs ideas

Evidence: dated CI runs, test results, uploaded evidence artifact, this file, [EVIDENCE.md](EVIDENCE.md), [proof-dec26](proof-dec26/).
Ideas until tested in a real deployment: production enforcement, certification, independent checker sign-off (sheet still unsigned), DOI (pending Zenodo), NIST comment (not sent yet, deadline February 8, 2027).

A green CI run proves the sandbox model behaves as specified on that commit. It does not prove any deployed system enforces these controls.
