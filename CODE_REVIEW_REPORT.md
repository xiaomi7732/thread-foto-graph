# Photography assessment and gallery ranking: review report

## Status and scope

**Approved CR01-CR10 remediation complete.** Independent offline reassessment
reproduced all ten findings before implementation. The user selected all ten,
including inherited gaps, first-seen reply order with latest-fetched metadata,
and conservative token-limit retries with CR11 deferred. The approved fixes
change five existing source files and three existing test files; this report
records the outcomes. The 23-file feature candidate, excluding this report,
has SHA-256
`6c450516fddfab252a97cfbd79611e7b3c57447bc1b6ea93650127b05475e92f`.
All 297 targeted Python tests and 28 existing Node gallery tests pass.
HEAD remains `8ca8125da73575690787d5c8a01909f00b8e7811`; the changes are
uncommitted and unstaged. No push, live inference/backfill, cache/feed
publication, deployment, or new dual-model review occurred.

### Current CR dispositions

| Finding | Disposition and verified outcome |
| --- | --- |
| CR01 | Addressed. Policy/action denials using prevents/prohibits/forbids are terminal locally and make no Gemini request. Inherited/reopened provenance remains recorded below. |
| CR02 | Addressed. Passive quotations in decoded grading evidence survive both providers. Raw JSON bytes are not treated as model-control prose; decoded genuine unquoted passive denials and affirmative refusal flags still veto grades. |
| CR03 | Addressed. Present `refusal` fields require Boolean typing. Falsy malformed flags, including zero/empty containers/null, remain Unrated/retryable and never enter the public index. False permits grading; affirmative/native refusals remain honored. |
| CR04 | Addressed. A missing private description is recognized without requesting/replacing a valid published grade. The reproduced public-5 case remains 5 even if unsolicited model output contains 9; genuinely unrated new photos still request grades. Description validation stays enabled independently of assessment eligibility. |
| CR05 | Addressed. Incomplete visible reply discovery aborts before any HTML/text/Markdown replacement. Valid text replies, absent image URLs and hidden exclusions remain supported. This hardens an inherited gallery gap. |
| CR06 | Addressed. Duplicate reply IDs use first-seen order and latest-fetched metadata consistently before nesting and child discovery. Overlapping pages yield unique cards/copy links; updated parents and hidden latest records govern traversal without discarded-record child fetches. This hardens an inherited nesting gap. |
| CR07 | Addressed. Empty section templates do not consume the backfill cap; the following usable cached photo is graded. Genuine legacy prose/provenance is preserved. Normal cache handling recognizes empty templates as stale without automatically resetting existing terminal assessment decisions. |
| CR08 | Addressed. Source-boundary recovery shares the original-source index rather than building indexes over shrinking suffixes. Cold-cache probes build one index for both 20 and 40 labels, over 342 and 542 characters respectively, instead of 20/40 builds over 1,940/7,880 characters. Offset-based JSON checks retain inline-null and legacy recovery behavior. No large timing stress was repeated. |
| CR09 | Addressed. Clear category grading denials remain terminal; unresolved photo-directed grading tails retain local-only retry metadata through recognition and backfill. Expired cooldown/no-local-budget backfill makes no Gemini request. Valid grades after non-task caveats remain recoverable. |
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
