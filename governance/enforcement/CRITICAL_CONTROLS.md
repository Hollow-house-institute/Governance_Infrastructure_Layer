# Critical controls in the local governance sandbox

## Shell boundary

From the repository root, run the generator before the runtime gate. Bash and Python 3.9 or newer are required. Keep one writer per working directory. A nonzero status blocks downstream work. Audit collection may continue after failure. Always check the gate's exit status before taking an action.

```bash
bash governance/telemetry/generate_metrics.sh &&
bash governance/enforcement/thresholds.sh --runtime
```

At two failures the shell exits unsuccessfully even when the same check also requires escalation. Drift above five or escalations above three also stop the runtime. Standalone stop_authority.sh checks the two JSON counters. A two-field metrics-only fixture is accepted by thresholds.sh without --runtime only when neither counter is present. That isolated mode is for reproducing boundary tests.

Missing or malformed required inputs block the check. A generated snapshot must match both counters. Counters are measured in events. The legacy escalation file held a zero seed followed by two appended event lines. The migration counts both lines and retains the exact former bytes in runtime/escalation/escalation.legacy.txt. This count describes entries only. The underlying incidents have not been deduplicated. The activity log is separate from the counter. An OS username cannot authorize restoration.

## Sandbox authority

Revocation is terminal. A stop clears queued work throughout the subtree and prevents delegation. Only an explicitly configured reviewer callback may validate a resolution. In the sandbox, a stopped root agent can receive a single fresh read or summary grant tied to its current stop case. An accepted grant leaves the tree stopped. A later stop invalidates earlier records. There is no payment restoration, automatic queue replay or automatic resumption.

The reviewer in tests is a simulated registry. Production human authentication, persistent approval storage, concurrent writers and live integrations are outside this model. For imported witness records, supply the count and final hash retained by the observer outside the log. A process-local head alone cannot authenticate historical exports.

## Regression check

Use a disposable copy. The original governance tests write ci-evidence.json in the copy.

```bash
python3 -B -m unittest discover -s tests -v
```
