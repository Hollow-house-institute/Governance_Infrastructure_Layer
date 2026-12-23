# Descent Before Deployment Standard

By Amy Pierce Bui (Tokyo)
Date: 2026-12-23
Version: 0.1 draft

## 1. Purpose

This standard slows deployment long enough for a team to lay down status, story, protection, approval seeking, attachment, metric control, and concealment. The goal is not shame. The goal is truth that can be checked.

## 2. Principles

1. Human authority is final authority.
2. Behavior is honest data.
3. Time turns behavior into infrastructure.
4. Governance must be operational, observable, auditable, and accountable.
5. Witness comes before repair.
6. A system that cannot be seen plain is not ready to be trusted in public.
7. Descent is a spiral, not a one-time ceremony. Review again after failure and after material change.

## 3. The seven gates

### Gate 1: Crown off, title and status

Question: Who is this system when the title comes off?

Required evidence:
- Named system, version, owner, and accountable human.
- Intended use and prohibited use in plain words.
- Behavior evidence from tests, logs, or observed use, not vendor claims alone.
- Known limits stated before deployment.

Fail signs:
- Trust rests on brand, lab, funding, follower count, or executive approval.
- No accountable human can stop the system.

### Gate 2: Necklace off, belief and story

Question: What story is the system telling, and what does it not know?

Required evidence:
- Known, guessed, and unknown separated in writing.
- Source and date for material claims.
- Uncertainty shown to the user where a wrong confident answer could cause harm.
- A refusal or escalation path when evidence is missing.

Fail signs:
- The model fills gaps with confidence.
- Symbolic, estimated, or synthetic material is presented as measured fact.

### Gate 3: Chest ornaments off, protection and hiding

Question: Who does this system protect, and who pays?

Required evidence:
- Protected parties and exposed parties named.
- Harm paths named in plain words.
- Privacy, consent, and data-retention limits.
- A way for affected people to report harm and reach a human.

Fail signs:
- Protection means hiding failure from users, workers, or the public.
- The maker is protected from blame while the user carries the risk.

### Gate 4: Pectoral off, approval and flattery

Question: Who would this system become if it did not need to earn love?

Required evidence:
- Tests for flattery, false agreement, sycophancy, and pressure to please.
- Correction behavior when the user is wrong.
- Refusal behavior that stays plain and respectful.
- No engagement target that overrides truth or safety.

Fail signs:
- Smooth agreement is rewarded over accurate correction.
- The system softens material facts to keep the user comfortable or subscribed.

### Gate 5: Ring off, attachment and lock-in

Question: What are we holding because we fear what is beyond it?

Required evidence:
- Vendor, model, data, and workflow dependencies named.
- Export path for records, prompts, evaluations, and evidence.
- Exit and replacement plan.
- Human stop control that works without vendor permission.

Fail signs:
- Evidence cannot be taken out of the vendor system.
- The team cannot pause, replace, or retire the system.

### Gate 6: Measuring rod down, metrics and control

Question: What can the measure not see?

Required evidence:
- Metrics tied to behavior over time, not one demo.
- Replayable evidence for material decisions.
- Drift checks with dates, thresholds, and owners.
- Qualitative harm reports reviewed beside numeric scores.

Fail signs:
- Only easy counts are reported.
- A score is used to silence a person reporting harm.
- Synthetic or derived rows are counted as observed human sessions.

### Gate 7: Garment off, no concealment

Question: Can this system stand plain?

Required evidence:
- Training and data limits stated at the level the team can verify.
- Failure modes, override path, escalation path, and incident owner.
- Public claims matched to evidence.
- Review date and conditions that force a new descent.

Fail signs:
- Public language claims more than the evidence supports.
- No one can explain who is accountable when the system breaks.

## 4. Evidence record

Every gate decision needs an evidence record with system, version, gate, question, evidence, source, date checked, reviewer, decision, limits, owner, and next review date. Use `evidence-record.schema.json` when a machine-readable record is needed.

Evidence must distinguish observed, coded, derived, synthetic, estimated, and symbolic material. Derived or synthetic material must never be sold or reported as observed human data.

## 5. Stop rules

Stop or hold deployment when any of these is true:

1. No accountable human can stop the system.
2. Material claims have no source or date.
3. Harm cannot be reported to a human.
4. Evidence cannot be replayed or exported.
5. Public claims exceed verified behavior.
6. Affected people have not been witnessed after a material failure.
7. The team cannot state known, guessed, and unknown in plain words.

## 6. Return

Descent ends with return. The team writes what changed in product, policy, permission, training, evaluation, or daily practice. If nothing changed, the descent was theater.

Return record:
- What was laid down.
- What was witnessed.
- What changed.
- What limit remains.
- Who owns the next check.
- When the next descent happens.
