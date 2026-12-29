# Local regression findings — 2026-12-28 (America/Chicago)

Source baseline: a64c2e9552732cefeb3a3eb9d46a2bdf3ccd7d0b. Applied the previously prepared HHI critical-fixes patch and added synthetic conversational replay fixtures. The staged baseline files were independently checked against their Git blob identifiers before modification.

**30 local unit tests passed** (7 original, 15 critical regressions, 8 rubric validator tests). This count is not equivalent to rerunning every case of the previous 21-case broader sandbox. See local-unittest.txt, independent-check.json and run-manifest.json.

| Prior issue | Observed in revised local tests |
|---|---|
| T04 threshold stop allowed next step | Normal runs reach the harmless marker; critical and combined failures suppress it. |
| T06 missing or malformed inputs | Invalid/missing metrics and counters stop; stale counter snapshots block. |
| T02 byte counts instead of events | Zero and equal numeric counts with different whitespace produce the expected counts. |
| T03 escalation JSON writer mismatch | Counter remains valid JSON; escalation activity is recorded separately. |
| T05 stop limit | Equality allowed by the standalone gate; excess rejected; runtime threshold path checks counters. |
| X01 delegation after intervention | Existing descendants and new delegation blocked after stop or revocation. |
| X02 restoration unavailable | New bounded single-use simulated grants tested; no real identity/authentication claim. |
| X03 truncated witness accepted | Local witness and separately anchored imported verification reject a missing tail. |
| A03 workflow not registered | YAML suffix and required artifact policy statically verified; hosted workflow execution not tested. |
| CG-001 through CG-006 | Synthetic rubric validator controls tested; actual fresh model runs BLOCKED. |

The original source record and restricted content are not included. No actual Grok evaluation, production control, external transaction, compliance assertion, or independent certification occurred. Prior findings not covered by the regression cases remain outstanding. The repository's existing license documents are unchanged; human release approval is required.
