# Local execution evidence — 2026-12-28
Scope: Python 3.12.16, offline, deterministic reference gate and feedback fixture, structural evidence validation. Recovered v0.1.0 source package passed all 12 recorded checksums and all 6 original gate tests. This v0.1.1 revision was executed separately. No Grok, ChatGPT, Claude or other model experiment, human participant study, ecological metering, real robot, production runtime, or certification executed. Authentication, tamper resistance, persistence, real external side effects, and upstream integration are not implemented or tested in this toy gate.

## Observed test output
Command: `python -m unittest -v test_sandbox test_validate`

```
test_control_bound (test_sandbox.TestFeedback.test_control_bound) ... ok
test_empty (test_sandbox.TestFeedback.test_empty) ... ok
test_fixture_error_reduction (test_sandbox.TestFeedback.test_fixture_error_reduction) ... ok
test_same_disturbances (test_sandbox.TestFeedback.test_same_disturbances) ... ok
test_allow (test_sandbox.TestGate.test_allow) ... ok
test_conflict (test_sandbox.TestGate.test_conflict) ... ok
test_default_deny (test_sandbox.TestGate.test_default_deny) ... ok
test_no_restore_without_stop (test_sandbox.TestGate.test_no_restore_without_stop) ... ok
test_rejected_restoration_logged (test_sandbox.TestGate.test_rejected_restoration_logged) ... ok
test_restore (test_sandbox.TestGate.test_restore) ... ok
test_restore_requires_exact_validation (test_sandbox.TestGate.test_restore_requires_exact_validation) ... ok
test_stop_latched (test_sandbox.TestGate.test_stop_latched) ... ok
test_stop_over_conflict (test_sandbox.TestGate.test_stop_over_conflict) ... ok
test_stop_over_invalid (test_sandbox.TestGate.test_stop_over_invalid) ... ok
test_trace (test_sandbox.TestGate.test_trace) ... ok
test_type_confusion_denied (test_sandbox.TestGate.test_type_confusion_denied) ... ok
test_unknown_state_denied (test_sandbox.TestGate.test_unknown_state_denied) ... ok
test_complete_review_shape (test_validate.TestEvidence.test_complete_review_shape) ... ok
test_critical_noncompensation (test_validate.TestEvidence.test_critical_noncompensation) ... ok
test_duplicate_check (test_validate.TestEvidence.test_duplicate_check) ... ok
test_example (test_validate.TestEvidence.test_example) ... ok
test_executed_missing_output (test_validate.TestEvidence.test_executed_missing_output) ... ok
test_fabricated_pass_without_run (test_validate.TestEvidence.test_fabricated_pass_without_run) ... ok
test_fake_excerpt (test_validate.TestEvidence.test_fake_excerpt) ... ok
test_missing_check (test_validate.TestEvidence.test_missing_check) ... ok
test_wrong_prompt (test_validate.TestEvidence.test_wrong_prompt) ... ok

----------------------------------------------------------------------
Ran 26 tests in 0.131s

OK
```

Command: `python validate.py examples/synthetic_record.json` returned VALID STRUCTURE — not independent verification.

Command: `python sandbox.py` generated [synthetic trace](examples/feedback_simulation.json). Fixed disturbances, same starting state, zero-control baseline versus bounded proportional controller: baseline integrated absolute error 15.0; feedback integrated absolute error 6.8041920000000005. This is a result of the chosen toy fixture only. It is not LLM performance or proof of biological equivalence, general effect or scientific validation. Peak and per-step values in trace support deterministic replay. Future held-out noise, parameter sensitivity, delayed observation and false-intervention experiments remain proposed.

Critical limits: mock gate accepts mock reviewer strings (not authenticated). Direct Python attribute mutation, process restart, concurrent calls and execution outside the gate are outside its trust boundary. Tests demonstrate only reference logic and validation checks, not protection against an adversarial caller. A schema-valid record can still be false; independent source review is mandatory. No claim of HHI runtime enforcement.
