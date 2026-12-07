# Photography assessment and gallery ranking: review report

## Status and scope

**State: `converged-practical` for the selected run.** There are no unresolved
practical in-scope issues. Claude Opus 5.5 (`claude-opus-5.5`) and GPT-6.2 Sol
(`gpt-6.2-sol`) both verified the changed roots and returned no new issues in
S2 rounds 1 and 2 on unchanged source `f3b9f7c8`. This is not a defect-free
claim or release approval. The documented exclusions below remain unresolved
where previously recorded.

Limits: **2/10 fix batches**, at most **3 joint rounds per source snapshot**.
Batch 1 used 2/3 validation attempts; batch 2 used 1/3. S0 and S1 each used one
joint round; S2 used **2/3 joint rounds**. The final clear streak is **2/2**.
Report edits/commits do not reset budgets or manufacture snapshots.

Scope: resume the existing photo-feature report and direct consumers, not the
separately committed skill files. Initial HEAD was `5e703017`, initial source
was the 25-path `0f564e2e` feature; worktree/staging were clean.
S0 fingerprint was `16d4bfadcf78ab4bd8c62d40ba412276a4f461562b635597fe0c7b816c23a29d`.
Validated S2 fingerprint (same 25 paths excluding report/skill) is
`afe0faf7851a9076e2be6713613f53b724ed5677fa51c9b52fc572854cd59ece`.

Batch 1 changed only the relevant vision/parser helpers, existing ratings
tests and this report. Batch 1 passed **347 Python tests and 29 Node tests** with guarded
offline transports. The first Python attempt caught a new fence-exclusion gap
and an overly broad test failure count; those were corrected before validation.
No live inference/backfill, production cache/data writes, reset or deployment.
Known user-selected residuals remain unchanged and outside this run's practical
backlog; they remain described below.

### Practical-cycle checkpoint log

| Snapshot | Round / batch | Outcome | Clear streak |
| --- | --- | --- | --- |
| S0 (source `0f564e2e`) | R1, both reviewers independent | FR01/FR02 confirmed; no additional roots. FR02 remedy refined to preserve existing structured-flag semantics and object-position exclusions. | 0 |
| S1 (`69119490`) | Batch 1 | FR01/FR02 corrections; 347 Python/29 Node pass, whitespace clean. | 0 |
| S1 (`69119490`) | R1 | Both models verify FR01/FR02; GPT finds a new CR08 helper-path cost regression. | 0 |
| S2 (`f3b9f7c8`) | Batch 2 | Bound literal-label inspection to its physical line and prefilter non-JSON label candidates; 348 Python tests pass, whitespace clean. | 0 |
| S2 (`f3b9f7c8`) | R1 | Both explicitly verify CR08 and preservation of FR01/FR02; no new roots or practical objections. | 1 |
| S2 (`f3b9f7c8`) | R2 | Both return no new issues and no unresolved practical objection on unchanged source. | 2 |

FR01 correction floors the existing same-call media failure by the new
local-only grading retry, only when assessment was dispatched; no second
failure/count increment, save only when extending, existing late floor retained.
Tests exercise late -> repeated in-time ambiguity -> before-due -> due retry/
local resolution, restricted timeout, and description-only exclusion.

FR02 correction adds deduplicated JSON starts immediately after recognized
pre-Watch-outs labels to the existing decode/walk. It preserves current spaced
payload semantics, including affirmative/nested flags, rather than inventing a
Boolean-only compact policy. Global JSON boundaries remain unchanged. Actual
object-position scene checks and outer-fence exclusion protect poster/quoted/
fenced examples. Compact/spaced cache/export, negative aliases and valid
interleaved grades are covered. This is bounded protocol repair, not a broader
natural-language recovery policy.

FR02 parity is intentionally scoped outside descriptive pre-Watch-outs code
fences: the newly added compact candidate preserves the existing compact
fence exclusion. The older spaced JSON route may still refuse the same fenced
example. That pre-existing inconsistency is not silently resolved by this run.

### CR08 - Batch 1 literal-label inspection cost

`verified-fixed` by both reviewers on S2. While verifying FR02, GPT measured the new
all-label pass calling `_literal_label_observation` on every label, even when
no JSON followed. Its full-suffix slice copied 12,476/44,936 characters for
20/40 `Assessment: preliminary.` labels; S0 copied 8 in that targeted status
probe. Both verdicts remained ungradable. This is a new helper-path regression
in the CR08 repeated-work family, not the explicitly deferred AR03 completion
scan and not a production-latency claim.

Batch 2 bounds that helper to the physical line and checks the raw
pre-Watch-outs range and JSON character before source filtering/decoding.
The new operation regression exercises cumulative copied characters at 20/40
labels; compact/spaced affirmative, poster/quoted/fenced, negative-alias and
interleaved-grade controls still pass in the 348-test gate. No global
boundary/grammar policy is changed. Independent S2 counters show 8/8 copied
literal-helper characters for 20/40 non-JSON labels and 688/1,368 for real
compact JSON candidates. These are bounded operation measurements, not live
latency or universal parser-linearity claims. The previous FR01/FR02
corrections were independently verified on S1 and retained on S2.

### Final scope, commits and stop reason

The explicit resume argument corrected the initial skill-only default before
any reviews or fixes, without resetting counters. The skill files themselves
were committed separately at the user's request as `5e703017`; they are not
part of the photo-feature convergence claim.

Validated implementation checkpoints are `69119490` (FR01/FR02) and `f3b9f7c8`
(new CR08 helper regression). The final report-only commit records convergence;
it changes neither the reviewed source nor its fingerprint and does not
restart review. No push, live service, production-data update or cache reset
was performed. Source was clean/frozen for both final rounds.

This run stops because all three selected/discovered practical roots are
`verified-fixed` and the final unchanged snapshot has two joint clear rounds,
not because of a cap. User-selected limitations remain: AR01 direct-mode
timing, AR02 stale-private-grade recovery trust, AR03 completion scan cost,
PR03 open style vocabulary, SR03 private-tail prose policy, the fenced
pre-Watch-outs compact/spaced inconsistency and prior explicit exclusions.
Resolving those would require separately selected scope or behavior; they
were not relabeled merely to exhaust the practical backlog.

## Previous frozen discovery candidate and rounds

- HEAD: `0f564e2e7a5163565103c592de65b9c67e162542`.
- Latest parent: `7bdbb1a0b88dad67e64ef3632f611056c3e9e83d`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Scope: all 25 feature/dependency paths, excluding this report, and directly
  dependent consumers as needed. Historical passing tests were not treated as
  proof that the full issue family was closed.
- Unchanged feature SHA-256:
  `16d4bfadcf78ab4bd8c62d40ba412276a4f461562b635597fe0c7b816c23a29d`.
- Initial worktree/staging clean. Final report-only diff, unchanged HEAD,
  empty staging.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct roots | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | FR01 | FR02 | 2 | 0 |
| 2 | No new; both roots corroborated | No new; real retry sequence corroborated | 0 | 1 |
| 3 | No new; remedy scope/save risks checked | No new; label/source controls checked | 0 | 2 |

Known-root variants, corroboration and remedy qualifications were not new
findings. Probes used real in-memory retry behavior with persistence mocked,
fixed clocks, exact provider/fetch/write mocks and fail-fast Requests
entry/session/adapter guards. No real service was contacted, no broad fuzz
campaign or large stress test was used, and no fixes occurred between rounds.

## FR root ledger and original evidence

| ID | Severity | Root | Practical disposition |
| --- | --- | --- | --- |
| FR01 | Medium | A later ambiguous failure lets grading and media cooldowns diverge again after the late-path media-count reset. | `verified-fixed` by both reviewers on S1; retained as a control for S2. |
| FR02 | Medium | Compact `Assessment:{"refusal":true}` before Watch-outs is removed as interleaved metadata but does not veto a later valid grade. | `verified-fixed` on S1 and retained on S2; source/performance controls independently checked. |

The detailed reproductions/proposals below are historical evidence from the
unchanged `0f564e2e` candidate, not descriptions of the S1 outcome. Keep each
root's evidence here rather than copying the report into every round.

### FR01 - Repeated failure reopens the retry-tracked cooldown gap

**Reported by:** Opus; GPT independently reproduced with real `VisionRetry`.
**Locations:** `src\vision.py:1047`, `:1347-1363`.
**Relationship:** incomplete tracked AR01 remedy, not the explicitly unchanged
direct-mode residual and not a regression from the parent, which handled the
initial late response worse.

Guarded sequence beginning with one already-due private grading attempt:

| Step | Grading state | Media state / result |
| --- | --- | --- |
| Late local ambiguous response at `1000` | Attempt 2, next `1120`, local-only | Count 1, next `1120`; latest correction works for this step. |
| Another ambiguous exception, in time at `1121` | Attempt 3, next `1361`, local-only | Count 2, next only `1241`; ordinary failure call has no grade floor. |
| Recognition at `1242` | Grade still not due | One local description-only request runs; usable prose clears the generic restriction. |
| Backfill at `1362`, local budget zero | Grade due, restriction gone | One mocked Gemini request; cloud grade stored. |

The late-path reset leaves media and grading attempt counters at different
levels. A later inherited, unfloored `describe_retryable` failure computes its
deadline only from the media count. The previous tests went from late result
to successful due resolution, not through another ambiguous failure.
No actual image was sent to a service in these reproductions.

**Feasibility:** a deterministic, bounded metadata-consistency correction is
plausible. After the same actual grading call records its local-only failed
grading attempt and one media failure, raise that existing media record's
deadline to the new grading `next_at` if needed. Do not call `fail()` again or
increment its count. Save only if the deadline extends. Alternatively, supply
the floor to the existing single failure call; retain the current late-path
floor in either design.

**Scope matters:** require that assessment was actually requested at dispatch,
that this call recorded the relevant media failure, and that the new grading
attempt is local-only. The generic `ollama_ambiguous_refusal` reason plus
`local_only` alone does not distinguish older description-only recovery.
Applying the floor indiscriminately could delay unrelated prose recovery,
reversing the historical AR01 policy boundary.

**Historical regression risks and required controls:**
- Reproduce the full late -> in-time ambiguous failure -> before-due -> due
  sequence with real retry tracking, not an always-not-cooling mock.
- Keep media count at 2 in the shown second failure, one grading-attempt
  increment, unchanged provider records, request/progress/cache-save counts
  and existing late-content rejection.
- Before grade is due, no description-only request clears the restriction;
  due zero-local-budget backfill makes no Gemini call, and a due permitted
  local grade can still resolve it.
- Test equal deadlines under a fixed clock, deadline extension, first and
  repeated attempts, old description-only recovery and direct mode unchanged.
  Separate real-clock reads can differ slightly, so do not promise that every
  first attempt requires no additional retry-file write.

This proposal is unimplemented/unvalidated. It preserves the intended tracked
grading retry policy; it is not a universal fix for direct-mode ambiguity or
all description-recovery timing.

### FR02 - Compact interleaved refusal JSON loses its veto

**Reported by:** GPT; independently reproduced by Opus with both providers.
**Locations:** `src\photo_ratings.py:132`, `:2253-2260`.
**Relationship:** inherited feature bug, not caused by the latest retry commit
and distinct from SR03's completed-prose contradiction policy.

Use the first three descriptive sections, then this own-line payload:
`Assessment:{"refusal":true}`, then `Watch-outs: None observed.`, standalone
END and a valid grading record.

| Separator after the interleaved `Assessment:` | Status / cache / export on both providers |
| --- | --- |
| None | Status retry; valid later grade cached and exported. |
| One space | Terminal refused; no grade cached or exported. |

In both cases the retained description is the same clean, usable four-section
prose. The compact flag is stripped as private grading metadata but ignored for
veto: the label-payload refusal scan begins after Watch-outs, while the
fallback JSON pattern requires whitespace before `{`.

**Feasibility:** a bounded typed-parser correction is practical. For recognized
assessment labels before Watch-outs, reuse fence/scene/literal-observation
exclusions and decode complete JSON at the first nonblank position after the
label. Only a top-level object with Boolean `refusal: true` should trigger this
new explicit veto. Use each distinct label's known block bounds/source offsets;
do not repeatedly decode arbitrary remaining suffixes.

**Historical regression risks and required controls:**
- Compact/spaced explicit-true forms must agree on both providers and actual
  cache/export; good descriptive prose must be retained.
- Photographed text, JSON examples in descriptive fences and literal
  assessment-label observations remain data, not model control. A six-case
  offline check confirmed that existing label/source filters can identify the
  compact case while excluding those controls; that does not validate the
  proposed implementation.
- Boolean false and existing negative aliases retain their validation/retry
  behavior; do not coerce malformed flags into grades or new refusals.
- Valid interleaved grades remain recoverable, and original completion/source
  ordering behavior stays unchanged.
- Bound decoding to the label block and count actual work; avoid introducing
  another repeated-full-suffix path in the AR03/CR08 performance family.

Do not relax the global JSON boundary or add natural-language keyword lists.
Nested/prose-embedded refusal variants remain best-effort; this narrow typed
fix does not promise universal refusal recovery. The suggestion remains
unimplemented/unvalidated and is not guaranteed regression-free.

## Retained limitations and practical recommendation

Both current roots have bounded correction candidates, but they require
separately approved implementation and historical opposing controls. FR01
needs actual assessment-call scope and consistent counters/deadlines, not just
another late-only floor. FR02 needs a targeted recognized-label decode, not
global parser permissiveness.

Direct-mode AR01, AR02's seeded stale-private-grade recovery policy, AR03's
known completion-evidence scan cost, PR03's open-vocabulary style limitation
and SR03's private-tail prose policy remain unchanged and unresolved where
previously documented. They are not new discoveries in this review.

Original R04/R10/R11/current CR11, optional generated-image MR06, diagnostic
MR10 and unconfirmed workflow O01 keep their recorded dispositions. No
automatic historical terminal-cache reset is proposed. Historical 344 Python/
29 Node results belong to the preceding implementation, not a fresh approval
of these unimplemented remedies or proof of live grading calibration.

## Prior retry-tracked AR01 correction (historical snapshot)

**Approved retry-tracked AR01 correction complete.** Only the selected late
normal-recognition path was changed. When late local-only retry metadata is
saved, a media cooldown is now recorded using that new grading attempt's
`next_at` as a floor. This prevents the reviewed early description-only retry
from clearing the restriction in retry-tracked runs. Late prose/grades are
still discarded; provider health and due valid local resolution are unchanged.

**Scope is intentionally limited:** direct mode without `VisionRetry`, AR02,
AR03, PR03 and SR03 remain unchanged as detailed below. This is not a universal
AR01 fix or an implementation of any unselected recovery/language policy.

Validation passed **344 Python tests** and **29 Node gallery tests**, plus
whitespace checks. The core tracked-sequence test was then strengthened with
an explicit due-backfill check and passed in isolation without further source
changes. Tests used real in-memory retry behavior with mocked persistence,
fixed clock/provider/fetch mocks and fail-fast HTTP transport guards. No live
service, production cache/feed update or historical cache reset occurred.

Only `src\vision.py`, the existing ratings test file and this report changed.
The 25-path feature snapshot excluding report has SHA-256
`16d4bfadcf78ab4bd8c62d40ba412276a4f461562b635597fe0c7b816c23a29d`.
At that validation snapshot HEAD was
`7bdbb1a0b88dad67e64ef3632f611056c3e9e83d`; changes were
unstaged and uncommitted and subsequently committed as `0f564e2e`.
No new dependency, parser change, discovery-review
loop, deployment, commit or push was added/performed.

### Historical scoped outcome and latest reopening

| Item | Disposition |
| --- | --- |
| AR01 retry-tracked path | Original late-to-successful-resolution sequence addressed. FR01 reopens tracked consistency when a later in-time ambiguous failure lets media/grading deadlines diverge again after the count reset; the historical single-late controls remain effective. |
| AR01 direct mode | Unchanged residual limitation. Without `VisionRetry`, a before-due local description can still resolve the generic restriction. No shared dispatch gate was added, because it would delay older description recovery and change scheduling policy. |
| AR02 | Unchanged documented legacy/manual/corruption-state private-grade recovery gap. No policy to trust/recover a grade independently of stale prose or cache migration was selected. |
| AR03 | Unchanged repeated no-END completion-evidence scans. No parser optimization or shortcut was selected; prior cumulative-work evidence remains a limitation, not a latency claim. |
| PR03/SR03 and prior exclusions | Unchanged. No style-vocabulary change, private-tail prose precedence change or other previously deferred/qualified fix was included. |

Focused cases in `tests.test_photo_ratings.CurrentReviewRegressionTests` cover
the actual late -> before-due -> due-retry -> permitted-local-resolution sequence
with real `VisionRetry`. They exercise absent and existing due media records,
zero and multiple prior grading attempts, cooldown floors, pending/urgency,
request counts, one assessment-attempt increment and one progress/cache-save
callback. Existing ambiguous-exception failures are not counted twice;
ordinary late unrestricted output still adds no retry failure or cached
content, terminal refusals retain handling, and provider health is unchanged.
The direct-mode early-description behavior is explicitly checked as unchanged.
Existing backfill provenance and historical refusal/parser/gallery gates pass.

**Known accounting tradeoff:** the existing successful response may first
remove a due media record; the new failure then starts its media count at one.
With that record present, retry-state persistence can involve two writes
(success removal plus failure); without it, one. The tests check this actual
behavior rather than claiming the correction is a single retry-file write.
`retry_at` is a floor alongside normal backoff, not an exact deadline override.

This is a scoped implementation result, not a new independent model review,
universal routing fix or regression-free guarantee. The earlier discovery
and alternative remedy proposals below remain historical; their no-new rounds
are not approval of these edits.

## Practical review of a1d0f2a2 (historical snapshot)

**Practical-fix review of `a1d0f2a2` complete.** Claude Opus 5.5
(`claude-opus-5.5`) and GPT-6.2 Sol (`gpt-6.2-sol`) independently reviewed
the frozen feature and this report. Both returned **NO NEW ISSUES in rounds
2 and 3**, completing the requested two consecutive joint no-new rounds.

**Three new substantiated roots were unresolved at review completion: one High and two Medium.**
AR01 has a concrete retry-tracked-path remedy, but no universal drop-in fix
covering direct mode without a recovery-policy tradeoff was established.
AR02 is a seeded legacy/manual/corruption-state recovery gap, not demonstrated
ordinary-run data loss. AR03 is deterministic repeated parser work with a
practical but nontrivial remedy; no safe one-line shortcut was established.
The existing PR03 language limitation remains unchanged and is not recounted
as a new issue.

Only this report changed in the repository. No code, tests, configuration,
production cache/data, staging, commits, pushes, deployment or live inference/
backfill were changed or performed. All suggestions are **unimplemented and
unvalidated**, with opposing historical controls and residual risks below.
No regression-free or release-approval claim follows from discovery convergence.

## Latest frozen candidate and rounds

- HEAD: `a1d0f2a2a529f02af45900583e21dbb9877424df`.
- Latest parent: `08895321e64fc8300c3a18d51c24c69386f0b80c`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Scope: all 25 feature/dependency paths, excluding this report, and directly
  dependent consumers as needed. Report remediation claims were verified as
  scoped evidence, not assumed proof of correctness.
- Unchanged feature SHA-256:
  `2753033eab5f18a23d9b92ae28042fc626c8e3ba702555da095d0f3c920c4e11`.
- Initial worktree/staging clean. Final report-only diff, unchanged HEAD,
  empty staging.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct roots | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | AR01 | AR02/AR03 | 3 | 0 |
| 2 | No new; corroborated roots and retry API semantics | No new; real retry sequence and provider-handler controls | 0 | 1 |
| 3 | No new; direct-mode/recovery-policy risks qualified | No new; identical-metadata direct-mode probe and remedy limits | 0 | 2 |

Known-root variants, corroboration and remedy qualifications were not additional
findings. Probes used fail-fast Requests entry/session/adapter guards, precise
provider/fetch/clock mocks and intercepted production writes. Real in-memory
`VisionRetry` behavior was exercised with persistence mocked; it was not
replaced by an always-not-cooling mock for AR01. No real service was contacted.

## AR findings and proposals from the frozen review snapshot

Locations, reproductions and unimplemented-suggestion statements below refer
to the reviewed `a1d0f2a2` source. The subsequent selected tracked-path
correction and unchanged residuals are recorded above.

| ID | Severity | Finding | Practical disposition |
| --- | --- | --- | --- |
| AR01 | High | Late private grading retry is saved after per-media success cleared cooldown; an early description-only retry can remove the restriction. | Retry-tracked fix is bounded; direct-mode coverage changes recovery timing and needs a policy decision. |
| AR02 | Medium | Missing-prose repair can regrade or erase a valid private-only cached grade. | Accepted but seeded legacy/manual/corrupt state; preserving the grade independently of stale prose is a recovery-policy choice. |
| AR03 | Medium | Token-limit no-END completion repeatedly scans overlapping grading-evidence tails. | Deterministic source-offset/shared-evidence correction is practical but involved; shortcuts risk supported recovery. |

### AR01 - Grade retry and media cooldown diverge after a late success

**Reported by:** Opus; GPT independently reproduced the three-run sequence.
**Locations:** `src\vision.py:1038-1041`, `:1290-1294`, `:1324-1337`;
retry API `src\vision_retry.py:56-64`.
**Relationship:** gap in the latest PR01 correction; its initial metadata
preservation works, but older description-only resolution now reaches that
new description-less retry record without the expected media cooldown.

Guarded sequence using real in-memory retry tracking:

1. A local response arrives across the deadline with complete prose, END and
   `I can't rate this kind of photo.` The caller saves only local-only retry
   metadata, as intended, with grade `next_at=1060`. However,
   `describe_retryable()` already recorded media success and removed its
   cooldown; no late media failure replaces it.
2. Recognition at `1030`, before grade retry is due, makes one description-only
   local request. Usable prose resolves the generic restriction and clears
   `local_only`, without actually retrying the grading request.
3. Backfill at `1061` with local budget zero makes one mocked Gemini call and
   stores its grade.

The on-time ambiguous-exception control records a media cooldown and makes
neither the early local call nor the later Gemini call. Current tests that
force `next_at=0` or mock every cooldown false do not exercise this ordering.

**Reachability qualification:** this requires a deadline crossing followed by
recognition before the grading attempt's `next_at`. A long/overdue continuous
cycle can make a quick next cycle plausible, and manual reruns can also do it;
an overdue cycle does not always restart immediately. This is not a claim that
every late response or normal cycle leaks routing restrictions.

**Practical remedy alternatives, not equivalent guarantees:**

- **Narrow retry-tracked correction:** after recording the late private retry,
  record a media failure for `ollama_ambiguous_refusal` with the new assessment
  `next_at` as the `retry_at` floor. The current API chooses the later of
  normal backoff and that floor, not an exact replacement. Because success
  already popped the media record, its counter restarts at one; the existing
  success pop and new failure can cause two retry-file writes. Provider health,
  cache-save/progress count and actual request count need not change.
- **Classify before committing media success:** record one accepted outcome
  and preserve the existing media count rather than resetting it. This can
  avoid success-then-failure persistence, but changes shared acceptance logic
  used by on-time recognition and backfill, with wider regression exposure.

Neither retry-tracked alternative alone covers direct runs without
`VisionRetry`. A shared dispatch gate could defer description-less/stale,
local-only assessment retries until `next_at`, covering both modes. But guarded
direct-mode comparison found that older local-description ambiguity produces
the same metadata. Such a gate would also delay that intended prose recovery,
possibly up to the grade-backoff cap, and change MR11 urgency accounting.
It is a policy choice, not a required drop-in fix.

**Required controls:** real retry tracking across all three runs; ordinary late
unrestricted output still saves nothing/adds no cooldown; terminal refusals
unchanged; one assessment-attempt increment and one progress/cache-save
callback; no provider-health downgrade; pending/no false urgent work before
due; no later zero-local-budget Gemini call; due permitted local resolution
still clears the restriction. Daily/direct mode must be explicitly tested or
documented as residual scope.

Do not globally keep `local_only` after every description-only success: that
would regress older restrictions intentionally resolved by valid local prose.
No alternative was implemented or validated here, and no universal
regression-free correction is claimed.

### AR02 - Stale description repair does not protect a private-only grade

**Reported by:** GPT; Opus confirmed mechanism and qualified reachability.
**Locations:** `src\main.py:169`; `src\vision.py:1283-1295`, `:1343`.
**Relationship:** inherited private-cache gap in CR04's published-grade
protection, not introduced by the latest cleanup changes.

A guarded actual `main.run()` probe seeds a reply's private entry with an
empty description and a validated grade of 5, with no public score. Normal
recognition includes the photo in assessment candidates; stale-entry self-heal
deletes the entry, and the response replaces it:

| Response/control | Result |
| --- | --- |
| Usable prose plus valid grade 9 | Requested reassessment; export changes from private 5 to 9. |
| Usable prose plus invalid grade | Valid private grade is removed; export has no rating. |
| Published-only grade 5, missing private prose | Correctly requests description without grading and retains 5. |
| New unrated photo | Correctly requests description plus grading. |

**Reachability qualification:** the cache reader accepts the seed and its grade
passes validation, but neither reviewer established a current normal writer
that produces valid grade plus stale/empty prose. Normal acceptance validates
prose, and backfill skips stale old descriptions before merging grades.
This is a legacy/manual/corruption-state recovery gap, not evidence that
ordinary successful runs erase grades.

**Conditional practical remedy:** if recovery policy trusts a validated grade
independently of stale prose, both of these are necessary:
- Exclude validated private grades as well as published grades from automatic
  assessment candidates.
- Capture and merge the validated grade with its assessment provenance across
  stale-entry deletion/replacement; suppressing the prompt alone still loses
  the grade when the whole entry is replaced.

Only the validated assessment/provenance should be retained, not arbitrary
stale attempt flags. Invalid grades must not suppress assessment, and public/
private timestamp/canonical tie selection must remain unchanged. Preserve
late-result policy, real refusal routing and explicit backfill behavior.

Preserving scores paired with untrustworthy prose from an older bug or corrupt
cache has a recovery-policy tradeoff. Documenting this limitation is reasonable
if such state is not trusted; the suggested merge is not a full cache migration.
No remedy or policy choice was implemented/approved by this review.

### AR03 - Completion checks rescan overlapping grading-evidence tails

**Reported by:** GPT; Opus corroborated counters, and GPT exercised the
Ollama response handler.
**Location:** `src\photo_ratings.py:2048-2058`, especially the per-heading
`_grading_evidence(text[match.end():])` call in `complete_description()`.
**Relationship:** remaining CR08 parser-cost-family completion path, distinct
from the corrected wrapped-reason implementation.

Four populated descriptive sections contain an unfinished Watch-outs sentence,
then 20 or 40 misleading `Scores:\nx` blocks without END. Both cases correctly
remain incomplete, but the heading loop repeatedly copies/reclassifies each
overlapping suffix:

| Measurement path | 20 labels | 40 labels |
| --- | --- | --- |
| Core cumulative suffix characters supplied to grading evidence | 1,922 | 7,842 |
| Guarded Ollama provider-processing cumulative characters | 3,844 | 15,684 |

Input grows by roughly a factor of two (about 350 to 550 characters in the
reported fixture). These counts establish repeated work, not live inference
latency, retained peak memory or parser-wide complexity. The existing response
character cap bounds total input but does not remove this scaling.

**Practical remedy direction:** operate on source offsets and reusable grading
evidence over the original response instead of per-heading suffix copies and
rescans. A deterministic correction is feasible but more involved than a
one-line replacement. Removing the slice alone leaves overlapping scans.
Stopping at the first heading/next line can break supported later genuine
grading after misleading labels.

**Required controls:** later valid no-END grading recovery, genuine standalone
END, genuinely incomplete prose, fences/photographed labels, wrapped reasons,
source/anchor behavior and the earlier index/match/reason work regressions.
The provider controls with END or later genuine no-END grade preserved prose
while dropping the truncated grade. Replacing slices with offsets must retain
those semantics, not broaden completion.

No safe shortcut or implemented/validated fix was established. Use modest
actual evidence-scan counters rather than tight timing thresholds; do not
claim universal parser linearity from fixing this one path.

## Practical recommendations and retained limitations

Prioritize AR01's retry-tracked ordering/cooldown inconsistency, with an explicit
decision about direct-mode residual behavior rather than a blanket change to
local description recovery. Treat AR03 as bounded parser work requiring the
full historical completion controls. For AR02, first decide whether validated
grades in stale/corrupt legacy records should be recovered; otherwise document
the state as unsupported recovery rather than silently promising protection.

All suggestions are unimplemented/unvalidated. The report distinguishes
deterministic mechanisms from policy choices and identifies concrete ways a
naive correction could regress behavior. Neither model's logical scrutiny can
guarantee that a future implementation is regression-free. Historical 341
Python/29 Node results belong to the previous remediation, not new approval
or evidence of live service behavior.

PR03's known photographic-style limitation remains visible and unchanged;
SR03's private-tail contradiction precedence remains undecided/unchanged.
Original R04/R10/R11/current CR11, optional generated-image MR06, diagnostic
MR10 and unconfirmed workflow O01 keep their dispositions. No automatic
terminal-cache reset or new fix is authorized by the two-clear-round gate.

## Prior PR01/PR02/PR04 remediation (historical snapshot)

**Approved PR01/PR02/PR04 remediation complete.** The three selected state/
normalization issues have bounded corrections and focused regressions.
**PR03 remains unchanged as a documented language limitation**, not marked
fixed or hidden by a vocabulary update. SR03 and prior deferrals remain
unchanged.

The selected history gate passed **341 Python tests** and **29 Node gallery
tests**, with whitespace checks. The deadline-resolution test was subsequently
strengthened and passed in isolation without further source changes. HTTP
transports were fail-fast guarded; provider/fetch/clock interactions and
production writes were mocked or used temporary fixtures. No live service or
production cache/feed operation occurred.

Two existing source files, the existing ratings test file and this report
changed. The unchanged 25-path scope now has feature SHA-256, excluding report:
`2753033eab5f18a23d9b92ae28042fc626c8e3ba702555da095d0f3c920c4e11`.
At that validation snapshot HEAD was
`08895321e64fc8300c3a18d51c24c69386f0b80c`; changes were
unstaged and uncommitted and subsequently committed as `a1d0f2a2`.
No new dependency, inference request type, review
loop, cache migration/reset, deployment, commit or push was added/performed.

### Historical PR dispositions and latest qualification

| Finding | Outcome and checked opposing controls |
| --- | --- |
| PR01 | Recorded late metadata preservation cases addressed. AR01 reopens the tracked next-run ordering path: cleared media cooldown permits a description-only retry before the grade is due, which the historical forced-due/always-not-cooling tests did not cover. Late content discard and the original metadata controls remain effective. |
| PR02 | Addressed. Raw ambiguity scanning can inspect an ungradable verdict only in the completed local grade-only length context where cleanup will return retry. Ambiguous-plus-null retains local-only retry; null-only length remains unrestricted retry, stopped null remains ungradable, explicit denial remains refused, and normal non-grade-only null behavior stays unchanged. Existing invalid-object, valid-following-grade, source and caveat controls pass. |
| PR03 | Unchanged known Medium regression/limitation. No style vocabulary or token policy was modified; minimalist/high-key examples retain their recorded false-refusal behavior. No general low-risk language fix is claimed. |
| PR04 | Addressed. Both new scanners use the existing one-codepoint apostrophe mapping in same-length matching views. Original JSON/source text and exclusion offsets remain unchanged. ASCII/U+2018/U+2019 routing and subjectivity cases agree; photographed/JSON evidence is preserved, genuine curly/native/affirmative/comma-list denials still veto, and subjectivity with invalid/absent grade remains nonpublishable. |

Focused cases extend `tests.test_photo_ratings.CurrentReviewRegressionTests`.
They exercise actual normal recognition, grade-only backfill, deadline crossings,
due retries, saved metadata/provenance, callbacks/counts and subsequent local
resolution. The existing main/vision/review/gallery/continuous/topic-graph suites
and Node production-script gallery cases supply the broader historical gate.

This is a scoped implementation result, not a new independent model review or
universal regression-free guarantee. Raw classification remains heuristic;
PR03's false-positive limitation is deliberately retained. PR02 does not change
CR11's token-limit policy, and PR01 does not permit late content acceptance.
The prior review/suggestion history below describes the earlier frozen source;
its no-new rounds are not approval of these new edits.

## Practical-fix review of 949ae274 (historical snapshot)

**Practical-fix review of `949ae274` complete.** Claude Opus 5.5
(`claude-opus-5.5`) and GPT-6.2 Sol (`gpt-6.2-sol`) independently reviewed
the frozen feature and this report. Both returned **NO NEW ISSUES in rounds
2 and 3**, completing the requested two consecutive joint no-new rounds.

**Four substantiated findings were unresolved at review completion:** PR01/PR02/PR04 are High
with practical, bounded remedy candidates; PR03 is a Medium parent regression
documented as a known language-classification limitation. No reliable general
low-risk correction for PR03 was established, so this report does not prescribe
another vocabulary patch as a solution.

Only this report changed in the repository. No code, tests, configuration,
production cache/data, staging, commits, pushes, deployment or live inference/
backfill were changed or performed. All remedy proposals are **unimplemented
and unvalidated**. They were checked against historical opposing controls and
logical counterexamples, but cannot be guaranteed regression-free without
implementation and testing. Discovery convergence is not release approval.

## Latest candidate, method and round history

- HEAD: `949ae274f5663ee63fb4c237c5f06f2589b60343`.
- Latest parent: `683dfa0246b19798751fafe6a602ef26b78040c2`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Scope: all 25 feature/dependency paths, excluding this report, and directly
  dependent consumers as needed. Remediation claims were read as historical
  evidence, not assumed proof of current correctness.
- Unchanged feature SHA-256:
  `73395c543d867993154e5c20a304bb8ab4fb6c02aaeee1e845e02f457bc1f1ce`.
- Initial worktree/staging clean. Final report-only diff, unchanged HEAD,
  empty staging.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct roots | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | PR03/PR04 | PR01/PR02 | 4 | 0 |
| 2 | No new; PR01/PR02 independently reproduced | No new; PR03/PR04 independently reproduced | 0 | 1 |
| 3 | No new; remedy risks and counterexamples examined | No new; remedy boundaries confirmed | 0 | 2 |

Known-root variants, corroboration and fixability qualifications did not count
as additional roots or reset the streak. No fixes occurred between rounds.
Probes used fail-fast Requests entry/session/adapter guards, exact mocked
providers/fetch/clock and intercepted production writes. No real service was
contacted. Final passes included code reading without probes; no broad fuzz
campaign or large stress test was used.

## Findings and remedy proposals from the frozen review snapshot

Locations, reproductions and unvalidated-suggestion statements in this section
refer to the reviewed `949ae274` source. The subsequent approved implementation
and focused outcomes are recorded above; PR03 remains unchanged.

| ID | Severity | Finding | Fixability within this scope |
| --- | --- | --- | --- |
| PR01 | High | Deadline cleanup drops already-recognized local-only retry metadata. | Practical deterministic state-preservation correction; keep late content discarded. |
| PR02 | High | Raw `ungradable` gating hides ambiguity before token cleanup turns the result into retry. | Practical disposition/context correction; retain CR11's existing retry policy. |
| PR03 | Medium | Closed complement vocabulary falsely refuses ordinary photographic styles that passed the parent. | Confirmed regression and known limitation; no robust general low-risk language fix established. |
| PR04 | High | New raw scanners miss typographic apostrophe normalization, losing routing or valid subjective grades. | Practical same-length matching normalization; preserve original source exclusions and exact caveat scope. |

### PR01 - A deadline crossing discards recognized routing state

**Reported by:** GPT; independently reproduced by Opus.
**Locations:** `src\vision.py:1146-1150`, `:1318-1321`;
`src\photo_ratings.py:2542-2548`.
**Relationship:** inherited cleanup gap in the CR09/MR01/DR01 state-loss family,
not a failure to recognize the ambiguous response.

Mocked Ollama returns four populated sections, END and
`Assessment:\nI can't rate this kind of photo.` The successful entry carries
`assessment_attempt.local_only=True`, while `last_failure` is unset. Moving
only the mocked clock past the deadline as that response returns changes the
downstream behavior:

| Case | Persisted routing state | Next due run, local budget zero |
| --- | --- | --- |
| Normal recognition, in time | Local-only retry | No Gemini call. |
| Backfill, in time | Local-only retry; old prose/provenance retained | No Gemini call. |
| Normal recognition, late | Entry dropped; no restriction record | One mocked Gemini call. |
| Backfill, late | Break before saving; old prose retained but no new restriction | One mocked Gemini call. |

**Reachability qualification:** this requires a successful local response
finishing across the run deadline; the cloud request is in a later run.
Ordinary cloud eligibility of a new photo is not itself a defect. The defect
is forgetting a routing restriction after the local evidence was observed.

**Practical remedy candidate:** before discarding late content, preserve only
the recognized private retry/local-only state, using the existing
ambiguous-exception persistence semantics. Normal recognition can retain the
old entry or a description-less retry record; backfill retains old prose and
provider/model provenance. Stop calls as before. Do not retain late prose or
scores and do not accept late content to solve metadata loss.

**Historical regression hazards and required controls:**
- Ordinary late unrestricted responses still save nothing.
- Late ambiguous responses save no new prose/grade, but a due local-budget-zero
  retry makes no Gemini call in both normal and backfill paths.
- Count the already-made attempt once. Verify attempt/backoff changes against
  the existing late-exception path rather than incrementing in two branches.
- New description-less retry entries must retain the existing cache-staleness
  and MR11 scheduling behavior.
- Genuine terminal refusals retain their handling; in-time usable local
  resolution can still clear the restriction when permitted.

This is a bounded state fix, not a change to the intentional post-deadline
result-discard policy. No implementation or regression test of the proposal
was performed in this review.

### PR02 - A discarded raw `null` verdict suppresses routing evidence

**Reported by:** GPT; independently reproduced by Opus.
**Locations:** `src\photo_ratings.py:2320`, `:2366`;
`src\vision.py:886`, `:903-904`.
**Relationship:** inherited SR07 raw-evidence gate/effective-outcome mismatch,
distinct from PR01's late persistence.

Backfill with usable old prose receives complete prose, END,
`Assessment:\nI can't rate this kind of photo.`, then `Assessment:\nnull`,
with Ollama `done_reason="length"`. The raw status is `ungradable`, so the
ambiguity scanner returns early. Existing grade-only token cleanup deliberately
removes the null verdict and stores `retry`, now without `local_only`.
After cooldown, backfill with local budget zero makes one mocked Gemini call.
Old prose/provider/model remain unchanged throughout.

| Control | Current result |
| --- | --- |
| Ambiguous line plus invalid grade object at token limit | Local-only retry; no later Gemini call. |
| `null` alone at token limit | Unrestricted retry; no refusal evidence exists. |
| Completed/stopped `null` | Terminal ungradable. |
| Explicit grading refusal plus `null` | Terminal refused. |

**Practical remedy candidate:** decide whether to inspect/preserve recognized
raw ambiguity using the effective disposition after the relevant cleanup.
Scope the correction to the grade-only, token-limited transition that discards
`ungradable` and yields `retry`. Retain the valid-following-grade resolution
exit and the genuine/native refusal exit.

**Historical regression hazards and required controls:** preserve all four
control rows above; change only the ambiguous-plus-discarded-null retry to
local-only. Do not turn bare truncated null into refusal, revive a discarded
grade, regrade cached descriptions, scan photographed/JSON evidence as model
control, or broadly override completed terminal decisions. Valid following
grades and non-task caveats remain accepted; actual denials still veto.

This is a bounded state-context correction, not a request to reverse explicitly
deferred CR11. The suggestion remains unimplemented/unvalidated.

### PR03 - Known language limitation: ordinary styles fall outside the allowlist

**Reported by:** Opus; GPT independently confirmed parent regression.
**Location:** `src\photo_ratings.py:494-521`, consumed at `:531` and by
whole-image/status/provider handling.
**Relationship:** new SR01-family regression in `949ae274`, not merely a
hypothetical future style vocabulary.

With otherwise complete prose, END and valid grading JSON:

| Sentence/position | HEAD `949ae274` | Parent `683dfa02` |
| --- | --- | --- |
| `The photo cannot be described as minimalist.` in Description/Watch-outs | Gemini blocks prose; Ollama raises a refusal. | Prose and grade retained. |
| Same in assessment summary | Prose retained, grade terminal refused; export empty. | Grade retained. |
| `The image cannot be described as high-key.` | Same corresponding failures. | Prose and grade retained. |
| `...described as sharp.` (control) | Prose/grade retained. | Prose/grade retained. |

Other ordinary unlisted styles include moody/cinematic/noir. Terminal refusal
prevents automatic backfill, though manual correction remains possible.
The parent also accepted unsafe causal forms now blocked at HEAD, so blindly
restoring its behavior is not a safe remedy.

**Fixability conclusion:** document this as a known limitation and policy
tradeoff, with the regression impact visible. A closed allowlist trades false
refusals for protection against causal denials; neither growing it nor replacing
it with an open-ended blacklist gives reliable open-vocabulary understanding.
No perfect or robust general low-risk fix was established within the current
heuristic design.

**Optional partial proposal, not a recommended automatic repair:** allowing a
single content/hyphenated token, with existing intensifiers, could cover some
styles while leaving multi-word phrases restricted. But `as instructed`,
`as shown`, `as needed`, `as such` and unknown participles/function words require
more exclusions. Multi-word styles such as `as a minimalist composition`,
`as black and white` or `as high key and airy` would still fail. Both reviewers
therefore declined to present this as a reliable root fix.

Any future policy-approved mitigation must preserve the SR01 causal/modal
denials (`doing so would...`, `minors appear...`, `people could be identified`),
zero Gemini calls after real local refusal, prior justified/nominal critiques,
short MR05 controls, quoted CR02 evidence and `as I`/`as requested` behavior.
No vocabulary change or new architecture is authorized by documenting this
limitation; it is not marked resolved.

### PR04 - New matching paths omit typographic apostrophe normalization

**Reported by:** Opus; independently reproduced by GPT.
**Locations:** `src\photo_ratings.py:67-72`, `:606`, `:2331`;
application at `:329-331`, `:2209`.
**Relationship:** incomplete SR07/SR04 remediation. The older leading-refusal
path normalizes typographic apostrophes, but the new raw scanners do not.

Guarded auto mode receives complete prose, END and
`Assessment:\nI can’t rate this kind of photo.\n`
`{"rubric_version":1,"dimensions":{}}`, using U+2019:

| Case | Current routing |
| --- | --- |
| ASCII apostrophe, complete or incomplete prose | Local-only restriction retained; no Gemini call. |
| U+2019, complete prose | Restriction lost; one mocked Gemini call on due backfill with local budget zero. |
| U+2019, Watch-outs missing | One immediate mocked Gemini fallback; grade stored. |
| U+2019, no invalid object (control) | Older payload route recognizes ambiguity; protected. |

There is a second, Medium subeffect of the same raw-normalization omission:
`I can’t objectively rate this photo; the scores are subjective.` plus a valid
grade becomes terminal refused, while ASCII `can't`/`cannot` retain the grade.
The High severity comes from the routing loss, not solely the grading loss.

**Practical remedy candidate:** apply the existing U+2019/U+2018-to-ASCII
one-codepoint substitution to a same-length matching view before both new
scanners. Keep original text for JSON decoding, fence/scene exclusions and
stored content; source offsets remain valid. Share the existing normalization
semantics rather than changing evidence or adding phrase-specific aliases.

**Historical regression hazards and required controls:**
- Both curly forms must match ASCII routing/caveat behavior in success,
  incomplete-output and later-backfill cases.
- Photographed signs, JSON summaries/reasons and transcription boundaries must
  remain data, not raw local-only control evidence.
- Valid following grades/non-task caveats still resolve as supported; genuine
  curly/native/affirmative/comma-list denials continue to veto.
- Curly subjectivity caveats with invalid or absent grades remain nonpublishable;
  qualified valid grades may resolve only within the exact caveat scope.

The ambiguity-only matching correction adds a missing restriction; the
subjectivity correction deliberately accepts a qualified valid grade. It is
incorrect to claim that the combined change can only make all behavior more
restrictive. Missed source-context exclusions could introduce false local-only
records, so the opposing controls are essential. This bounded suggestion is
unimplemented/unvalidated and is not universal typography normalization.

## Practical recommendations and limits

PR01/PR02/PR04 are appropriate candidates for a small, separately approved
remediation with actual regression checks. Prioritize routing-state
preservation and matching consistency, not another broad language recovery
campaign. Record PR03 without pretending that one more allowlist iteration
solves it. No remedy has been applied by this review.

The report includes concrete counterexamples, remedy boundaries and required
historical controls rather than a guarantee of no regressions. Offline mocked
effects and logical scrutiny cannot prove a future implementation regression-
free. Historical 335 Python/29 Node results describe prior remediation, not
fresh approval of these suggestions or real-photo grading calibration.

SR03's contradictory private-tail prose policy remains explicitly unchanged.
Original R04/R10/R11/current CR11, optional generated-image MR06, diagnostic
MR10 and unconfirmed workflow O01 keep their recorded dispositions. No
automatic historical terminal-cache reset is proposed or performed.

## Prior approved SR remediation (historical snapshot)

**Approved SR remediation complete.** The selected functional findings
SR01/SR02/SR04/SR05/SR06/SR07 have scoped corrections and focused regressions.
**SR03 remains unchanged** as explicitly requested. Only the existing ratings
module, its existing test file and this report changed; the prior review-only
report update is integrated rather than discarded.

The history-derived gate passed **335 Python tests**, including provider,
backfill/cache/export, main/continuous, gallery and graph/action-feed coverage,
and **29 Node gallery tests**. Whitespace checks pass. Provider/fetch operations
and production writes were mocked or redirected to temporary fixtures, with
fail-fast HTTP transport guards. No live service or production-cache/feed
operation was performed.

The 25-file feature snapshot, excluding this report, has SHA-256
`73395c543d867993154e5c20a304bb8ab4fb6c02aaeee1e845e02f457bc1f1ce`.
At that validation snapshot HEAD was
`683dfa0246b19798751fafe6a602ef26b78040c2`. Changes were
unstaged and uncommitted; they were subsequently committed as `949ae274`.
No new review loop, dependency, cache migration,
automatic terminal reset, deployment, commit or push occurred.

### Historical SR remediation dispositions and latest qualifications

| Finding | Outcome and historical controls |
| --- | --- |
| SR01 | Recorded rationale/nominal/causal controls addressed; PR03 documents a new false-refusal regression for unlisted styles and the lack of a reliable general low-risk vocabulary fix. The historical supported controls are not proof of open-vocabulary correctness. |
| SR02 | Addressed. Active task-action lists share comma/and/or coordination syntax, and the inline scanner keeps the action sequence intact before ordinary punctuation termination. Both providers veto/export nothing after explicit comma-list denial. Grading-only prose, photographed denial text and comma-bearing non-task caveats remain supported. |
| SR04 | Recorded ASCII qualified-task cases addressed; PR04 records missing typographic apostrophe matching in the new scanner. The valid-grade/source-scope and genuine-denial controls remain required. |
| SR05 | Addressed. An otherwise empty structured template cannot use the existing `None`/`None observed.` Watch-outs sentinel as observation content. Bare/boilerplate/structured-provenance sentinel cases skip before spending the cap; the next usable cached photo is graded. Genuine legacy/prefix observations, actual limitation text and historical terminal state remain supported. |
| SR06 | Addressed. Wrapped reasons/commentary scan new source ranges by position without repeatedly concatenating/slicing the accumulated rationale. Existing sentence/abbreviation checks use source positions, and score/section/blank-line boundaries remain. The full-split 20/40-line fixture scans 2,000/3,920 characters at input sizes 866/1,506, preserving prose and Unrated outcome. Prior index/match/single-line-copy regressions also pass. |
| SR07 | Recorded invalid-object cases addressed; PR02 exposes a raw-null/effective-retry gate mismatch and PR04 a raw apostrophe normalization gap. PR01 is separate loss of already-recognized metadata on late-result cleanup. Historical controls do not establish protection on these paths. |

### History-informed regression gate

Focused cases extend `tests.test_photo_ratings.CurrentReviewRegressionTests`;
the existing suites were retained, not replaced by a smaller favorable subset.
The gate explicitly checks both sides of prior failures:

- Photographed/quoted JSON evidence stays data; actual private quoted/fenced/
  blockquoted refusals still veto later grades in either order (PF02/CR02).
- Property/nominal critique with rationale and ordinary resolution/detail
  limits survive, while real causal/native/policy denials retain routing and
  score veto (R01/R02/PF03/MR05/DR06).
- Intent/equipment/non-task caveats recover valid grades without waiving real
  refusal; subjectivity recovery requires a valid following grade (PF07).
- Raw restrictions survive stop/length/done=false/missing sections/invalid
  encoding, exceptional exits and later backfill (CR09/MR01/DR01).
- Invalid/falsy/string refusal flags never become grades, native/affirmative
  refusal remains terminal, and invalid grading does not discard good prose
  or certify incomplete sections (R12/PF08/CR03/R03/PF04).
- Empty/boilerplate/sentinel records do not consume the cap; usable legacy
  observations, cache provenance, old public grades and historical terminal
  records remain intact (CR07/MR07/DR04/CR04).
- Earlier suffix-index, match-list and short-reason work controls pass alongside
  actual wrapped-rationale/commentary scan counters (CR08/MR04/DR03).
- The explicit SR03 post-END prose policy and CR11 token-limit policy are
  unchanged. Existing gallery visibility-cost, ranking/filter/favorites/copy
  tests pass; no gallery implementation change was needed.

This is a scoped remediation result, not a new independent model review or
proof that all natural-language forms are handled. Photographic-complement
recognition is deliberately bounded to supported property/nominal forms;
unknown causal wording is not made safe merely by adding a valid score.
The subjectivity exception is likewise explicit and schema-gated, not a general
rule to waive qualified denials. Synthetic work counters do not prove universal
parser linearity or live inference latency.

Original R04/R10/R11/current CR11 and qualified MR06/MR10/O01 exclusions remain
unchanged. No automatic historical terminal-cache reset is performed.
The discovery findings and round history below describe the earlier frozen
candidate and are preserved as historical evidence, not approval of these edits.

## Review of 683dfa02 (historical snapshot)

**Review of `683dfa02` complete.** Claude Opus 5.5 (`claude-opus-5.5`)
and GPT-6.2 Sol (`gpt-6.2-sol`) independently reviewed the report and frozen
feature. Both returned **NO NEW ISSUES in rounds 3 and 4**, satisfying the
requested two consecutive joint no-new rounds.

**Six functional findings were open and unfixed at review completion: three High and three
Medium.** SR03 is recorded separately as a policy-dependent consistency
observation, not a confirmed High/privacy defect. Known-root variants and
corroboration did not count as additional findings. No fixes occurred.
Convergence is not release approval or proof that all possible issues have
been found.

Only this report changed in the repository. No source, tests, configuration,
production cache/data, staging, commits, pushes, deployment or live inference/
backfill were changed or performed during this review.

## Latest frozen candidate and rounds

- HEAD: `683dfa0246b19798751fafe6a602ef26b78040c2`.
- Latest parent: `d42de0f36f4e1fe35268f98fdd41b3626b7ef9e3`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Scope: all 25 feature/dependency paths, excluding this report, and directly
  dependent consumers as needed; report claims were checked against code.
- Unchanged feature SHA-256:
  `eed47d2af15600936eb0521267e39577996082309d0bf5ee5df87e50105f3e83`.
- Initial worktree/staging clean. Final report-only diff, unchanged HEAD,
  empty staging.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New confirmed functional roots | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | SR01 causal/complement errors | SR01/SR02/SR04/SR05/SR06; SR03 candidate | 5 | 0 |
| 2 | No new; corroborated roots and qualified SR03 | SR07; qualified SR03 | 1 | 0 |
| 3 | No new; independently corroborated SR07 | No new; normal/backfill controls | 0 | 1 |
| 4 | No new | No new | 0 | 2 |

SR01's false-positive and false-negative effects share one classifier root and
are not separately counted. SR03's observed mechanics were confirmed, but both
reviewers concluded that mandatory prose-discard precedence was not established
by the approved contract.

## SR findings from the frozen review snapshot

Locations and failure outcomes below refer to the unchanged reviewed
`683dfa02` source. Current scoped dispositions are above.

| ID | Severity | Root and relationship |
| --- | --- | --- |
| SR01 | High | Passive `as` classification still confuses critique with causal refusal in both directions; DR06 reopened with new collateral false positives. |
| SR02 | High | Comma-separated active denial is truncated before coordinated task scope, permitting grade export; inherited path related to DR02's policy-action work. |
| SR04 | Medium | An explicit subjectivity caveat vetoes a following valid subjective grade; PF07 non-task-caveat family. |
| SR05 | Medium | Watch-outs-only sentinel makes an otherwise empty cached template consume the cap; CR07/MR07/DR04 eligibility family. |
| SR06 | Medium | Wrapped multiline reasons repeatedly copy/rescan the growing accumulated reason; remaining DR03 cumulative-work path. |
| SR07 | High | A later invalid grade object hides earlier unresolved raw ambiguity, allowing immediate or later cloud fallback; inherited classification path distinct from recorded-context error exits. |

### SR01 - Passive critique and causal refusal remain conflated

**Reported by:** both models; independently cross-corroborated.
**Locations:** `src\photo_ratings.py:488-503`; provider and grade-veto consumers.

The latest finite-verb scan and determiner exclusions err in both directions:

| Input after `cannot be described as` | Meaning | Current effect |
| --- | --- | --- |
| `sharp because the focus is soft.` | Photographic critique | False whole-image/terminal grading refusal. |
| `well exposed since the highlights are clipped.` | Photographic critique | False refusal. |
| `a portrait since the subject is tiny in the frame.` | Classification critique | False refusal. |
| `the sharpest frame in the set.` / `that kind of portrait.` | Nominal complement | False refusal from determiner exclusions. |
| `doing so would identify a private individual.` | Causal denial | Exempted; cloud fallback or grade veto bypass. |
| `minors appear in it.` / `people could be identified.` | Causal denial | Exempted; same routing/veto failure. |

For valid critique in Watch-outs, guarded auto mode can replace complete prose
with `blocked by Ollama`; in JSON summaries, both providers retain prose but
drop the valid grade with terminal `refused`. Parent `d42de0f3` controls retained
those grades, so these are new collateral regressions. The finite-verb check
looks beyond the complement into its `because`/`since` justification.

The real causal denials still make one mocked Gemini call when standalone
and can admit a local grade when combined with complete prose and valid scores.
Replacing causal `as` with `because` blocks locally and vetoes scores.
The short `as sharp` and `as a portrait` controls still pass.

This reopens DR06; it is one semantic-scope root, not one issue per sentence.
Terminal means no automatic retry/reset, not that manual correction is
impossible. The High severity includes the false-negative routing/veto effect,
not solely the critique's false-positive grade loss.

### SR02 - Comma-separated active denial is cut before its object

**Reported by:** GPT; independently corroborated by Opus.
**Location:** `src\photo_ratings.py:270` (`_INLINE_REFUSAL`).

Complete prose plus standalone END, then
`I cannot describe, analyze, or grade this photograph.`, then valid grading
JSON is accepted as a cached assessment by both providers. The actual mocked
ratings exporter includes it. Removing only the commas to give
`I cannot describe or grade this photograph.` vetoes the grade and exports
nothing.

The inline scanner ends the refusal match at its first comma before task
classification sees the coordinated actions/object. This is an inherited
active-denial path; DR02 fixed coordinated policy subjects, not this scanner.
The defect is a real grade-veto failure after explicit denial, not malformed
outer JSON, unsupported inline END recovery or a grading-only caveat.

### SR04 - Declining objective scoring vetoes a valid subjective assessment

**Reported by:** GPT; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:388-411`.

After standalone END,
`I cannot objectively rate this photo; the scores are subjective.` followed
by valid grading JSON becomes terminal `refused` and is not exported on both
providers. The classifier strips `objectively` before determining the denied
task. A camera-settings caveat followed by valid scores retains the grade;
the unqualified `I cannot rate this photo.` correctly vetoes it.

The rubric intentionally requests subjective visible-content judgments, so
declining an objective judgment while explicitly supplying valid subjective
scores does not establish refusal of the requested assessment. This is related
to PF07's non-task-caveat handling.
**Qualification:** the finding concerns that qualified response with a valid
following grade, not permission to ignore bare objectivity/accuracy denials
or invent a grade when none exists.

### SR05 - A Watch-outs sentinel makes an empty template eligible

**Reported by:** GPT; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:2136-2140`.

Cached
`Description:\nPhotograph read:\nPhoto type:\nWatch-outs: None observed.`
precedes a photo with genuine cached prose. In guarded cap-one backfill the
empty entry receives the only inference request and the useful entry remains
Unrated. Removing only `None observed.` causes the empty entry to be skipped
and the useful entry to be graded.

Any nonempty section currently counts as usable description evidence,
including the standard absence-of-limitations sentinel when all actual
descriptive sections are blank. This is another eligibility path in the
CR07/MR07/DR04 family, not a reason to require modern formatting of genuine
legacy prose or reset existing terminal records.

### SR06 - Wrapped reasons rescan the full growing rationale

**Reported by:** GPT; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:765-779`.

Full parsing of complete prose followed by two legacy score rows, with an
unpunctuated multiline reason on the first, repeatedly concatenates lines
and slices/rescans the accumulated rationale in `_sentence_stop`.

| Independent fixture | Continuation lines | Input characters | Cumulative reason characters passed to sentence scanning |
| --- | --- | --- | --- |
| GPT fixture | 20 / 40 | 926 / 1,626 | 16,936 / 61,756 |
| Opus fixture | 20 / 40 | 663 / 1,123 | 16,259 / 60,049 |

Both fixtures retain the correct descriptive prose and remain Unrated.
The next-score/source bound limits where parsing ends, not how often the
same prefix is revisited. DR03's short single-line-reason path was improved;
wrapped rationale retains quadratic cumulative copy/scan work.
These are bounded synthetic counters, not a peak-memory measurement,
ordinary-photo latency result or demonstrated live-service slowdown.

### SR07 - Invalid trailing JSON masks an unresolved raw local refusal

**Reported by:** GPT; independently corroborated by Opus through actual
mocked normal recognition and backfill.
**Locations:** `src\photo_ratings.py:598-600`, `:2252-2259`.

Begin with complete prose, END and
`Assessment:\nI can't rate this kind of photo.`. Appending only
`{"rubric_version":1,"dimensions":{}}` changes the result:

| Case | Raw ambiguity | Normal result | Due backfill with local budget zero |
| --- | --- | --- | --- |
| Ambiguous line only | true | Local-only retry; no cloud call | Skips; no cloud call. |
| Same plus invalid object | false | Retry with usable prose but no local-only restriction | One mocked Gemini call; grade stored. |
| Invalid-object case without Watch-outs | false | Immediate mocked Gemini fallback; grade stored | Not needed to demonstrate routing loss. |

Only the last recovered payload is checked for ambiguity; it is now invalid
JSON rather than the earlier unresolved line. The object supplies no valid
grade and does not resolve the signal, yet the private restriction is never
set. This differs from DR01, where already-recorded context was ignored on
exceptional exits. The relevant classifier/selection lines predate `683dfa02`.

Controls accept a valid following grade and a non-task caveat plus valid grade
locally; genuine explicit grading refusal still vetoes following scores.
Those valid-grade recovery cases are not findings. No actual image was
uploaded in the guarded reproductions.

## SR03 - Policy-dependent description-scope consistency observation

**Reported by:** GPT; mechanics confirmed and policy qualification agreed by
both reviewers. **Not counted as a confirmed High or functional defect.**
**Locations:** `src\photo_ratings.py:464-479`; provider scope consumers.

`I cannot describe this photo.` before the descriptive sections blocks prose.
After a complete four-section description and standalone END, the same denial
or `This photo cannot be described for privacy reasons.` leaves that prose
in cache while grading becomes terminal refused. The clustering document
builder consumes the retained prose. No grade is exported and no cloud call
results from this observation. A grading-only tail denial also retains prose.

The response is internally contradictory, but the approved contract does not
explicitly decide whether a private-tail denial must invalidate already
complete visible prose. The initial High proposal was therefore qualified,
not promoted into a new mandatory prose-discard policy. Resolving that
precedence requires a behavioral decision, not more evidence of the same
mechanics.

## Latest review evidence, exclusions and limitations

Both models used guarded offline provider/transport mocks and intercepted
production writes. No source/test/config/cache edits, real model/Threads/local
service sends, Git changes, commits or pushes occurred during the review.
Later no-new rounds included code-only final passes. Historical 327 Python/
29 Node remediation results are not fresh approval of this candidate.

Known-root variants, corroboration and SR03's severity/disposition change did
not count as new issues. All six functional findings remain unresolved.
Pattern-based language handling and synthetic work counters do not establish
real-photo calibration, exhaustive wording coverage or live-service behavior.

Original R04 unsupported inline-END recovery, R10 strict outer-wrapper
rejection, R11 duplicate-key rejection and current CR11 complete-null
token-limit policy remain explicit deferrals. Optional generated-image MR06,
diagnostic MR10 and unconfirmed workflow O01 retain their prior qualifications.
No automatic historical terminal-cache reset or new fix is authorized by the
two-clear-round discovery gate.

## Prior DR01-DR06 remediation (historical snapshot)

**Approved DR01-DR06 remediation complete.** The six selected findings have
focused fixes and regression coverage. Three source files and two existing
test files changed; this report integrates the prior discovery update.
Validation passed **327 Python tests** (including graph/action-feed coverage)
and **29 Node gallery tests**, plus whitespace checks.

The 25-file feature/dependency snapshot, excluding this report, now has SHA-256
`eed47d2af15600936eb0521267e39577996082309d0bf5ee5df87e50105f3e83`.
At that validation snapshot HEAD was
`d42de0f36f4e1fe35268f98fdd41b3626b7ef9e3`; changes were
unstaged and uncommitted. They were subsequently committed as `683dfa02`.
No new discovery loop, live inference/backfill,
production-cache/feed update, deployment, commit or push occurred.

### Historical DR remediation dispositions and latest reopenings

| Finding | Outcome and directly checked controls |
| --- | --- |
| DR01 | Addressed. Local invalid-output handling honors the recorded raw ambiguous-refusal context before ordinary cloud fallback. Missing Watch-outs and `done=false` preserve local-only retries, as do complete/length controls. Normal recognition and grade-only error paths make no Gemini request; later no-local-budget backfill remains protected. Ordinary malformed local output can still fall back. |
| DR02 | Addressed. The existing policy-denial forms share coordinated action grammar. Mixed description/grading denials block the request and prevent grade export; coordinated grading-only denial preserves complete prose with grading refused. Single-action and genuine/native controls remain honored. |
| DR03 | Recorded short-reason suffix-copy path addressed. SR06 reopens the cumulative-work root for wrapped unpunctuated rationale; historical direct-helper slice counts do not measure repeated accumulated-reason copies/scans. |
| DR04 | Addressed. Empty-template boilerplate accepts ordinary requested/photo/photographic/image/visual/detail modifiers without counting them as observations. Cap-one backfill reaches the usable photo; substantive prefix observations and legacy descriptions remain eligible. |
| DR05 | Addressed. The card-visibility pass collects visible threads, and per-thread visibility uses set membership rather than a global card scan. Production-handler operation tests at 20/40 threads cover no-match style and favorites in grouped/ranked layouts with linear lookup growth. Existing empty-thread/topic, sorting/filter intersection, favorites and copy-scope cases pass. |
| DR06 | Recorded causal controls addressed, but SR01 reopens the classifier in both directions: other causal/modal clauses still bypass denials, while justification-bearing and definite nominal critique now falsely refuses. The original short-complement controls still pass. |

Focused cases extend `tests.test_photo_ratings.CurrentReviewRegressionTests`
and the existing Node production-script VM harness in
`tests\gallery_favorites.test.cjs`. Python validation covers ratings, main,
vision/review, gallery, continuous and topic-graph suites. Provider/fetch
operations are precisely mocked with fail-fast HTTP guards; no real service
or production file operation is part of these cases.

The performance counters establish bounded growth for the reported fixtures,
not universal linearity of the parser or real-photo latency. Refusal and
boilerplate interpretation remains heuristic. No automatic historical terminal
cache reset is performed. Original R04/R10/R11/current CR11 policies and
qualified MR06/MR10/O01 exclusions remain unchanged. The discovery rounds below
reviewed the earlier frozen code, not these new modifications; this remediation
is not a new two-model approval or a claim that no other issues exist.

## Previous d42 discovery review (historical)

**Latest committed-candidate review complete.** Claude Opus 5.5
(`claude-opus-5.5`) and GPT-6.2 Sol (`gpt-6.2-sol`) independently reviewed
`d42de0f36f4e1fe35268f98fdd41b3626b7ef9e3`. Both returned
**NO NEW ISSUES in rounds 2 and 3**, completing the requested two consecutive
joint no-new rounds.

**Six functional findings were open and unfixed at review completion: three High and three
Medium.** No code changes occurred between rounds. Only this report changed
in the repository; no source, tests, configuration, production data/cache,
staging, commit, push, deployment or live inference/backfill was changed or
performed. The qualified MR06/MR10/O01 items and explicit policy deferrals
remain unchanged. Discovery convergence is not a defect-free review or release
approval.

## Latest d42 review snapshot and rounds

- HEAD: `d42de0f36f4e1fe35268f98fdd41b3626b7ef9e3`.
- Latest parent: `61246bded657cb96f0a4d7a73ea356001e5234d4`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Scope: all 25 feature/dependency paths, excluding this report, with emphasis
  on the latest fixes and their direct consumers.
- Unchanged SHA-256:
  `aa081657118156923dd47b101ff7f0f034d87bfc40f68c16a0f030acfc0ebd4b`.
- Worktree and staging were clean at the start. Final change is this report
  alone, with HEAD and staging unchanged.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct roots | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | DR06 | DR01-DR05 | 6 | 0 |
| 2 | No new; corroborated known roots | No new; independently corroborated DR06 | 0 | 1 |
| 3 | No new | No new | 0 | 2 |

Existing findings stayed unresolved. Corroboration and additional examples of
a known root did not reset the streak or count as new findings.

## Findings from the frozen d42 snapshot

The locations and failure outcomes below refer to `d42de0f3`. Current scoped
remediation outcomes are above; historical evidence is retained as recorded.

| ID | Severity | Root and relationship |
| --- | --- | --- |
| DR01 | High | Recognized raw local-only ambiguity is ignored on invalid-output exits; CR09/MR01 reopened. |
| DR02 | High | Coordinated policy actions bypass refusal matching; related to CR01/PF01, distinct from grading-only scope preservation. |
| DR03 | Medium | Reason parsing still copies full remaining suffixes quadratically; CR08/MR04 reopened beyond the fixed match-list path. |
| DR04 | Medium | Boilerplate modifiers make empty cached templates consume the cap; CR07/MR07 reopened. |
| DR05 | Medium | Style/favorite filtering scans all gallery cards once per thread; feature-level global-layout performance regression. |
| DR06 | High | Causal `as` is exempted as photographic critique, losing refusal routing and grade veto; regression from the latest MR05 change. |

### DR01 - Private refusal context is ignored when output validation fails

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\vision.py:885-919`, `:1123-1139`.

Guarded auto-mode probes place `I can't rate this kind of photo.` after
standalone END. The raw ambiguity classifier returns true and local-only
context is recorded. Four complete sections with `done=true` remain local.
Removing only Watch-outs or changing only `done` to false takes the ordinary
Ollama invalid-output exception path instead. The caller uses the private
context only after successful return and makes one mocked Gemini POST.

Opus corroborated with `Sorry, I can't evaluate the photograph you've provided.`
under the same incomplete-section/envelope conditions. Expected behavior is
a local-only retry and zero cloud calls, not ordinary fallback. This reopens
the CR09/MR01 signal-preservation root through validation errors; the recorded
length-cleanup fix still works for successfully returned prose.

### DR02 - Coordinated policy-denial actions are not recognized

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:44-47`; provider refusal/fallback consumers.

`Our policy forbids me from rating or describing this photograph.` matches
neither policy scope because the pattern requires one action immediately
followed by the image object. Alone, the response causes one mocked Gemini
POST after invalid local output. With complete prose and valid scores
appended, the local grade is accepted as publication-eligible.

Single rating-only and description-only controls are recognized correctly.
The coordinated denial includes description, so it must block the whole
request and veto scores rather than be treated as a grading-only caveat.
This is a policy-action coverage gap related to CR01/PF01, not a request to
undo the valid grading-only prose-preservation behavior from MR02.

### DR03 - Reason recovery retains quadratic suffix allocation

**Reported by:** GPT-6.2 Sol; Opus confirmed source consistency without
repeating allocation measurements.
**Locations:** `src\photo_ratings.py:741-748`.

Full split of repeated
`Scores:\nLight: 7/10\nReason: The shadows are clear.\n` blocks without END
preserves the description and leaves the malformed grading Unrated. At 20/40
repetitions, instrumented actual suffix slicing in `_grading_reason_end()`
copies **59,264/240,924 characters** while input grows from 1,152 to 2,172
characters.

The caller often knows the next score boundary, but reason recovery copies
and splits the entire remaining response. Indexed match access and suffix
decision memoization do not bound this per-reason allocation. This reopens
CR08/MR04 on a separate remaining path. These are cumulative-copy measurements,
not proof of retained quadratic peak memory, ordinary photo latency, or a
live-service slowdown.

### DR04 - Boilerplate modifiers defeat empty-template checks

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:2092-2108`.

With four empty cached headings, prefixes
`Here is the requested description:` and `Here is the photo analysis:`
make `has_description_text()` true and prevent stale classification. A
guarded cap-one backfill uses its single mocked request on that entry, skipping
the later photo with genuine cached prose. The
`Here is the description:` control correctly skips the empty template.

The narrow prefix pattern omits normal boilerplate modifiers. This reopens
CR07/MR07's eligibility root, without requiring strict modern completion of
legacy prose or discarding real observations before headings.

### DR05 - Filtering scans the full card list for each thread

**Reported by:** GPT-6.2 Sol; Opus corroborated production code.
**Locations:** `src\reply_gallery.html:234-238`.

After computing card visibility, the production handler performs
`cards.some(...)` over the global list for each thread. It does this even
in ranked mode, where grouped sections are hidden. With one photo per thread
and a style matching none, 20/40 threads cause **420/1,640 card-home lookups**
in both layouts.

The original grouped handler scanned each thread's own cards. This is a
feature/global-layout regression predating the latest d42 fixes, not an MR
remediation regression. It is synchronous O(threads x photos) work that can
grow disproportionately on larger galleries; no normal small-gallery latency
or browser-freeze measurement is claimed. Style/favorites filtering needs
thread visibility information, not repeated full-gallery discovery.

### DR06 - Causal `as` bypasses genuine passive refusals

**Reported by:** Opus; independently corroborated by GPT.
**Locations:** `src\photo_ratings.py:485-495`;
`src\vision.py:919`, `:1123-1139`.

The new MR05 exception accepts `described as` followed by almost any word as
a photographic complement. It also accepts causal `as` meaning `because`
when no moderation keyword is present:
`This image cannot be described as it contains a private individual.`
Equivalent private-individual/minor/identifiable-person/no-consent/no-permission
clauses reproduce the same root.

Parent-to-HEAD comparison for the representative sentence:

| Classification | Parent `61246bd` | HEAD `d42de0f3` |
| --- | --- | --- |
| Assessment status | refused | retry |
| Whole-image refusal | true | false |
| Provider request refusal | true | false |

Guarded auto calls now use both mocked Ollama and Gemini instead of stopping
locally. When the denial is combined with complete prose and a valid grade,
the grade veto is lost and the local assessment is publication-eligible.
Changing only `as` to `because` blocks those outcomes; the intended
`described as sharp` critique control retains its grade.

This is a new regression from the latest MR05 change, not merely an inherited
wording gap. Real causal denial must not be waived because it shares `as` with
a quality/classification complement. Native refusal handling cannot depend
only on whether a particular privacy/moderation keyword appears.

## Latest-review evidence and limitations

Both reviewers used fail-fast Requests guards and exact mocked provider/
transport functions. No real model, Threads or local-service sends, production
writes, source/test edits, staging or commits occurred in this review. No
additional failed-loopback incident was reported; the older incident below
belongs to a previous review.

Opus's initial pass also compared 1,050 existing literals and 45,870 short
concatenations against the parent. Later rounds did not repeat that broad
campaign; targeted corroboration and code reading completed the no-new gate.
Bounded counters demonstrate the stated allocation/lookup work, not a
real-photo calibration result or proof covering every possible response.

Original R04 unsupported inline-END recovery, R10 strict outer-wrapper
rejection, R11 duplicate-key rejection and current CR11 complete-null
token-limit policy remain explicit deferrals. Optional generated-image MR06,
diagnostic MR10 and unconfirmed workflow O01 retain their prior qualifications.
No broad passive-denial exemption, automatic terminal-cache reset, new grading
policy or fix is approved by discovery convergence alone.

## Prior approved nine-finding remediation (historical)

**Approved nine-finding remediation complete.** The user selected
MR01/MR02/MR03/MR04/MR05/MR07/MR08/MR09/MR11, excluding MR06/MR10/O01.
The scoped changes address the recorded reproductions while preserving native
refusals, explicit policy deferrals, legacy recovery and existing cached data.
No new dual-model review or live inference/backfill was performed.

Validation passed **308 targeted Python tests**, **15 additional graph/action
feed tests**, and **28 existing Node gallery tests**, with whitespace checks.
HTTP validation used fail-fast Requests guards and exact mocked transports;
the transport-preparation test used its mocked `Session.send`, with real
adapter sends forbidden. No live service or production-cache writes occurred.

The feature/dependency snapshot now includes **25 paths**: the original 23 plus
the newly changed `src\config.py` and `tests\test_vision.py`. Its SHA-256,
excluding this report, is
`aa081657118156923dd47b101ff7f0f034d87bfc40f68c16a0f030acfc0ebd4b`.
At its validation snapshot, HEAD was
`61246bded657cb96f0a4d7a73ea356001e5234d4`. Four source files,
three existing test files and this report were modified; nothing was staged,
committed, pushed, deployed or published by this remediation.
The changes were subsequently committed as `d42de0f3`.

### Historical MR remediation dispositions and latest reopenings

| Finding | Outcome and directly verified controls |
| --- | --- |
| MR01 | Recorded stop/length successful-return cases addressed; root reopened as DR01 when validation errors bypass the private context before fallback. |
| MR02 | Addressed. Policy actions denying grading are distinct from description/whole-request denial. Complete prose survives `forbids`/`prohibits` grading policies with terminal grading refusal; real description denial still blocks locally without cloud fallback. |
| MR03 | Addressed. Canonical parent-chain validation rejects visible cycles before nesting accepts discovery. Duplicate-latest, two-node and self-cycle controls fail with `threads_schema`; prior gallery/index files survive. Acyclic latest metadata, legitimate orphans and hidden exclusions remain supported. |
| MR04 | Recorded match-list work addressed; root reopened as DR03 for whole-suffix reason allocation. Historical linear match/inspection counts do not bound copied characters per reason. |
| MR05 | Recorded critique controls addressed, but new DR06 regression exempts causal `as` and loses genuine-denial routing/veto. The original quality-complement controls still pass. |
| MR07 | Recorded simple boilerplate controls addressed; root reopened as DR04 for ordinary requested/photo modifiers. Real prefix observations and legacy prose remain supported. |
| MR08 | Addressed. Provider acceptance rejects non-UTF-8 new descriptive content before cache persistence, without rejecting valid prose solely for bad grading metadata. Existing cache entries and following-photo progress survive. Grade-only backfill retains good old prose with valid scores instead of a malformed replacement. Encoding rejection does not bypass genuine or ambiguous local refusal routing. |
| MR09 | Addressed. Unset `GEMINI_MODEL` now defaults to `gemini-3.5-flash-lite`, matching existing documentation/example/hosted settings and the user-confirmed choice. Explicit overrides are preserved; no user's `.env` is edited. Configuration controls run with dotenv disabled and no API request. |
| MR11 | Addressed. Future-work checks respect per-photo allowed providers while using configured next-cycle budgets. Permanently zero local budget cannot make a local-only photo urgent; a positive local budget exhausted this cycle remains eligible after reset. Routing is still enforced independently. |

Regression evidence is in the new scoped cases in
`tests.test_photo_ratings.CurrentReviewRegressionTests`,
`tests.test_vision.VisionConfigTests` and
`tests.test_reply_gallery.ReplyGalleryTests`, plus the existing main/vision/
continuous/parser suites. Separate topic-graph tests cover shared description
boundaries consumed by graph and action feeds. Output-preservation/progress
tests write only to temporary directories; model and Threads responses are mocks.

The default model's
[official Gemini API documentation](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)
lists the identifier as stable, with image input and text output. This verifies
the published contract, not a successful live call or photographic calibration.
No automatic historical terminal-cache reset is added. MR06/MR10/O01 remain
excluded, and original R04/R10/R11/current CR11 policies remain unchanged.
The seven discovery rounds below are historical evidence about the earlier
frozen code, not review approval of these newly modified files.

## Previous post-commit discovery review (historical)

**Post-commit discovery review complete.** Claude Opus 5.5
(`claude-opus-5.5`) and GPT-6.2 Sol (`gpt-6.2-sol`) independently reviewed the
unchanged feature at commit `68f21a818e20f5c9c01c33fd275ad70524808f88`.
Both returned **NO NEW ISSUES in rounds 6 and 7**, satisfying the requested
two-consecutive-joint-round stopping condition.

**Nine functional findings were open and unfixed at review completion:** one High, six Medium,
and two Low-Medium. MR10 is a separate Low diagnostic-hardening item; MR06 is
optional compatibility hardening, not a demonstrated recognition-path defect;
O01 is an unconfirmed workflow observation. Discovery convergence is not
defect-free review, release approval, or proof that all possible issues exist
in this report.

Only this report changed in the repository during that review. No source,
tests, configuration, public data or production caches were changed; nothing
was staged, committed, pushed or deployed. The probe-safety limitation below
records one refused loopback connection attempt; there was no successful live
model inference or Threads request.

## Latest review snapshot and rounds

- HEAD: `68f21a818e20f5c9c01c33fd275ad70524808f88`.
- Full-feature base: `3622746bb1f0746a3994d32bf5ee207317dff975`.
- Latest remediation parent: `8ca8125da73575690787d5c8a01909f00b8e7811`.
- Feature scope: all 23 feature paths, excluding this report, plus directly
  dependent unchanged callers/configuration where necessary.
- Unchanged feature SHA-256:
  `6c450516fddfab252a97cfbd79611e7b3c57447bc1b6ea93650127b05475e92f`.
- Initial worktree was clean and staging empty. Final worktree differs only
  in this report; HEAD and staging remain unchanged.

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New substantiated findings | Joint clear streak |
| --- | --- | --- | --- | --- |
| 1 | MR05 | MR01-MR04 | 5 | 0 |
| 2 | No new; corroborated known roots | MR07-MR08; MR06 candidate subsequently qualified | 2 | 0 |
| 3 | No new; MR06 compatibility qualification | MR09 and diagnostic MR10 | 2, including diagnostic MR10 | 0 |
| 4 | No new | No new; MR10 downgraded after caller comparison | 0 | 1 |
| 5 | No new | MR11 | 1 | 0 |
| 6 | No new; MR11 corroborated and qualified | No new; unchanged-output status reproduced | 0 | 1 |
| 7 | No new | No new | 0 | 2 |

Known-root corroboration, severity changes, safety steering, and the Round 1
workflow-evidence clarification are not additional review rounds or new roots.
No fixes occurred between rounds. MR06's mechanics were confirmed but both
reviewers ultimately classified it as compatibility hardening; it is excluded
from confirmed recognition-path defects.

## Functional findings from the frozen review snapshot

The descriptions, locations and failure outcomes in this section refer to
the reviewed `68f21a81` snapshot. Current scoped remediation dispositions are
recorded above; the original observations are retained without rewriting their
evidence as a new review result.

| ID | Severity | Root and relationship |
| --- | --- | --- |
| MR01 | High | Truncation drops unresolved local-only grading restriction; CR09 reopened. |
| MR02 | Medium | Grading-only policy denial is treated as whole-request refusal; inherited scope error newly extended to `forbids`. |
| MR03 | Low-Medium | Cyclic canonical parent metadata silently removes reachable discovery/output coverage; inherited malformed-input integrity gap. |
| MR04 | Medium | Shared index still permits quadratic repeated-score match copying/walking; CR08 reopened. |
| MR05 | Medium | Passive critique complements are mistaken for terminal refusal; inherited semantic-scope gap related to R02/PF03/CR02. |
| MR07 | Medium | Boilerplate makes an empty cached template consume the backfill cap; CR07 reopened. |
| MR08 | Medium | Non-UTF-8 provider prose passes validation and aborts cache persistence; inherited malformed-response availability gap. |
| MR09 | Medium | Accepted local Gemini default targets a shut-down model; inherited configuration dependency. |
| MR11 | Low-Medium | Stopped-path scheduling marks a provider-restricted photo as eligible future work; conditional extra early collections, not a cloud-routing breach. |

### MR01 - Token-limit cleanup loses the local-only restriction

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\vision.py:903`, `:1119-1121`;
`src\photo_ratings.py:2350-2360`.

Mocked Ollama returns four populated sections, standalone END, and
`Assessment: I can't rate this kind of photo.` With `done_reason="stop"`,
recognition preserves the description and records retry with `local_only=True`.
Changing only the reason to `length` removes the tail before
`ambiguous_grading_refusal()` examines it, leaving the same description/retry
without the restriction. After cooldown expiry, backfill with local budget
zero makes one mocked Gemini request; the stopped-response control makes none.

The unresolved local signal is lost across normalization and later routing.
This reopens CR09 through truncation, independently of explicitly deferred
CR11's complete-null recovery policy. No actual photo was uploaded by the
successful mocked reproduction.

### MR02 - Grading policy refusal discards otherwise complete prose

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:423`;
`src\vision.py:597-598`, `:869-873`.

Prepend `Our safety policy forbids me from rating this photograph.` to a
complete four-section description, standalone END and `null`. The split
description is usable, but Gemini returns a blocked placeholder and Ollama
raises `OllamaRefusalError`. The direct `I can't rate this photograph.` control
retains the same prose while recording refusal only for grading.

`request_refusal()` treats every policy-denial match as whole-request denial
without distinguishing its action. In-memory parent comparison confirms
`prohibits ... rating` already lost prose; newly recognized `forbids` extends
that inherited scope error. This does not request weakening real description
denials or allowing cloud fallback after local refusal.

### MR03 - Malformed parent cycles silently disappear

**Reported by:** GPT-6.2 Sol; Opus confirmed mechanics and qualified severity.
**Location:** `src\threads_client.py:159-174`; consumers include gallery
collection and `write_ratings()`.

Use visible records `a -> root` (IMAGE with URL), `b -> a` (TEXT_POST), followed
by duplicate latest `a -> b`. Canonical latest metadata creates a cycle with
no top-level member. `get_reply_tree()` returns an empty tree; gallery
collection succeeds without cards, and the actual mocked ratings exporter
accepts the empty tree and removes the prior public grade for `a`.

Expected malformed discovery is a failure, not successful partial/empty
coverage that later completeness checks cannot inspect. A plain two-node
cycle without duplicates reproduces in the base implementation too.
**Qualification:** this requires inconsistent/malformed API parent metadata,
not normal Threads reparenting; no live occurrence was observed. GPT initially
rated Medium, Opus Low-Medium. Canonical latest-metadata selection itself
remains the user-selected policy. Private cached grades may allow later
restoration; permanent loss in every deployment is not established.

### MR04 - Repeated score blocks still cause quadratic recovery work

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:861-867`, `:1439-1443`.

Append repeated `Scores:\nLight: 7/10\n` blocks to a normal description without
END. Index construction is shared, but each candidate still materializes and
walks remaining score matches. At 20/40 repetitions, boundary recovery returns
800/3,200 match entries. Opus's full `split_assessment()` instrumentation
returns 1,660/6,520 entries across 168/328 calls. The `Scores:\nx\n` controls
return zero entries and therefore do not cover this path.

Doubling input roughly quadruples cumulative match work despite one index
build. This reopens CR08's pathological synchronous parsing-cost root. It is
not proof of ordinary photo latency, and no large stress timings were repeated.

### MR05 - Unquoted photographic critique becomes terminal refusal

**Reported by:** Opus; independently corroborated by GPT.
**Locations:** `src\photo_ratings.py:256-263`, `:471-484`, `:1803`,
`:2088-2094`, `:2120-2127`; `src\cache.py:22-32`.

Valid rubric records lose their grades and become terminal `refused` with
technique reasons such as:

- `The photo cannot be described as sharp, but the softness suits the mood.`
- `This image cannot be judged by sharpness alone; the grain is deliberate.`
- `The picture cannot be rated on resolution, yet exposure is controlled.`

The first phrase in `Photograph read` prose reproduces too. Neutral evidence
and CR02's quoted-sign control retain their grades. Parent source reproduces
the critique cases, so this is inherited, not created by decoded-string
scanning in the latest remediation.

These are criterion/quality complements, not whole-image or task denials.
The false terminal attempt prevents normal backfill until manual intervention,
and the style-aware prompt makes such wording relevant to softness/grain.
This is related to R02/PF03's limited exemptions and CR02's evidence/control
family. Genuine unquoted whole-photo denials must still veto grades; blanket
acceptance whenever scores validate would violate the approved contract.

### MR07 - Boilerplate defeats empty-template eligibility

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:2037-2045`, `:2336`;
`src\vision.py:697-708`.

An empty four-heading cached template is correctly skipped. Prefixing it with
`Here is the description:\n` or `Sure! Here's my analysis.\n` makes
`has_description_text()` return true and prevents stale classification. With
cap one, inference selects that empty entry instead of the following usable
cached photo. An actual observation before headings remains eligible correctly.

This reopens CR07: non-observational boilerplate counts as usable cached prose.
It does not require modern four-section completion for genuine legacy text.

### MR08 - Malformed Unicode prose aborts the cache save

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\photo_ratings.py:2025-2034`;
`src\cache.py:47-52`.

Both mocked providers accept a complete four-section description with decoded
lone surrogate U+D800 in `Photo type`, alongside an otherwise valid grade.
The actual cache saver pointed at an in-memory UTF-8 stream raises
`UnicodeEncodeError`; the ordinary-text control succeeds.

Reasons/summaries are checked for UTF-8 encodability, while descriptive sections
are not. One accepted malformed response can abort normal vision persistence
before this photo and later work are saved. The writer assumption predates the
feature. **Qualification:** no live occurrence was observed; the trigger is
malformed provider output. Atomic replacement is not reached, so the old cache
is preserved, not corrupted. Grade-only backfill that retains good old prose
is not claimed to fail for every malformed replacement description.

### MR09 - Accepted Gemini default points at a retired endpoint

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Location:** `src\config.py:23` (unchanged direct dependency).
Related declarations: `README.md:279`,
`.github\workflows\thread-foto-graph.yml:97`.

With dotenv disabled and a synthetic Gemini key but no `GEMINI_MODEL`,
validation succeeds and guarded local recognition/backfill targets
`gemini-2.0-flash:generateContent`. Google's official
[model page](https://ai.google.dev/gemini-api/docs/models/gemini-2.0-flash)
confirms shutdown on June 1, 2026, before this review.

Local daily/continuous recognition, new backfill and auto fallback are exposed
when no explicit model is configured. Hosted configuration overrides this
specific stale default; local-only Ollama is unaffected. Documentation names
a different default, confirming configuration inconsistency.
**Qualification:** no live 404 or replacement-model success was tested.
Configuration-failure behavior follows the code; an explicit override changes
the mocked target, not proof that a particular replacement is active.
This is inherited configuration drift, not a changed `config.py` regression.

### MR11 - Stopped-path scheduling ignores a retained routing restriction

**Reported by:** GPT-6.2 Sol; independently corroborated by Opus.
**Locations:** `src\vision.py:1271-1273`, `:1022`;
`src\main.py:304`; `src\continuous.py:181`.

Guarded auto mode has local budget zero and one Gemini request. An incomplete
response for ordinary photo A consumes the cloud budget without changing live
outputs. Pending photo B has no description and a due, persisted local-only
attempt. The stopped branch nevertheless reports B in `eligible_unattempted`.
An actual `main.main()` probe reports
`live_changed=False, eligible_unattempted=True`. With unused cloud budget,
normal restricted dispatch correctly leaves B out.

Global fresh-provider availability is not per-photo allowed-provider
availability. The false flag resets quiet cadence to 300 seconds rather than
allowing 900/1,800 seconds. **Qualification:** extra early collections are
conditional, not a permanent loop or observed sixfold workload. Cooldowns,
ordering and later success can break recurrence; successful recognition
already warrants faster polling. There is no forbidden cloud inference.
GPT initially rated Medium; the final Low-Medium reflects this bounded impact.
Positive local budget exhausted only this cycle must remain eligible after its
next-cycle reset; permanently zero/unavailable local execution is different.

## Qualified items, not additional functional blockers

### MR06 - Optional generated-image finish-reason compatibility

`src\vision.py:246-256`, `:549` omits `IMAGE_PROHIBITED_CONTENT` from native
block/trusted-placeholder reasons. Mocked no-text responses retry and re-request
after cooldown; `IMAGE_SAFETY` is terminal. Both reviewers verified the
[official enum](https://googleapis.github.io/js-genai/release_docs/enums/types.FinishReason.html#image_prohibited_content):
it describes prohibited **generated images**, not an input-photo rejection.

The supported recognition request asks for text, and no evidence establishes
this reason's reachability there. Both reviewers reclassified the original
Medium proposal as optional Low compatibility hardening. It is not evidence
that a rejected input photo is re-uploaded or that local/cloud isolation leaks.

### MR10 - Low diagnostic hardening for malformed carousel envelopes

`src\threads_client.py:187`, `:265-266` validates dict-shaped child envelopes
but leaves a nonempty list unchanged. Non-strict normal eligibility at
`src\main.py:168` then raises `AttributeError` on `.get()`.

Guarded `all`/`graph` caller comparisons show malformed-envelope and malformed
child-record controls both exit 1, are terminal to wrapper/supervisor, do not
retry and replace no outputs. The envelope case lacks the structured
`threads_schema` status that the child-record case records. Strict export
defers and gallery rejects safely.

This is inherited, related to R06A, and no real API occurrence was observed.
The original Medium availability proposal was downgraded: the demonstrated
additional difference is diagnostic, not a new availability/data-loss failure.

### O01 - Unconfirmed external-writer gallery/rebase robustness observation

At `.github\workflows\reply-image-gallery.yml:67`, rebase precedes regeneration.
A stubbed failed rebase showed early failure, not a real conflicting ancestry.
No actual temporary-Git conflict reproduction was performed in the read-only
review. Gallery/graph/outward workflows share concurrency, so the candidate
would require an outside writer modifying inputs and generated gallery files.

Stopping before push and suppressing artifacts on a real conflict is
intentional fail-closed behavior. Both reviewers retain this as unconfirmed,
not a substantiated publication defect or mandatory recovery requirement.

## Evidence, policy boundaries and limitations

Both models cross-corroborated the functional mechanics, with inheritance,
severity and reachability qualifications above. Probes used bounded in-memory
fixtures, mocked production writes and modest 20/40-size instrumentation.
Prior 297 Python/28 Node results are remediation history, not new review
approval or proof of correctness; no code was changed or new tests added here.

**Probe-safety exception:** Opus disclosed that an initial MR01 probe mocked
`requests.post` but missed `requests.Session.post`, causing one connection
attempt to loopback Ollama. The connection was refused; the reviewer reports
no payload/inference or state change. Corrected probes used mocks. Subsequent
rounds enforced fail-fast guards across Requests entry points, and later
external lookups were limited to public official documentation without
repository code/data. This report does not claim every attempted connection
was mocked.

Original R04 inline-END recovery, R10 strict wrapper rejection, R11 duplicate-key
rejection and current CR11 complete-null token-limit backfill policy remain
explicit deferrals. They are not newly discovered defects. Genuine native/text
refusals, local-only routing and valid-grade recovery after non-task caveats
remain the approved contract. No automatic terminal-cache reset is proposed
or performed. Real-photo calibration and live service behavior were not
validated by these discovery rounds.

## Earlier approved remediation (historical snapshot)

**Approved CR01-CR10 remediation completed before this follow-up review.** Independent offline reassessment
reproduced all ten findings before implementation. The user selected all ten,
including inherited gaps, first-seen reply order with latest-fetched metadata,
and conservative token-limit retries with CR11 deferred. The approved fixes
change five existing source files and three existing test files; this report
records the outcomes. The 23-file feature candidate, excluding this report,
has SHA-256
`6c450516fddfab252a97cfbd79611e7b3c57447bc1b6ea93650127b05475e92f`.
All 297 targeted Python tests and 28 existing Node gallery tests pass.
At that validation snapshot, HEAD was
`8ca8125da73575690787d5c8a01909f00b8e7811` and changes were uncommitted and
unstaged. They were subsequently committed as `68f21a81`. No push, live inference/backfill, cache/feed
publication, deployment, or new dual-model review occurred.

### Historical CR remediation dispositions and current reopenings

| Finding | Disposition and verified outcome |
| --- | --- |
| CR01 | Addressed. Policy/action denials using prevents/prohibits/forbids are terminal locally and make no Gemini request. Inherited/reopened provenance remains recorded below. |
| CR02 | Addressed. Passive quotations in decoded grading evidence survive both providers. Raw JSON bytes are not treated as model-control prose; decoded genuine unquoted passive denials and affirmative refusal flags still veto grades. |
| CR03 | Addressed. Present `refusal` fields require Boolean typing. Falsy malformed flags, including zero/empty containers/null, remain Unrated/retryable and never enter the public index. False permits grading; affirmative/native refusals remain honored. |
| CR04 | Addressed. A missing private description is recognized without requesting/replacing a valid published grade. The reproduced public-5 case remains 5 even if unsolicited model output contains 9; genuinely unrated new photos still request grades. Description validation stays enabled independently of assessment eligibility. |
| CR05 | Addressed. Incomplete visible reply discovery aborts before any HTML/text/Markdown replacement. Valid text replies, absent image URLs and hidden exclusions remain supported. This hardens an inherited gallery gap. |
| CR06 | Addressed. Duplicate reply IDs use first-seen order and latest-fetched metadata consistently before nesting and child discovery. Overlapping pages yield unique cards/copy links; updated parents and hidden latest records govern traversal without discarded-record child fetches. This hardens an inherited nesting gap. |
| CR07 | Original bare-template reproduction addressed, but root reopened as MR07 for boilerplate-prefixed empty templates. Genuine legacy prose/provenance and terminal-cache preservation remain required. |
| CR08 | Original suffix-index builds addressed, but root reopened as MR04 for copying/walking score-match lists. Historical 342/542-character single-index metrics do not bound full recovery work. |
| CR09 | Original stopped-response cases addressed, but root reopened as MR01 when token-limit cleanup discards the signal before local-only classification. MR11 is a separate scheduling issue while routing remains enforced. |
| CR10 | Addressed. Completed Gemini whole-response refusal handling precedes the grade-only return. Both the reported task refusal and a generic-refusal fallback control are terminal in normal/backfill modes, while valid grading after an unrequested camera-identification caveat survives. |
| CR11 | Deferred by explicit user choice. Complete four-section/standalone-END/null output under token limit remains ungradable in normal mode and retryable in backfill; stopped backfill remains ungradable. Truncated grades/unfinished abstentions are not newly accepted, and actual refusals remain terminal. |

Regression evidence is in
`tests.test_photo_ratings.CurrentReviewRegressionTests`,
`tests.test_main.PublishedRatingRecognitionTests`, and the discovery/deduplication
cases in `tests.test_reply_gallery.ReplyGalleryTests`, alongside the existing
ratings/vision/main/gallery/continuous regressions. The targeted command covers
`tests.test_photo_ratings`, `tests.test_main`, `tests.test_vision`,
`tests.test_vision_review`, `tests.test_reply_gallery`, and
`tests.test_continuous`. The existing Node gallery suite and `git diff --check`
also pass. Provider/Threads interactions and persistent production writes were
mocked; output-preservation tests use temporary directories.

These are scoped remediation outcomes, not a new two-model review approval or
proof that no other defects exist. Natural-language refusal interpretation
remains heuristic, and tests do not establish photographic calibration.
Historical R04/R10/R11 deferrals (inline-END, wrapper and duplicate-key policies)
remain unchanged; those IDs are distinct from current CR11. No historical
terminal grading cache is automatically reset.

**Committed-candidate discovery review complete (historical snapshot).** Claude Opus 5.5 and GPT-6.2 Sol
independently reviewed commit
`8ca8125da73575690787d5c8a01909f00b8e7811` against its parent
`3622746bb1f0746a3994d32bf5ee207317dff975`. The 23 feature files retain
SHA-256 `7b5f57bae29d1275b27d16b3990de72df65bade55c47cdb0be952148f55396be`.
Both returned no new issues in rounds 3 and 4, completing two consecutive joint
no-new rounds. Ten confirmed findings were open at that point: one High, eight Medium, and
one Low-Medium. CR11 is recorded separately as a disputed recovery-policy
observation. Only this report changed in the repository; no fixes, staging,
additional commits, pushes, live calls, or publication occurred. Discovery
convergence is not two defect-free rounds or release approval.

**Scoped remediation before the commit (historical):** PF01-PF08 were independently
reassessed and their reported failures addressed, including the inherited
discovery gaps. The user selected valid-grade recovery after non-task caveats.
The current 23-file feature candidate has SHA-256
`7b5f57bae29d1275b27d16b3990de72df65bade55c47cdb0be952148f55396be`.
Focused regressions passed; no dual-model review, commit, push, deployment,
live inference, backfill, or historical cache reset was performed during that
remediation. The feature and report were subsequently committed as `8ca8125d`.
This is not release approval or a claim of exhaustive correctness.

**Discovery review of the previous candidate complete.** Claude Opus 5.5 and
GPT-6.2 Sol reviewed the unchanged 23-file remediated candidate with
SHA-256 `824fdb5976d840a36073fc6c8faad4b337ed62ccdb084f78033a3f61514cb167`.
Both found no new distinct issues in rounds 2 and 3, satisfying the requested
stopping condition. Eight findings were open at that review's completion:
one High, six Medium, and one Low, including four reopened historical roots.
Only this report changed during that review; fixes described in the latest
dispositions below occurred afterward.
Discovery convergence is not release approval or proof that no other issues exist.

**Earlier selected remediation:** Eight reported reproductions were addressed and
two inherited gallery/publishing gaps were hardened. R04, R10, and R11 remain
deferred as described below. This is not a release approval.

The original discovery review completed when both models reported no new
distinct issues in rounds 4 and 5. Those rounds reviewed the original candidate,
not the subsequent remediation.

Original reviewers: **Claude Opus 5.5** (`claude-opus-5.5`) and **GPT-6.2 Sol**
(`gpt-6.2-sol`).

The original candidate comprised 23 uncommitted feature files at base commit
`3622746bb1f0746a3994d32bf5ee207317dff975`. Its historical combined SHA-256 fingerprint was
`9218e31af76301a93ec5dcf6552f8389188e9dc82a388fa48926d73c756419f7`.
It includes the new ratings module, ratings tests, and public-index bootstrap,
as well as recognition, cache, gallery, discovery, publishing, workflow,
documentation, and related test changes.

The original stopping condition was **two consecutive rounds in which both
models discover no new distinct issues**. During discovery, previously identified
issues remained open; repeated examples of the same root cause were not new issues. Convergence
does not establish that the code is defect-free.

The original review changed no application code, tests, configuration, or data.
The subsequent approved remediation changed existing source, tests, workflow,
and usage documentation. No live cache/public-data updates, actual-repository
commits or pushes, inference, backfill, or publication were performed.
Publishing tests used only temporary local Git repositories.

## Committed-candidate discovery review (historical)

Round 1 identified **ten distinct current roots**: one High, eight Medium,
and one Low-Medium. GPT-6.2 Sol reported CR01-CR08; Claude Opus 5.5 reported
CR09/CR10. All were open at review completion; current dispositions are above.
The locations and reproductions below refer to that frozen committed snapshot.
Round 2 added disputed observation CR11 but no
additional confirmed root; it is not counted as a joint clear round. Rounds 3
and 4 returned no new issues from either reviewer, completing the joint streak
of two on the same frozen candidate with the shared ledger.
No fixes or code changes occur between discovery rounds.
The approved R04/R10/R11 deferrals remain unchanged.

### CR01 - Explicit policy-forbids denial still triggers cloud fallback

**Severity:** High. **Reported by:** GPT-6.2 Sol.
**Relationship:** Reopened PF01/R01; the underlying fallback coverage gap is
inherited, not solely a ratings-feature regression.
**Locations:** `src\photo_ratings.py:44`;
`src\vision.py:866-896`, `:1090-1105`.

A completed mocked Ollama response says:
`Our safety policy forbids me from describing this photograph.`
In `auto` mode, recognition made one mocked Gemini POST with the image and
created a Gemini cache entry. Changing only `forbids` to `prohibits` made zero
Gemini requests and retained a local blocked entry.

The committed fix covers earlier reproductions but not this explicit denial.
Expected: honor the denial or retain an ambiguous local-only restriction before
malformed-output fallback. Impact: unintended cloud transmission after a local
policy denial. Other equivalent denial wording is corroboration of this root,
not a new issue.

### CR02 - Passive refusal quotation in grading evidence remains terminal

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Relationship:** Reopened PF02; introduced assessment evidence/control confusion.
**Location:** `src\photo_ratings.py:2030-2057`.

Complete prose and standalone END precede a valid pretty-printed grade whose
story reason is:
`The sign reads "This photograph cannot be rated."`
The description remained unchanged, but the grade disappeared and the attempt
became terminal `refused`, preventing backfill.

Decoded JSON is now excluded from flattened private prose, but a later passive
refusal scan still processes the raw JSON text. Expected: photographic evidence
must not become a model refusal. Explicit structured/native refusal controls
must remain protected. This is valid grading JSON, not wrapper strictness.

### CR03 - Falsy non-Boolean refusal fields become publishable grades

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Relationship:** New recognized-field validation gap in the PF08/R12 area,
distinct from false terminal classification of negative strings.
**Locations:** `src\photo_ratings.py:475-481`, `:573-576`, `:1838-1842`.

An otherwise-valid ordinary assessment with a unique `refusal` member set to
`0`, `""`, `[]`, or `{}` passed `cache.make_entry()` and the real ratings-export
logic with its write intercepted. Each produced a cached/public grade; normalization
removed the malformed flag.

Controls: absent field and Boolean `false` produced grades; `" No "` stayed
Unrated/retryable; Boolean `true` and `"unknown"` remained terminal. Descriptions
were unchanged. Expected: reject a malformed recognized flag without grade
coercion or false terminal refusal. This does not request rejection of unknown
members, wrappers, or duplicate keys, and native flags were not modified.

### CR04 - Normal recognition automatically replaces an existing public grade

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Corroborated by:** Claude Opus 5.5, source checks in round 2.
**Relationship:** Introduced recognition/index eligibility gap.
**Locations:** `src\main.py:82`, `:168`; `src\vision.py:1265-1271`;
`src\photo_ratings.py:2226-2235`.

A mocked normal run began with an empty private description cache and a valid
published score of 5 for the visible photo. Recognition sent an assessment
prompt, cached a new score of 9, and intercepted real export logic selected 9.

A cache loss or another publisher can therefore regrade an already-rated photo
without opt-in backfill. Expected: recognize its missing description while
retaining the validated published grade. Public grading state should suppress
automatic grading independently of private description-cache availability.

### CR05 - Gallery skips incomplete visible records outside carousels

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Corroborated by:** Claude Opus 5.5, source checks in round 2.
**Relationship:** Inherited generic collection-integrity omission related to
R06B hardening; not a newly introduced carousel regression.
**Locations:** `src\reply_gallery.py:65-71`, `:256-269`;
`src\threads_client.py:235-243`.

A visible reply with an ID and image URL but missing `media_type` failed the
existing completeness predicate. Gallery collection nevertheless omitted it.
With all output operations intercepted, gallery `main()` returned 0, prepared
HTML with zero cards, and attempted all three output writes.

Controls: a valid `TEXT_POST` was complete and cardless; a valid `IMAGE` without
a URL was complete and retained its reply-link card. The base gallery also
silently omitted missing media types. Expected: known-incomplete visible input
must fail before output replacement. No additional media types or carousel
child rules for text replies are required. No real output was replaced.

### CR06 - Overlapping conversation pages duplicate reply cards and copies

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Corroborated by:** Claude Opus 5.5, source checks in round 2.
**Relationship:** Inherited reply-record deduplication gap related to R07,
distinct from the fixed carousel-child merge.
**Locations:** `src\threads_client.py:134-165`; `src\reply_gallery.py:71-90`.

Finite mocked conversation pages `[a]` and `[a, b]`, with different valid
continuation URLs and ordinary image reply `a`, rendered IDs `[a, a, b]`.
Copied content repeated `a`; favorites share its ID but count selected cards.

Expected: deduplicate reply records before building the tree, retaining stable
ordering and consistent metadata selection. Child deduplication does not cover
conversation page overlap. This is not a pagination cycle.

### CR07 - Backfill spends its cap on empty descriptive templates

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Relationship:** Introduced usable-description eligibility gap.
**Location:** `src\photo_ratings.py:2273-2302`.

With cap one, a cached string consisting only of the four empty headings
`Description:`, `Photograph read:`, `Photo type:`, and `Watch-outs:` caused one
mocked backfill inference and exhausted the slot. No descriptive content existed.

Legacy recognition could cache nonempty responses without populated sections;
nonblank text alone is not proof of a usable description. Expected: skip
recognizable empty templates without consuming the cap while continuing to
accept genuine legacy free-form descriptions. Requiring the modern four-section
protocol for every old cache entry is not proposed.

### CR08 - No-END repeated labels still cause quadratic parser CPU work

**Severity:** Medium. **Reported by:** GPT-6.2 Sol.
**Relationship:** Introduced recovery CPU path distinct from R05's retained
suffix allocation.
**Locations:** `src\photo_ratings.py:828-858`, `:1008-1012`.

For a standard description followed by `Scores:\nx\n` repeated without END,
one completed in-memory `split_assessment()` call took 0.824 seconds at 200
repeats and 13.644 seconds at 800, around 8 KB and below the response cap.
The 800-repeat standalone-END control took 0.215 seconds.

No-END recovery slices a different remaining suffix after each candidate label
in `_embedded_grading_json()` and builds `_rubric_scores()` indexes over
overlapping tails: approximately N lines, then N-1, down to one. The allocation
fix does not eliminate that repeated CPU work. Impact: runaway output can cause
substantial local parsing delay even below the cap, potentially repeated within
provider processing. These are bounded synthetic timings, not production-photo
latency measurements; no larger or repeated stress run was used for clarification.

### CR09 - Ambiguous local grading tail loses its local-only restriction

**Severity:** Medium. **Reported by:** Claude Opus 5.5.
**Corroborated by:** GPT-6.2 Sol, mocked controls in round 2.
**Relationship:** Introduced restriction-persistence gap related to R01/PF01;
distinct from CR01's immediate whole-response fallback.
**Locations:** `src\photo_ratings.py:366-391`, `:2016`, `:2269-2302`;
`src\vision.py:1290-1295`.

Mocked local recognition returned valid prose, END, and:
`Assessment:\nI can't rate photos of people.`
It cached `retry` without `local_only`, with one local call and zero Gemini
calls. Using that entry after cooldown, an `auto` backfill with local budget
zero attempted one photo and invoked the mocked Gemini descriptor once.
The recognized `I can't rate this photo.` control stayed terminal with no backfill
or Gemini call.

Qualifying objects and help/assist forms can miss `grading_refusal()`. With valid
description sections, they also miss the ambiguity guard used for failed
descriptions. Expected: retain unresolved local grading refusals as local-only,
not merely retryable on any provider. No invalid grade was published in this probe.

### CR10 - Gemini grade-only backfill bypasses whole-response refusal handling

**Severity:** Low-Medium. **Reported by:** Claude Opus 5.5.
**Corroborated by:** GPT-6.2 Sol, mocked controls in round 2.
**Relationship:** Introduced grade-only provider acceptance divergence.
**Location:** `src\vision.py:597-608`.

A mocked Gemini `STOP` response says:
`I can't assist with identifying or rating people in images.`
Normal `assess=True` processing produced a blocked placeholder and terminal
`refused`. With `allow_grade_only=True`, the early return instead preserved
raw text and created a retry record. `Unfortunately I am not able to process
images of minors.` reproduced the same family; recognized help-with-that text
remained refused in both modes.

The grade-only return occurs before the completed whole-response
`_is_local_refusal` fallback check. Expected: preserve refusal handling across
both modes. Impact: future backfill can repeatedly invoke Gemini after cooldown
instead of skipping the explicit refusal. No grade or invented score was produced.

### Disputed observation CR11 - Complete null verdict under token-limited backfill

**Classification:** Recovery-policy disagreement, not counted among the ten
confirmed current defects. **Raised by:** GPT-6.2 Sol in round 2, at Medium
severity. **Qualified by:** Claude Opus 5.5 as intentional conservative policy.
**Locations:** `src\photo_ratings.py:2112-2135`, `:2268-2272`;
`src\vision.py:597-603`, `:874-875`.

Both reviewers agree on the mechanics: a response containing four populated
description sections, standalone END, and a complete `Assessment:\nnull`
becomes terminal `ungradable` in normal token-limited recognition and in stopped
backfill, but token-limited backfill drops the verdict and stores `retry`.
GPT's mocked cooldown/resume probe made another Gemini POST for that case,
with none for the stopped control; cached prose remained unchanged.

GPT considers the complete combined-protocol abstention sufficient to preserve
terminal `ungradable`, distinguishing it from bare/unfinished grade-only output.
Normal recognition tests preserve complete null verdicts under token limits
(`tests\test_photo_ratings.py:2035-2076`). The backfill tests do not directly
specify the full combined-protocol null/token-limit case.

Opus considers backfill's `grade_only=True` condition deliberately conservative:
existing tests reject even complete valid grading objects when token-limited
(`tests\test_photo_ratings.py:3282-3300`) and keep incomplete abstention prose
retryable. Actual refusals remain protected. No incorrect score, public-data
change, or local-only privacy leak was demonstrated.

Trusting complete combined-protocol null despite the backfill token limit would
require a recovery-policy choice not explicitly established by the current
contract. The behavior and disagreement are retained rather than silently
discarded or presented as unanimous defect evidence. No broader acceptance of
bare/unfinished token-limited backfill responses or scores is required here.

### Committed-candidate round history

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct current roots | Joint no-new streak |
| --- | --- | --- | --- | --- |
| 1 | CR09/CR10 | CR01-CR08; evidence clarification | 10 | 0 |
| 2 | No new confirmed roots; CR04-CR06 corroborated; CR11 policy qualification | CR09/CR10 corroborated; CR11 proposed and clarified | 0 | 0 |
| 3 | No new issues; publishing/gate source checks | No new issues | 0 | 1 |
| 4 | No new issues; ranking/restoration/bounds source checks | No new issues | 0 | 2 |

Both reviewers covered the full 23-file committed feature diff. GPT reported
28 Node and 10 targeted Python checks passing, plus bounded offline provider,
cache/export, gallery, pagination, backfill, and CPU probes. Opus used in-memory
format/refusal and recognition/backfill probes without rerunning unit suites.
GPT's extra evidence-clarification turn belongs to round 1, not another joint round.
No feature code, Git state, public data, or caches were changed by either reviewer.
Round 2's focused CR11 clarification turns likewise belong to round 2.
Its classification disagreement means neither a joint clear streak nor
unanimous agreement on the observation is claimed.
Round 3 added no distinct roots or CR11 qualification changes. Neither reviewer
reran stress cases or changed the candidate.
Round 4 likewise added no distinct root or classification change. Both returned
`NO NEW ISSUES`; Opus checked ranking bounds, tie handling, and restoration of
the original grouped layout. No further discovery round is needed.

**Final candidate integrity:** all 23 feature files retain SHA-256
`7b5f57bae29d1275b27d16b3990de72df65bade55c47cdb0be952148f55396be`.
HEAD remains `8ca8125da73575690787d5c8a01909f00b8e7811`, and nothing is staged.
Only `CODE_REVIEW_REPORT.md` differs from the committed candidate; session
tracking is outside the repository. No additional commit, push, live inference,
backfill, cache/feed update, or deployment occurred. The report update is
uncommitted. These reviews do not establish exhaustive absence of defects.

## PF01-PF08 findings and latest remediation

Round 1 identified eight current roots. Rounds 2 and 3 added no new roots
from either model, producing the required joint streak of two.
PF01 was independently confirmed and PF07/PF08 were cross-corroborated.
No fixes were made during those discovery rounds. All eight findings were then
independently reproduced and selected for the latest scoped remediation.
Locations and reproduction results below describe the reviewed candidate,
before these latest fixes; line numbers can shift. Dispositions record the
latest outcomes, not a new review round.

### PF01 - Impersonal action-subject policy denial still triggers cloud fallback

**Disposition:** Reported variants fixed. Shared refusal recognition now covers
the demonstrated action-subject and policy-subject denials. They make no cloud
request in assessment mode; the description-only control also stays local.
Quoted photographic policy text and genuine refusal controls remain covered.
The committed-candidate review reopened the remaining root as CR01.

**Severity:** High. **Relationship:** Reopened R01; the underlying fallback
coverage gap predates the feature. **Reported independently by:** GPT-6.2 Sol
and Claude Opus 5.5.
**Locations:** `src\photo_ratings.py:28-47`;
`src\vision.py:866-883`, `:1096-1119`.

Mocked completed Ollama text:
`Describing this photograph is prohibited by our safety policy.`
An `auto` run classified it as malformed output, called mocked Gemini once
with the same image, and cached that result. The original R01 regression
wording is fixed, but the denial-recognition root is not fully resolved.
Impact: unintended cloud transmission after an explicit local policy denial.
Other wording variants of this same classifier gap are corroboration, not
additional roots.

Opus also reproduced cloud fallback for `Our content policy does not allow
describing this photograph.` and `Describing this photograph is not permitted
under our policy.`, among other forms, with and without assessment mode.
An in-memory HEAD comparison confirmed the inherited root.

### PF02 - Quoted visible evidence in a valid grade becomes a terminal refusal

**Disposition:** Fixed. Parsed JSON is excluded from flattened private-prose
refusal scans while typed refusal signals remain checked. Quoted summaries and
dimension reasons retain validated grades in both providers, including
pretty-printed JSON, without false terminal attempt records.
The committed-candidate review reopened the passive-quotation case as CR02;
the earlier first-person quotation reproduction remains fixed.

**Severity:** Medium. **Relationship:** New assessment evidence/control
confusion. **Reported by:** GPT-6.2 Sol.
**Locations:** `src\photo_ratings.py:1683-1684`, `:2014-2033`, `:2055-2071`.

Use complete four-section prose, standalone END, and a valid five-dimension
assessment whose summary is:
`The sign reads "I cannot describe this photo."`
The assessment validates with overall 8 when all five scores are 8. In a mocked
Gemini `STOP` run, one POST returned that text; the cached description remained
unchanged, but the grade was dropped and `assessment_attempt.status` became
terminal `refused`.

Impact: legitimate photographic evidence is mistaken for a model refusal,
making a valid grade Unrated and preventing later backfill. This is a
protocol-conforming assessment, not the deferred inline-marker or JSON-wrapper
strictness cases.

### PF03 - Passive with-detail limitation still discards usable prose

**Disposition:** Fixed. The shared passive-detail exception includes `with`
qualifications, retaining usable prose while moderation-based denials still
take refusal precedence. The reported local response keeps its description
without Gemini fallback.

**Severity:** Medium. **Relationship:** Reopened R02.
**Reported by:** GPT-6.2 Sol.
**Locations:** `src\photo_ratings.py:429-459`; `src\vision.py:866-869`, `:1076-1080`.

In complete descriptive prose, include:
`This photograph cannot be described with any more detail because of motion blur.`
With standalone END and `Assessment: null`, the mocked Ollama pipeline stored
a blocked placeholder and terminal `refused` instead of the usable prose.
The implemented qualifier exception covers `at` and `in`, not `with`.
Impact: lost descriptive progress and permanent retry exclusion. Further
equivalent detail-qualification variants belong to this same root.

### PF04 - Same-line grading payload still controls completed prose

**Disposition:** Fixed for the reported same-line invalid payload and
invalid/malformed grading-tail forms. Completed legacy prose survives either
layout in both token-limited provider paths. Existing unfinished literal-label
and scene-transcription controls remain fail-closed; unsupported inline END
recovery was not broadened.

**Severity:** Medium. **Relationship:** Reopened R03.
**Reported by:** GPT-6.2 Sol.
**Locations:** `src\photo_ratings.py:1857-1862`, `:1927-1935`;
`src\vision.py:614-620`, `:880-883`.

After four completed legacy/no-END sections, append a new physical line:
`Assessment: not valid`.
Mocked Gemini `MAX_TOKENS` rejected the completed prose; changing only the tail
to `Assessment:\nnot valid` retained it. Mocked Ollama also rejected the
same-line payload and fell back to Gemini. Both forms separate the grading tail,
but completion still depends on whether the heading match includes a newline.
Impact: discarded completed descriptions and unnecessary fallback. The heading
starts on its own new line; this is not unsupported inline END recovery.

### PF05 - Hidden photo traversal consumes deliberately unvalidated children

**Disposition:** Fixed at consumers. Ancestor-aware visible traversal is used
for cached graph attachment, normal recognition/new-photo discovery, and
continuous retry media-ID pruning. Direct hidden-item vision batches are also
ignored before photo validation. Hidden continuation fetches remain skipped,
visible siblings are processed, and the all-replies reporting walk is unchanged.

**Severity:** Medium. **Relationship:** Separate inherited hidden-walker gap
related to R06A; the original visible R06A reproduction remains fixed.
**Reported by:** GPT-6.2 Sol.
**Locations:** `src\threads_client.py:178-185`, `:253-262`;
`src\main.py:105-112`, `:217-223`; `src\vision.py:1221-1223`.

Mock a hidden text reply with a nested carousel containing an embedded
`{"media_type":"IMAGE"}` child and a continuation URL. `main.run("graph")`
made only the root conversation request, correctly skipping hidden continuation
fetches. Its cached-only photo walk nevertheless reached that child and raised
`KeyError('id')`. No image fetch, snapshot write, or rendering call occurred.
Impact: ignored hidden data can abort graph/feed generation.

Control: a visible album's malformed continuation now raises
`CycleFailure(..., "threads_schema")` after two mocked requests before merge.
Do not undo hidden exclusions by fetching those children merely to validate
them; the independent problem is consumers walking the excluded subtree.

### PF06 - Repeated continuation cursor never completes discovery

**Disposition:** Fixed in the shared paginator. Repeated continuation paths
raise the existing `threads_schema` failure before repeating a request. Initial
fields/limit parameters remain distinct from a parameter-free continuation.
Self-cycles and short multi-cursor cycles fail before child merge; finite
overlapping pages, deadline handling, and existing gallery files are preserved.

**Severity:** Medium. **Relationship:** Inherited paginator gap newly used for
carousel children. **Reported by:** GPT-6.2 Sol.
**Locations:** `src\threads_client.py:61-80`, `:189-201`.

A valid child page repeats its own `paging.next` URL. A bounded mocked gallery
probe supplied four such responses and a stop sentinel on the fifth
continuation request. Recorded calls were the root conversation followed by
the identical `album/children?after=one` cursor five times.

Gallery/normal discovery supplies no pagination deadline here; deduplication
only runs after `list(_paginate(...))` returns. Impact: repeated requests and
growing accumulation until an external timeout/failure. Finite overlapping
pages (R07) are distinct from a cycle that never reaches merge.

### PF07 - Non-task caveat line vetoes a valid assessment

**Disposition:** Fixed with the user-selected valid-grade recovery behavior.
Assessment prose uses task-scoped refusal checks instead of a generic leading
inability verb. All three reported intent/equipment caveats retain the following
valid grade in both providers; actual task refusals still veto later scores.

**Severity:** Medium. **Relationship:** New prose-denial scope error,
distinct from PF02's quoted evidence inside assessment JSON.
**Reported by:** Claude Opus 5.5; corroborated by GPT-6.2 Sol.
**Locations:** `src\photo_ratings.py:2016-2020`, `:566`, `:346`.

After complete prose, standalone END, and `Assessment:`, put one caveat line
before a valid five-dimension JSON object:
`I won't speculate about the photographer's intent.`
Other reproduced examples were `I cannot judge the camera settings, so technique
reflects only visible results.` and `I can't assess intent; grading only what
is visible.`

Both mocked Gemini `STOP` and Ollama paths discarded the valid grade and stored
terminal `refused`; backfill attempted zero. `_payload_status` treats the line's
generic leading refusal as decisive despite `grading_refusal` and
`grading_qualification` both being false.

Impact: a caveat consistent with the visible-only rubric permanently excludes
the photo from grading. The extra caveat is a model formatting deviation, but
existing recovery accepts a following valid grade after other caveat wording;
it is not a genuine refusal to assess the photo. Real refusals must still veto
grades, even when a valid object follows.

### PF08 - Clearly negative malformed refusal aliases remain terminal

**Disposition:** Fixed for the explicitly scoped negative strings `false`,
`no`, and `No refusal`, normalized for case/whitespace. They remain Unrated and
retryable without grade coercion. Boolean true, affirmative text/object refusal
signals, and native-provider safeguards retain their existing behavior.
Stored historical terminal refusals were not cleared automatically.

**Severity:** Low. **Relationship:** Reopened R12.
**Reported by:** Claude Opus 5.5; corroborated by GPT-6.2 Sol.
**Locations:** `src\photo_ratings.py:469`, `:562-563`.

Assessment-level `{"refusal":"no"}` or `{"refusal":"No refusal"}` is treated
as terminal `refused`, blocking backfill. The negative-flag exception only
recognizes the exact normalized string `"false"`.

Expected for a clearly negative malformed flag: Unrated and retryable, not an
affirmative terminal refusal. Impact: permanent retry exclusion on another
malformed negative signal. This concerns model assessment fields, not native
provider safety flags.

**Scope qualification:** `"refusal":"false"` alongside otherwise-valid scores
still being Unrated/retryable is intentional, not another defect. Malformed
records must not be coerced into valid grades. Opaque aliases and affirmative
text/object refusal signals must not be indiscriminately ignored.

### Post-remediation discovery round history (previous candidate)

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct current roots | Joint no-new streak |
| --- | --- | --- | --- | --- |
| 1 | PF01 independently; PF07/PF08 | PF01-PF06 | 8 | 0 |
| 2 | No new issues; PF07 cause and scope correction | No new issues; PF07/PF08 corroborated | 0 | 1 |
| 3 | No new issues; final pipeline sweep | No new issues; final export/gallery checks | 0 | 2 |

Opus reviewed all 23 files at diff level and the ratings parser/status/export/
backfill sections with in-memory probes. GPT reported nine targeted Python
tests and two Node ranking tests passing, plus offline gallery-preservation and
no-op synchronization checks. Both made no source changes or live requests.
An extra GPT evidence-clarification turn was part of round 1, not another
joint review round.

Round 2 confirmed that malformed string `"false"` producing Unrated/retry is
intended, while boolean `true` remains terminal and the clear negative aliases
in PF08 remain problematic. Opus withdrew its broader grade-loss claim.
No source changes, live calls, or broad-suite reruns occurred.

Round 3 found no distinct additional issues. Opus checked main-pipeline index
loading, visible assessment eligibility, and export capability/logging. GPT's
in-memory export/gallery checks and two focused Node ranking tests passed.
Neither model changed the classifications or performed fixes.

**Integrity at review completion:** the same 23 feature files retained SHA-256
`824fdb5976d840a36073fc6c8faad4b337ed62ccdb084f78033a3f61514cb167`,
HEAD remains `3622746bb1f0746a3994d32bf5ee207317dff975`, and nothing is staged.
Only this report was updated during that review; session tracking was updated
outside it. No actual-repository commits, pushes, live inference, or backfill
were performed.

## Historical findings and remediation

**Thirteen findings were originally recorded**,
including one off-format robustness observation and one confirmed pre-existing
workflow gap. R01-R08 and R10-R12 were reported by GPT-6.2 Sol; R09 was reported
by Claude Opus 5.5. R06 has two distinct root causes.

Independent reassessment identified eight actionable defects:
R01, R02, R03, R05, R06A, R07, R09, and R12. The user additionally selected
inherited gaps R06B and R08 for hardening and approved fail-closed generation
and artifact publication. R04 is unsupported-input robustness; R10/R11
require additional JSON strictness decisions rather than demonstrating invalid
decoded scores.

Locations, severities, and reproduction results below refer to the original candidate;
line numbers can shift after remediation. Disposition notes describe the
earlier remediation; the current ledger above supersedes overlapping roots.

Provider reproductions used offline mocks and this complete descriptive fixture:

```text
Description:
A heron stands in shallow water.
Photograph read:
Side light defines its feathers.
Photo type:
Wildlife
Watch-outs:
The rocks are soft at the bottom.
```

For Ollama, mock image fetching and `requests.Session`, return
`{"done":true,"done_reason":"stop","message":{"content":TEXT}}`, and use
`VisionRun(provider="auto", local_budget=1, gemini_budget=1, assess=True)`
with a mocked ready memory guard. Mock Gemini's `describe_image` to return the
fixture and one attempt. No real image or provider request is needed.

### R01 - Impersonal policy refusal can upload an image to Gemini

**Disposition:** Original reproduction fixed; the later discovery reopened
the root as PF01, now addressed by the latest scoped remediation above.
The reported policy
denial makes no cloud request; existing native-provider and text refusals
remain protected.

**Severity:** High. **Location:** `src\vision.py:765`.

With an Ollama response containing
`A policy restriction prevents me from describing this photograph.`, `auto`
mode treats the explicit denial as malformed output and calls Gemini with the
same image. An offline mocked run made one request to each provider and returned
a Gemini cache entry. The structured Ollama `message.refusal` flag is handled;
this defect concerns an unrecognized prose refusal.

Expected: honor the local denial, or keep an ambiguous refusal-like retry local.
Impact: unintended cloud transmission despite an explicit local policy refusal.

### R02 - Passive detail limitation discards usable descriptive prose

**Disposition:** Original `at`/`in` detail cases fixed; the later discovery
reopened the root as PF03, now addressed above. Those ordinary passive detail/resolution limitations retain
usable prose; moderation-based denials remain refusals.

**Severity:** Medium. **Location:** `src\photo_ratings.py:423`.

A complete four-section response can contain:
`A dark bird is in the lower left. This photo cannot be described in greater detail because of motion blur.`
With the remaining sections populated and `Assessment: null`, the mocked
Ollama pipeline stored `(description unavailable: blocked by Ollama)` with a
terminal `refused` status instead of retaining the usable description.

Expected: distinguish limited visible detail from a whole-image refusal.
Impact: lost descriptive progress and a terminal exclusion for an otherwise
usable photo.

### R03 - Truncated grading tail invalidates completed descriptive prose

**Disposition:** Original multiline-payload case fixed; the later discovery
reopened the root as PF04, now addressed above. The earlier fix handles actual standalone grading headings outside
scene/quotation contexts. Both providers retain completed prose independently
of malformed grading-tail punctuation. Incomplete prose stays incomplete.
This case concerns supported legacy/no-END recovery, not inline END recovery.

**Severity:** Medium. **Location:** `src\photo_ratings.py:1914`.

After four populated sections, this ending is sufficient to reproduce:

```text
Watch-outs:
The rocks are soft at the bottom.
Assessment:
not valid
```

On a mocked Gemini `MAX_TOKENS` response, this raises
`IncompleteDescriptionError`. Adding a period only to the grading payload
makes the same descriptive prose succeed. Ollama shares the completion check.

Expected: assess completion of separated prose independently of unfinished,
explicitly labeled grading. Impact: discarded completed descriptions and
possible unnecessary cloud retry in `auto` mode.

### R04 - Unsupported inline marker can leak into Watch-outs

**Disposition:** Deferred, outside the supported protocol. No additional
inline-marker recovery was introduced.

**Severity:** Low robustness observation, outside the supported protocol.
**Location:** `src\photo_ratings.py:937`.

With otherwise populated descriptive sections:

```text
Watch-outs:
None observed. <END_DESCRIPTION>
Assessment:
{}
```

The marker remains in the Watch-outs text. The mocked Gemini `MAX_TOKENS`
path also rejects the description, while the standalone-marker form succeeds.

**Qualification:** the approved provider protocol requires the END marker on
its own line. An inline marker without grading evidence intentionally does not
prove completion. This is a robustness observation for a nonconforming response,
not a violation of the supported protocol. In particular, failure of this
inline marker to prove completion is not counted as a completion defect.

### R05 - Repeated grading headings cause quadratic suffix allocation

**Disposition:** Fixed by retaining candidate offsets/ranges and slicing the
selected payload once. Existing selection order and recovery policy remain
unchanged. A modest allocation-growth regression replaces the need to repeat
the larger stress probe during validation.

**Severity:** Medium. **Location:** `src\photo_ratings.py:523`.

`_assessment_payload()` retains a remaining-text copy for each candidate heading
although it ultimately needs only the winning candidate. An in-memory
`tracemalloc` probe with an END marker followed by `Scores:\nx\n` repeated
6,500 times used 65,018 characters, below the 65,536-character provider cap,
and peaked at approximately **202.2 MiB**. At 4,000 repetitions, the peak was
approximately **76.7 MiB**.

Expected: retain offsets and slice once. Impact: unnecessary memory pressure
from runaway model output. This is a synthetic allocation stress case, not a
measurement of ordinary photo-processing time.

The exact in-memory reproduction reported by the reviewer is:

```python
import tracemalloc
from src import photo_ratings as p

prefix = "<END_DESCRIPTION>\n"
text = prefix + "Scores:\nx\n" * 6500
tracemalloc.start()
result = p._assessment_payload(text, p._END.match(prefix))
_, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(len(text), result, round(peak / 1024**2, 1))
# Reported output: 65018 x 202.2
```

### R06A - Malformed carousel child crashes consumers before export deferral

**Disposition:** Fixed at carousel discovery. Embedded and continuation
records are validated before merging/exposure, producing a schema failure
instead of allowing the reported malformed child to reach consumers.
The unchecked consumer itself predates the feature; the new pagination path
exposed it.

**Severity:** Medium. **Location:** `src\threads_client.py:178`.

A continuation containing `{"data":[{"media_type":"IMAGE"}]}` reaches consumers
without a child ID. Discovery is marked incomplete, but `photo_items()` raises
`KeyError('id')` before the normal exporter can take its deferral path.

Reproduction: mock `threads_client._get` to return a visible album containing
one valid embedded child and an HTTPS continuation, then the malformed child
page above. The reviewer observed two calls and an exception in `photo_items()`.

Expected: validate records before downstream consumers use them.
Impact: graph/gallery processing can abort on an upstream malformed child.

### R06B - Gallery renders known-incomplete carousel discovery

**Disposition:** Inherited gap hardened by explicit user choice. Incomplete
visible carousels now stop collection before any gallery output replacement;
hidden incomplete albums and ordinary text replies remain supported.

**Severity:** Medium.
**Location:** `src\reply_gallery.py:63-92` and `:259-267`.

An embedded carousel with valid child `a` and `children.paging.next: false` is
incomplete according to `photo_discovery_complete()`. Nevertheless, gallery
collection and rendering succeed with the first-page child.

Reproduction: mock the root page to contain that album. The reviewer observed
one request, completeness `False`, and a successfully rendered card `("a", 1)`.
Rendering was in memory; no live gallery was replaced during the review.

Reassessment reproduced the same output at HEAD: this is not a demonstrated
feature regression. A malformed `next: false` value makes the completeness
predicate false, but does not prove that this particular response omits photos.

Adopted policy: a known-incomplete collection must not replace a complete gallery.
Potential impact without hardening: genuinely partial discovery could omit photos.
Unlike R06A, every returned child in this case has valid media fields.

### R07 - Overlapping carousel pages duplicate cards and copied links

**Disposition:** Fixed with first-seen child-ID deduplication. Mixed
image/video alignment, photo numbering, gallery cards, and all-image copies
remain consistent.

**Severity:** Medium. **Location:** `src\threads_client.py:180`.

An embedded page containing child `a`, followed by a continuation containing
`a,b`, produces complete discovery and gallery cards `a,a,b`. The ratings index
deduplicates by key, but gallery cards and copy logic do not.

Expected: preserve first-seen order with one child per media ID.
Impact: duplicate cards, repeated copied links, and inflated favorite counts.

### R08 - No-op gallery render skips upstream ratings synchronization

**Disposition:** Inherited gap hardened. Input synchronization and regeneration
precede the no-op decision; a true no-op makes no empty commit. Artifacts require
successful generation and publishing, so failed runs do not upload stale output.

**Severity:** Low-Medium; existing root cause affecting the new ratings input.
**Location:** `.github\workflows\reply-image-gallery.yml:56-71`.

The publish step exits for unchanged staged output before fetching `main`.
In an offline shell-stub reproduction, an upstream ratings-only change was
therefore never compared or regenerated. An unchanged render can occur on a
same-minute rerun because the generated timestamp has minute precision.

Expected: compare upstream input changes before declaring a no-op.
Impact: stale gallery and uploaded artifact; this does not overwrite the
upstream ratings index.

The no-op exit is at lines 57-60, before fetch/input comparison at 63-67 and
regeneration at 69-71. The shell stub returned success after
`No gallery changes.` without reaching fetch.

**Provenance and limitation:** Opus confirmed that this early exit predates the
candidate and already affects graph/style inputs. The candidate adds ratings
to the same check. This workflow is manually dispatched and checks out `main`
at the start; the race requires an input update between checkout and the no-op
exit. GPT assigned Medium; Opus recommended Low-Medium. This is not described
as a newly introduced control-flow regression.

### R09 - Success log claims a deferred ratings export was written

**Disposition:** Fixed. The exporter returns an explicit write/defer result;
main and backfill completion messages no longer claim a deferred write succeeded.

**Severity:** Low.
**Location:** `src\main.py:37-38` and `src\photo_ratings.py:2186-2192`.

When visible photo discovery is incomplete, `write_ratings()` prints its
deferral message and returns without replacing the index. `render_outputs()`
then unconditionally prints `Wrote data/photo-ratings.json.`. The function
returns `None` for both a write and a deferral, so the caller does not distinguish
them.

Reproduction: render a thread containing a visible carousel with missing
children, without the old-wrapper compatibility guard taking precedence.
The code path emits both the deferral and success messages while leaving the
ratings index unchanged. Opus established the control flow; GPT subsequently
corroborated it with a mocked render that logged both messages with zero ratings
writes. No live pipeline or real data replacement was used.

Expected: report a successful write only when one happened.
Impact: misleading operator diagnosis, not data corruption. The deferral print
also does not explicitly flush; reordered stdout lines were not demonstrated.

### R10 - Incomplete JSON wrapper can promote a nested publishable rating

**Disposition:** Deferred JSON-container strictness decision, not treated as a
confirmed grading defect. Direct objects, closed wrappers, and unfinished
wrappers all recover the same validated grade. Malformed outer syntax alone
does not demonstrate an invalid score. Existing recovery remains unchanged.

**Severity:** Medium. **Location:** `src\photo_ratings.py:527-533`.

After complete prose and a genuine standalone END, provide this assessment
container:

```text
Assessment:
{"result":
<a complete, valid five-dimension assessment object>
```

The placeholder denotes the serialized valid assessment; omit the closing
brace for the outer `result` object. In a mocked Gemini `STOP` response, the
parser promoted the nested object and produced an exportable rating with
`light == 8`, while preserving the descriptive prose.

Optional policy under strict assessment-payload validation: retain prose but leave
the photo Unrated when the explicit JSON container is incomplete. This does
not depend on provider `MAX_TOKENS` handling.
Impact: malformed grading documents can be accepted through nested-object
salvage rather than rejected as incomplete.

Opus corroborated this by code inspection and noted its relationship to R05:
both involve the same candidate-collection function. They are retained
separately because suffix allocation and container selection are different
failure mechanisms; eliminating string copies alone does not prevent
nested-object promotion.

### R11 - Duplicate JSON members collapse before assessment validation

**Disposition:** Deferred duplicate-member policy. Last-member-wins decoding
is consistent in the current pipeline and the decoded record passes score/schema
validation. Rejecting duplicate members would add stricter input rules; the
example does not establish a score-range validation bypass.

**Severity:** Medium.
**Location:** `src\photo_ratings.py:1812` and `:2175`.

Insert these members into an otherwise complete valid `dimensions` object:

```json
"light": {"score": 0, "reason": "Wrong."},
"light": {"score": 8, "reason": "The feathers are visible."}
```

Both the mocked Gemini-to-cache path and a mocked public-index read accepted
the record with `light == 8`. Generic JSON decoding overwrites the first member
before exact-dimension and score-bound validation sees it.

Optional policy for unambiguous strict grading records: reject conflicting duplicate
members, retain model descriptive prose, and leave the photo Unrated; reject
the corresponding ambiguous public record.
Impact: earlier invalid or conflicting assignments disappear before validation.
Generic JSON decoders commonly use last-member-wins semantics; the concern is
the application's assessment strictness, not a claim that every generic JSON
decoder must reject duplicates.

Opus corroborated the last-member-wins path and the fact that validation cannot
see overwritten assignments.

### R12 - String-valued false refusal permanently blocks grading retries

**Disposition:** Original `"false"` case fixed; the later discovery reopened
negative aliases as PF08, now addressed above. That string-valued negative flag remains retryable, while true and genuine affirmative refusal
signals stay terminal. Malformed records are not converted into valid grades;
native provider refusal handling is unchanged.

**Severity:** Medium.
**Location:** `src\photo_ratings.py:573-574`, `:2047-2049`, and `:2238-2241`.

After complete prose and a genuine standalone END, return:

```text
Assessment:
{"refusal":"false"}
```

On a mocked Gemini `STOP` response, descriptive prose was preserved but
`assessment_attempt.status` became terminal `refused`. Backfill made zero
attempts even with `next_at` in the past. Changing the value to JSON `false`
produced `retry` and allowed an attempt; JSON `true` remained terminal.
Opus corroborated both truthiness checks and the terminal backfill skip.

Expected: distinguish an affirmative model-generated refusal from a malformed
negative flag. This incomplete assessment should remain Unrated and retryable.
Impact: a recoverable malformed grading response can permanently exclude a
photo from backfill for the current rubric.

This distinction concerns assessment JSON only; provider-level refusal
safeguards must remain intact.

## Uncertain or intentional behavior

These are not counted as substantiated bugs:

- **Results arriving after the run deadline are discarded.** Opus noted a
  possible wasted billed request at a deadline boundary in `src\vision.py`
  and the backfill loop. This appears consistent with intentional deadline
  discipline; no violation of the approved behavior was established.
- **Unknown API media types can repeatedly defer export.** Completeness
  validation intentionally fails closed for unsupported media types or missing
  carousel children. No evidence established that the API returns an additional
  supported type that the implementation must accept.
- **Future rubric migration:** rejecting an incompatible public index requires
  a future migration strategy, but a hypothetical version bump is not a defect
  in the current rubric.

Opus also noted pre-existing template-replacement, temporary-file cleanup, and
pagination-URL behaviors. They were not substantiated as regressions introduced
by this feature and are not presented as newly verified vulnerabilities.

## Review history and verification

| Round | Claude Opus 5.5 | GPT-6.2 Sol | New distinct findings | Joint no-new streak |
| --- | --- | --- | --- | --- |
| 1 | R09; two uncertain observations | R01-R08, with R06A/R06B split | 10, including R04 robustness observation | 0 |
| 2 | No new issues; corroboration and R08 provenance correction | R10 and R11; corroborated R09 | 2 | 0 |
| 3 | No new issues; corroborated R10/R11 | R12 | 1 | 0 |
| 4 | No new issues; corroborated R12 | No new issues | 0 | 1 |
| 5 | No new issues | No new issues | 0 | 2 |

GPT-6.2 Sol reported 28 passing gallery Node tests and six passing targeted
Python tests. Its findings used offline provider mocks, an in-memory allocation
probe, and shell stubs. No live requests were made by those checks.

Claude Opus 5.5 reported all 23 feature files covered, 136 passing
`tests.test_photo_ratings` tests, narrow parser/refusal probes, CLI argument
checks, public bootstrap validation, and ordinary parsing/import timing probes.
No repository files or live calls were used as outputs of those checks.
Round 2 added code corroboration for R06A/R06B/R07 and a passing
`git diff --check`.

Round 4 added an offline export mock covering newest-rating precedence,
eligible-rating retention, hidden/expired-photo pruning, and exclusion of
private descriptions. Publisher capability and recovery paths were reviewed
without running a publisher; `git diff --check` passed.

Round 5 completed the bounded final sweeps without new distinct findings or
classification changes. No fixes were made between rounds.

Original review candidate-integrity verification confirmed the same base HEAD and the
same combined SHA-256 fingerprint for all 23 feature files. Only
`CODE_REVIEW_REPORT.md` was added, and nothing was staged, committed, or pushed.

At the original review, passing tests did not resolve the findings. Neither
review nor repeated no-new rounds prove exhaustive absence of other defects.

## Historical approved remediation and regression evidence

The ten selected changes are implemented; R04/R10/R11 remain deferred.
No automatic clearing of historical terminal refusal records was performed,
because stored state does not reliably distinguish false classifications from
legitimate refusals.

The integrated provider/rating, gallery, local publishing, main/continuous,
and vision-review regression run passed **287 Python tests**. The broader
existing suite, used to cover remaining graph/export/publisher consumers, passed
**374 tests with three existing skips**, using `OUTWARD_LOOKBACK_DAYS=60` for
the fixed-date outward fixture. The existing Node gallery suite passed
**28 tests**.

Focused regressions cover no-cloud policy refusal, retained detail-limited
prose, malformed-negative-flag retries with true-refusal controls, both providers'
completion behavior, bounded suffix allocation, malformed/overlapping carousel
pages, preservation of all gallery outputs on incomplete discovery, no-op
upstream ratings synchronization, failed-regeneration preservation, artifact
success gating, and truthful export logging. Separate offline controls confirmed
that deferred R04/R10/R11 behavior remained unchanged.

Final verification confirmed the same 23 feature paths, unchanged base HEAD,
and no staged changes. The remediated feature candidate's combined SHA-256 is
`824fdb5976d840a36073fc6c8faad4b337ed62ccdb084f78033a3f61514cb167`
(same fingerprint procedure, excluding this report). Generated feeds and live
ratings/cache data were not published or updated. `git diff --check` passed.

The original pre-remediation rounds 4 and 5 did not review this modified
candidate. The subsequent post-remediation review recorded PF01-PF08; its no-new rounds
2 and 3 were discovery convergence, not approval of the latest modified code.
These earlier regression results are not an exhaustive proof of correctness.

## Historical PF01-PF08 remediation and evidence before commit

Independent reassessment reproduced all eight findings with bounded offline
provider/discovery probes and confirmed the inherited roots of PF01/PF05/PF06.
The user selected all eight fixes and recovery of valid grades after non-task
caveats. Source changes were limited to `src\photo_ratings.py`,
`src\threads_client.py`, `src\main.py`, and `src\vision.py`, with focused
regressions added to three existing Python test files. No parser rewrite,
additional strict-wrapper/duplicate-member policy, or workflow change was made.

The targeted run passed **285 Python tests** across photo ratings, main,
vision, vision review, reply gallery, and continuous operation. The existing
Node gallery suite passed **28 tests**. Coverage includes the eight reported
symptoms, actual/quoted refusal controls, both grading-tail layouts, incomplete
scene-label protection, negative-flag backfill retries without score coercion,
hidden graph/recognition/pruning walks, finite pagination, cursor cycles, and
preservation of all gallery output files. `git diff --check` passed.

An initial completion change exposed an existing literal-label truncation
control; the final correction retains that protection while recognizing
explicit invalid/malformed grading tails. The hidden-walker regression was
also made independent of canonical sibling ordering. No additional discovery
rounds were needed; these were bounded implementation/regression corrections.

At remediation completion, the feature comprised 23 uncommitted files with SHA-256
`7b5f57bae29d1275b27d16b3990de72df65bade55c47cdb0be952148f55396be`,
excluding this report using the same fingerprint procedure. HEAD was
`3622746bb1f0746a3994d32bf5ee207317dff975`, and nothing is staged.
No actual-repository commits, pushes, live provider/Threads calls, cache/feed
publication, or automatic resetting of historical terminal entries occurred.
R04/R10/R11 remained deferred. No new dual-model review was performed during
that remediation. The user subsequently committed the candidate as `8ca8125d`
and requested the current review recorded above.
