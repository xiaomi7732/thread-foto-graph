---
name: practical-review-cycle
description: Run a bounded two-model review, practical remediation, validation, documentation and commit cycle. Use when explicitly asked to work through practical review findings to convergence while documenting unsafe or impractical fixes.
disable-model-invocation: true
---

# Practical review cycle

Run this skill only when the user explicitly invokes it. Creating, editing or
discussing this skill does not invoke it. Respect higher-priority instructions,
permissions, plan mode and any required specialized skill or review tool.

Invocation authorizes reviewing, fixing practical in-scope issues, running
appropriate checks, updating the report and committing validated in-scope
batches. A narrower user request, such as review-only, overrides that default.
Never push unless explicitly requested. Do not merge, deploy, run live inference
or backfill, change production data, reset caches or install unrelated tools.

Invoke as `/practical-review-cycle` with the intended change range or scope.
Freeform invocation arguments can narrow authority or override limits.

## Outcome and limits

The goal is **no unresolved practical in-scope issues**, not perfect code or
universal natural-language recognition. Document real limitations honestly.
Do not turn this into an exhaustive search for every conceivable input.

Default limits, overridable explicitly at invocation:

| Limit | Default |
| --- | --- |
| Fix batches | 10 total; count a batch when implementation starts, even if it fails. |
| Joint review rounds | 3 per unchanged candidate snapshot. |
| Diagnosis/validation attempts | 3 per fix batch; do not repeat an unchanged failing command. |
| Reopened-root tripwire | After 2 attempted corrective batches for the same root, do one bounded design reassessment instead of another wording patch. |

A joint round is one completed pass from each of two distinct models.
A new candidate snapshot requires a substantive change to in-scope review
material. Report/tracking edits and Git commits alone do not create a new
snapshot, replenish budgets or reset the clear streak. Internal debugging
edits do not create extra review snapshots within a fix batch.
Review only the initial candidate and completed validated batches, not each
internal debugging edit.

With these defaults there can be at most 11 reviewed snapshots (initial plus
10 batches) and 33 joint rounds. A partial batch, failed validation or agent
relaunch does not create a fresh allowance. Persist counters across resumption.
At 10 batches, final review is still allowed within that snapshot's review
budget; an eleventh fix requires new user authorization.

At a tripwire, a bounded, safe design correction may use a remaining batch
only after explaining why it addresses the repeated mechanism. If that cannot
be established, stop as needing a decision; do not keep trying synonyms.
Budgets bound work, not the wall-clock behavior of external tools. Use available
tool timeouts and report stalled/failed tools rather than relaunching forever.

## 1. Establish the contract once

Read repository instructions, the current report if present, relevant recent
history and the actual candidate. Inspect Git status and existing changes
before editing. Do not infer completion from an old report or a clean diff.

Record:

- The user's intended behavior, selected deferrals and authorized operations.
- A fixed base/revision range or uncommitted candidate, exact paths, HEAD and
  source fingerprint; which pre-existing changes are in scope.
- Current checks and environment constraints, including prohibited live I/O.
- The report path, counters, root ledger and reviewer identities.

Prefer the user's explicit range. Otherwise use uncommitted in-scope changes;
if clean, identify the latest substantive non-report change and its direct
consumers. Resolve an ambiguous scope once, not again every round. Do not
silently expand a small change into an audit of the repository's entire history.

Use the existing report's path/casing, or `CODE_REVIEW_REPORT.md` by default.
Use session tracking for counters and todos; do not create repository planning
files or commit private traces, caches, credentials or session transcripts.

## 2. Freeze and review independently

Use two strong, distinct available models suited to code review. Respect
explicit model choices and runtime configuration; identify the actual models
used and do not claim empirical "best" status. If distinct models cannot be
selected or a required reviewer is unavailable, report the gate as unmet.
Do not silently substitute one model twice.

Give each reviewer the same bounded context:

1. Contract, source snapshot, scope, known root ledger and explicit exclusions.
2. Read-only authority: no edits, staging, commits, dependency installs, live
   services or production writes. No nested agents or self-started rounds.
3. Check changed paths and directly affected callers. Require concrete input,
   expected/actual behavior, downstream impact and an opposing control.
4. Distinguish new regressions, inherited exposed defects, seeded malformed
   state, supported behavior and hypothetical policy preferences.
5. For each issue require a practical root-level remedy, feasibility,
   historical regression hazards and controls, or an explicit limitation.
6. Require `NO NEW ISSUES` when nothing beyond the ledger is substantiated.

The initial passes must be independent. Then share the deduplicated ledger
for same-task follow-up rounds and changed-snapshot reviews. Use at most two
active reviewers; no extra audit agents "just in case." Use ordinary bounded
tasks, not a dynamic workflow unless the user explicitly requests one.

Parallelize the reviewers when possible. While they run, do only independent
coordination/report work. Wait for completion notifications; do not poll or
duplicate their source investigation. Ask the same reviewers for narrow
evidence clarifications rather than restarting discovery.

Probes must be offline and bounded. Fail fast on unmocked transport, including
session/adapter sends, not merely a convenience HTTP function. Mock exact
provider/fetch/clock/write boundaries. Use a few discriminating cases or modest
operation counters, not broad random prose campaigns, thousands of generated
variants or shared-host timing stress. A failed stub is not proof of a real
publication race. No private code or data goes to external research services.

## 3. Triage roots, not sentences

The coordinator owns one stable ledger. Reuse existing IDs. Deduplicate by
**mechanism + violated invariant + downstream effect**, not exact wording,
line numbers, model attribution or fix suggestion. More examples of a known
root corroborate or reopen it; they are not automatically new roots.

For each substantiated root record severity, provenance, evidence, practical
disposition, remedy, opposing controls, uncertainty and next action.

| Disposition | Meaning |
| --- | --- |
| `practical-open` | Supported behavior is violated, with a bounded remedy and acceptable identified risk within the contract. |
| `fixed-awaiting-review` | Focused checks pass; the changed snapshot still needs review. |
| `verified-fixed` | Review confirms the correction on the current snapshot; historical counterexamples remain controls. |
| `documented-limitation` | Real harm remains, but no reliable bounded correction within the chosen contract was established. Keep impact and severity visible. |
| `needs-decision` | The remedy changes meaningful behavior, recovery trust, timing or policy; do not silently choose a new contract. |
| `unsubstantiated` | Evidence does not establish a defect. Preserve a brief reason, not a blocking speculative issue. |
| `out-of-scope` | Not introduced/exposed by the selected change and not integral to its contract. Do not silently fix it. |

A "practical" fix need not solve every possible input. A partial mitigation can
be practical when its residual risk is explicit and it does not violate an
opposing requirement. Do not mark the whole root solved by one passing example.

For limitations document the observed harm, reachability, attempted remedy
directions and their counterexamples, remaining tradeoff, and what decision or
new evidence could change the disposition. Both reviewers and the coordinator
should assess disputed feasibility. If disagreement cannot be resolved with
one narrow evidence clarification, record `needs-decision`; do not vote it away.
The user has authorized documenting impractical fixes, not hiding severe risks.

Never classify an issue as impractical merely because a limit was reached,
tests failed, it reopened or it takes effort. Keep genuinely fixable unfinished
work `practical-open` or `needs-decision`. Severity and fixability are separate.

## 4. Fix a coherent practical batch

As soon as a round establishes practical issues, triage and fix a coherent
batch; do not first require exhaustive discovery or two clear rounds while
known practical work is waiting. The two-round gate is for the final candidate.

Keep the narrowest design that addresses the invariant, not another exact
sentence. Consult prior findings before editing. Include the relevant opposing
controls, especially where history showed:

- Genuine refusal versus photographed/JSON evidence or legitimate critique.
- Raw routing restrictions versus payload selection, cleanup and error exits.
- Late content rejection versus preservation of private routing metadata.
- Repeated failures and real cooldown/count state versus a single successful
  resolution or an always-not-cooling mock.
- Existing description/provenance/grade retention versus stale/corrupt recovery.
- Source boundaries and supported recovery versus permissive global matching.
- Actual cumulative work versus proxy cache misses, calls or tiny timing tests.
- Fail-closed publishing versus an unproven race or optional retry policy.

Do not alter an explicit deferral to make tests pass. Ask once about material
policy choices; if unavailable or unresolved, document and stop as needing a
decision rather than inventing acceptance criteria.

Add a few focused regressions that fail before the correction and cover its
opposite case. Run the smallest existing checks covering changes and affected
consumers. Broaden only for new failures or unresolved compatibility risk.
Distinguish pre-existing failures from introduced ones using baseline evidence
when necessary; do not silently waive an unverified check or fix unrelated code.
Use existing tools; restore dependencies only when required by manifest changes
or an actual missing-dependency failure. Keep the candidate frozen during review.

Stop after the validation-attempt limit if unresolved. Never commit failing
code as validated. Do not revert others' work or use destructive cleanup to
recover; leave a precise account of any unvalidated edits if safe surgical
recovery of your own hunks is not possible.

## 5. Document and commit validated work

Use [the report template](report-template.md) as a compact structure, not a
requirement to replace an existing report or duplicate its history.

Update the current summary and root ledger in place. Keep each root's full
evidence once; add short snapshot/round/batch entries and links to historical
commits or existing sections. Do not prepend another complete copy of the
previous report after every pass. Preserve user-written evidence and previously
chosen deferrals; do not erase history without authorization.

After checks pass, record the batch as `fixed-awaiting-review`, then commit the
validated in-scope changes and report together when commits are authorized.
The commit is a checkpoint, not a review approval. Stage exact intended paths
only if their entire diff is in scope; otherwise stage a scoped patch or pause.
Never use `git add .`, reset, auto-stash, amend or force-push to simplify staging.
Follow current repository/session commit-trailer requirements; never copy an
old session ID into a new commit.

Verify commit contents, HEAD and remaining working/staged changes. Unrelated
user changes need not disappear. No push without separate explicit authority.
If committing fails, preserve validated edits and report the failure honestly.

At final convergence, commit any remaining report-only update separately;
it must not create another code snapshot or restart review. At a bounded stop,
commit only validated work or a report-only checkpoint if authorized, never
sneak unvalidated source into that commit.

## 6. Re-review and terminate honestly

After a validated batch, reset the clear streak because review material changed
and re-review the new snapshot within the remaining budgets.
Promote `fixed-awaiting-review` only after both reviewers actually examine the
changed root without an unresolved practical objection. A bare "no new issues"
is insufficient if it is unclear whether the correction was checked; request
one narrow clarification rather than assuming approval.

A round is **jointly clear** only when:

- Both actual distinct reviewers completed on the same unchanged snapshot.
- Neither added a new substantiated root, including a new limitation.
- There are no `practical-open`, `fixed-awaiting-review` or `needs-decision`
  items after reviewing existing fixes and dispositions.

Known, explicitly documented limitations and exclusions do not reset the
streak. Rewordings and corroboration do not reset it. Reopening a fixed root
does reset it and requires triage; do not manufacture a new ID to hide repeats.

If a new limitation is found, record and assess it; that round is not clear.
If no practical action remains, continue only for the remaining frozen-snapshot
review budget. Do not edit code or create a trivial commit just to reset limits.

For an explicit review-only override, run bounded discovery and documentation
without fixes or commits. Two consecutive joint rounds with no new
substantiated roots may finish `review-only-complete` with open findings, but
must never be called practical convergence. Do not wait or loop for permission
to perform fixes the user did not request.

| Final state | Required report wording |
| --- | --- |
| `converged-practical` | No unresolved practical in-scope issues; two consecutive joint clear rounds on the final unchanged snapshot. List remaining limitations. Not defect-free or release approval. |
| `paused-limit` | A batch, review or validation limit was reached. List unfinished practical work; do not claim convergence. |
| `paused-decision` | A material scope, safety or recovery-policy decision is unresolved. Preserve the alternatives and risks. |
| `paused-blocked` | Required tools/models, evidence, validation or commit permissions failed or are unavailable. State what is and is not verified. |
| `review-only-complete` | Explicitly requested review-only work is complete; findings may remain open. No practical-convergence claim or fixes/commits. |

End with the final state, remaining user-relevant risks and commit/push state.
Do not offer another automatic cycle, silently raise caps, reset counters on
resume, or start unrelated work after the task is complete.
