# Practical review report

## Current outcome

- State: `in-progress | converged-practical | paused-limit | paused-decision | paused-blocked | review-only-complete`.
- Scope and behavior contract:
- Base, HEAD, reviewed paths and candidate fingerprint:
- Reviewers: actual model identifiers and roles.
- Authority: fixes / commits / push; prohibited live operations.
- Limits used: fix batches `0/10`; current-snapshot joint rounds `0/3`;
  current-batch validation attempts `0/3`; consecutive clear rounds `0/2`.
- Unresolved practical issues:
- Known limitations and material residual risks:
- Validation and commit/push state:

Do not claim convergence while practical fixes, unreviewed fixes or decisions
remain. A clean discovery round means no new roots; it is not itself proof
that existing practical work is finished.

## Root ledger

| ID | Root / violated invariant | Severity / provenance | Disposition | Evidence / opposing control | Practical next action or limitation |
| --- | --- | --- | --- | --- | --- |

Keep existing IDs. Record the full evidence and remedy assessment once per root:

### ID - concise mechanism

- Snapshot and source locations:
- Bounded reproduction; expected versus actual downstream effect:
- Opposing control and reachability qualification:
- Fixability: bounded practical remedy / limitation / needs decision.
- Proposed correction and why it addresses the mechanism:
- Historical regression hazards and required controls:
- Remaining limitation or decision; what could change the disposition:
- Implemented checks and result, if fixed:

Suggestions are unimplemented/unvalidated until a batch actually implements
and checks them. Do not label a proposed correction regression-free.

## Snapshot and round log

| Snapshot | Round | Reviewer A | Reviewer B | New root IDs / reopenings | Clear streak | Decision |
| --- | --- | --- | --- | --- | --- | --- |

Report edits, commits, corroboration and wording variants are not new snapshots
or new roots. Reset clear streak on source changes or a genuine reopening.

## Batch and commit log

| Batch | Root IDs / invariant | Checks and outcome | Code snapshot | Commit | Remaining risk |
| --- | --- | --- | --- | --- | --- |

Count implementation starts, including failed batches. Record only actual
commits and checks; distinguish a validated commit from review approval.

## Limitations, decisions and exclusions

For each remaining limitation retain observed harm/severity, why suggested
fixes are unsafe or insufficient, and the explicit residual contract.
Do not convert budget exhaustion into a limitation or erase practical work.
Keep sensitive/raw session traces outside the repository.

## Integrity and stop reason

- Exact final state and why its gate was met or not met:
- Final candidate fingerprint and reviewed revision:
- Source changes versus report-only changes since last review:
- Commits created, remaining dirty/staged paths, push performed or not:
- Next required user decision only if paused:
