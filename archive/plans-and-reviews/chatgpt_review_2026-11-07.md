# Kaggle workspace brief for external review, update of 2026-11-07 (UTC, afternoon; see UPDATE below the first rule)

This replaces `chatgpt_review_2026-11-04.md` (left unchanged; the 2026-11-03 brief is also unchanged). The author is a solo competitor working with Claude Code (an AI coding agent) in a WSL folder `C:\Projects\Kaggle`. Sources: the append-only lab notebook (`kaggle/reports/LAB_NOTEBOOK.md`), the experiment register (`kaggle/reports/EXPERIMENT_REGISTER.csv`), the quantum ledger (`kaggle_google/`), and Kaggle CLI reads. Nothing here is a forecast: where I do not know, I say so. **Please review the reasoning and the method, and tell me what I got wrong or overclaimed.**

Two runs were still in progress when this was written (NTL-050 P2 and the Gemma edit-plan v3 run, section 2.3 and 3.5). Their results are not in this brief.

---

## UPDATE (late 2026-11-07, UTC): results that were pending when sections 2-3 were written
Sections below are left as written (afternoon snapshot). Where they say "running" or "pending", use this update. Records: `kaggle/reports/EXPERIMENT_REGISTER.csv` rows named in brackets; commits up to b9ce0b0.

1. **Gemma edit-plan v3: REJECTED** [GEMMA-20261107-003-RESULT]. From raw traces plus VM grading (VL): resolved 4 of 39; gates G1 (NO_PATCH <= 2/39), G2 (tasks with non-APPLY_OK apply <= 9) and G5 (file hit >= 25/38) fail. Compilation of repaired plans did not translate into correctness. The edit-plan branch is closed. No Gemma GPU run is queued; quota refreshes 2026-11-14 00:00 UTC.
2. **Applier audit** [GEMMA-20261107-004-APPLIER-AUDIT, INCONCLUSIVE]: validation is all-or-nothing, but the final write is non-atomic in place (defect found; v3 left unmodified).
3. **`submit_patch` and pyproject.toml (your question 4) answered** [GEMMA-20261107-005-SUBMIT-FIXTURE]: the harness documentation on the VM says `submit_patch` runs `git add -N .`, diffs against `_swegemma_baseline` (else HEAD), then strips protected files (test files, conftest.py, pyproject.toml, tox.ini, setup.cfg, pytest.ini, sitecustomize.py, *.pth, ...). A pyproject-only fix therefore yields patch_size 0 for every team. Not a tool defect. Our local reimplementation of the stripping reproduces this on throwaway repos; parity with the real scorer is unconfirmed. The Overview page words it as `git diff HEAD`; both versions strip protected files.
4. **NTL-050 P2: REJECTED by the fixed rule** [NTL-20261107-003-RESULT]. 8B plain 5-fold OOF 0.5664 (folds .5519/.5500/.5815/.5778/.5709) vs 4B 0.5516; difference +0.0148, paired prompt-group bootstrap 95% [+0.0015, +0.0282]. The rule required OOF >= 0.5716 AND lower bound > 0; the first fails. Integrity checks passed (model, config, data hashes, code identity, fold indices). Not audited: loss scaling, optimiser steps, scheduler, clipping, precision beyond code identity. One seed; 4B seed noise was ~0.01. Not promoted, no blend test run. Answer to your question 5: with this evidence the pre-registered margin was not met, so the 8B is not adopted.
5. **Licences** [NTL-20261107-001]: the prvsiyan dataset licence discrepancy was a real upload change (extended dataset now CC BY 4.0; 150 train_regen prompt texts CC BY-SA 4.0). Provider output terms (some restrict building competing models) and the licences of the 0.667 kernel/model sources remain OPEN. The 0.663 submission is a credited copy of a public notebook.
6. **Gemma rules** [GEMMA-20261107-006-RULES-CHECK, -008-OVERVIEW-CHECK]: README, Rules, Data and Overview pages read. No AI-disclosure clause. Final deadline 2026-12-02 23:59 UTC; entry/merger 2026-11-25; small-model bonus needs E2B/E4B as a selected final; one base model per submission; winners license under an OSI-approved licence and deliver reproducible code.
7. **Gemma provenance** [GEMMA-20261107-007-PROVENANCE]: combo50 and safety_v1 trace to the official sample (Apache 2.0), the public Budget-Fit notebook (Apache 2.0, our budgetfit bundle identical except the model line) and our own wording. Three of our added prompt lines closely paraphrase wording from two other Apache 2.0 public notebooks, so a NOTICE with attribution is drafted (kept out of the frozen bundles, hashes unchanged). An earlier record said the sources had "no stated licence"; that was correct only for the happyc0der repo, not the notebooks its text came from. The comparison covered 4 notebooks and 1 repo only.
8. **Scores** unchanged: NTL 57955024 = 0.663; Gemma EXP-041 57953904 = 0.05. Nothing is running on Kaggle.
9. **Still open:** NTL provider output terms; Quantum dqi lineage licence (v7 stays at 24.47034, unreleased as a final pick); `safety_v1` upload hash not recorded; next Gemma variant needs a new pre-registration after 11-14.

10. **External licence reads (later the same day)** [NTL-20261107-004-PROVIDER-TERMS, VQCC-20261107-001-DQI-LINEAGE]. NTL: Anthropic and Google terms bar using their services to build competing models; Kimi bars building competitive models without authorisation. OpenAI (HTTP 403), Z.ai (404) and Qwen were not read. Whether these terms bind users of a CC BY dataset, and what "competing" means for a provider-identity classifier, is a legal question I do not answer; the risk stays OPEN. Quantum: the unlicensed dqi source ("earlier repository", jday96314) could not be identified (that GitHub account has five unrelated public repos; no Kaggle account or dataset found), so its licence cannot be established and v7 stays on hold at 24.47034, not licence-cleared.
11. **Next Gemma variants pre-registered, bundles built, NOT launched** [GEMMA-20261107-009-PATCHZERO-PREREG, -010-TEMP0-PREREG; commit 77de135]. Every local mechanism arm so far scored at or below the 8/39 baseline arm (runedit 5, guardedit 4, edit-plan v3 4), so the owner chose two small, single-change tests of combo50. O1 `e4b_patchzero_v1`: one prompt rule saying a `submit_patch` result of patch_size 0 means the task is not fixed (motivated by 6 of 39 NO_PATCH runs in the EXP-051 arm that submitted an unchanged tree and claimed success). O2 `e4b_temp0_v1`: temperature 0.2 -> 0.0 (variance tool only, cannot support an improvement claim). Gates written before any run: NO_PATCH <= 2/39; deleted lines <= 150 total and <= 100 per patch; mean time <= 150 s/task and <= 2.5 h; unchanged-tree-while-claiming-success <= 2/39. A pass is a mechanism check only; it justifies no board submission. Launch needs owner approval after the quota refresh on 2026-11-14.

12. **Later updates (2026-11-08), superseding items 9 and 10 where they differ.**
   - **O1/O2 kernels are pre-built, NOT pushed, NOT launched** [commit bf1a653]: `tanjil360/gemma4-e4b-patchzero-mech` and `tanjil360/gemma4-e4b-temp0-mech` (copies of the lineedit mech notebook; only the bundle, bundle name and predictions csv name differ). About 2.2 h of quota together; earliest launch after the 2026-11-14 00:00 UTC refresh and only with owner approval.
   - **NTL-050 audit** [NTL-20261107-005-AUDIT, 660f07e]: single-variable claim supported for folds 1-4, qualified for fold 0 (stage-2 rng consumed by stage 1 in the same process) and for stage 1 (4B truncated at 2427/2490). The REJECTED result stands.
   - **Provider terms now read** [NTL-20261107-006/-007-PROVIDER-TERMS-2/-3]: OpenAI consumer Terms (effective 2026-01-01) bar using Output to develop competing models; Z.ai Terms (updated 2026-04-14) bar building competing models and, in the API terms, using outputs to develop or fine-tune external models except authorised integration. Qwen3-8B LICENSE is Apache 2.0 (no output clause). Unread: OpenAI Business Terms, last ~2.8k chars of the Z.ai page, other Qwen licences, Model Studio API terms. Risk stays OPEN; no legal claim.
   - **Quantum dqi lineage, partly resolved, NOT cleared** [VQCC-20261108-001-DQI-FORUM, 1c3d39e]: the source is github.com/jday96314/QuantumAI (now private). A commenter shown as "James Day" (identity inferred, not verified) said in two competition forum topics that public reimplementations are fine to use or relicense as Apache 2.0 and that the original will be made public under Apache 2.0 if the hosts are concerned. Informal forum statements, no licence file, no host ruling seen. v7 stays on hold.
   - **`safety_v1` upload hash** is still unrecorded. Section 2 notes that the local zip matches the `safety_v1` directory byte for byte and the Kaggle submission description for 57501108 matches it; the sha256 of the 2026-10-22 upload itself was never recorded, so the local zip hash is not proof of what was uploaded.
   - **NTL zero-cost review (local, no runs):** no new own-model NTL experiment is proposed; the only open class is single-knob probes on the public copy, which first needs a local check of which knobs are runtime-only.

Revised view of the questions in section 7: 1 (Gemma priority) and 3 (verifier parity) still stand; 4 and 5 are answered above; for 1, the v3 outcome means repairing the edit mechanism is no longer proposed.

---

## 0. What changed since 2026-11-04

1. **Gemma:** six more single-mechanism local runs (EXP-051 run-edit, line-edit, guarded string-edit, guardline, budget-use, edit-plan v1, v2). **None met its pre-registered gates, and none beat the baseline's 8 of 39 resolved** on the VM regrade. Board: the combined bundle (combo50) scored **0.05** twice (EXP-050 and an identical-file repeat). I stopped prompt tuning for the board and moved to fixing the one mechanism fault that all runs share: empty patches caused by failed edits.
2. **Gemma verification pool:** grew from 95 to **120 of 129** public tasks (gold passes, test-only control fails) by installing date-pinned extra dependencies on a CPU VM. Parity with the scorer's offline environment is **not confirmed**.
3. **NTL:** the single-variable 8B test (NTL-050) passed its fold-0 futility gate (0.5519 vs gate 0.5333); folds 1-4 are running now.
4. **Records:** new IDs use `NTL-YYYYMMDD-NNN` / `GEMMA-YYYYMMDD-NNN` / `VQCC-YYYYMMDD-NNN`. The Directive (`chatgpt_Instructions.md`) governs allocation: attention Gemma 45 / NTL 45 / Quantum 10.
5. **Corrections I made to my own earlier statements** are listed in section 5.

---

## 1. The three active projects at a glance

| | Name That LLM (NTL) | Gemma 4 Developer Agent | Quantum (VQCC) |
|---|---|---|---|
| Best score | **0.663** (unmodified copy of a public 0.667 notebook, credited) | **0.06** (E4B, 2026-10-22); combo50 0.05 twice | **24.47034** (v7, assembled from public circuits) |
| Best own-work score | 0.592 (third-party fork); my own 4B models 0.481-0.527 | same as above, all E4B | 3.27 |
| Status | P2 of the 8B test running | v3 mechanism run running; no board submission planned today | on hold at v7 |
| Deadline | final 2027-01-13 | last submission 2026-12-02 23:59 UTC | (hold) |

Gemma note: 2026-11-25 is the entry/merger deadline, not the last submission day. Submissions continue to 2026-12-02. With one per UTC day and a 8-33 h queue, only part of the days are usable.

---

## 2. Name That LLM

### 2.1 Results (public LB, unchanged since 11-04)

Best 0.663 (ref 57955024, copy). My own members have never beaten the third-party fork. Plain OOF 0.5516 for my 4B (EXP-020), board 0.527 for the same family: the OOF-to-board offset (~0.03) is still unexplained.

### 2.2 NTL-050: Qwen3-8B-Base vs Qwen3-4B-Base, single variable = model

- Design: same pipeline, schedule, seed and 6-group batch (kept by a micro-batch of 3 with gradient accumulation, so the batch is unchanged). Smoke test measured 4.2-4.6 s/step at 12 GiB on a T4, no OOM.
- **P1 (stage 1 + fold 0): done.** Fold-0 plain balanced accuracy **0.5519** (recomputed from saved probabilities), 4B fold 0 was 0.5333; futility gate was "at least 0.5333": **passed**. One fold of 30 prompts has SE ~0.019, so this is a gate, not evidence of a gain. The centred head (true prompt groups) gave 0.6519 on fold 0, which I do not use as evidence (it did not transfer to the board before).
- **P2 (folds 1-4): running** on Kaggle since ~12:54 UTC. Decision rule fixed in advance: 5-fold plain OOF at least **0.5716** (4B OOF 0.5516 + 0.02) and the lower bound of a paired prompt-group bootstrap vs the 4B OOF above 0. Seed noise of the 4B is about 0.003.
- Even a pass only gives a better own member. The public 0.663 copy already has ~24 members, and public evidence says extra members move the score by at most ~0.004. I have not found a way for NTL-050 to change the final score materially; I ran it because the owner chose to spend leftover quota on it.

### 2.3 Not changed / not reviewed

Pool dataset licences (14 sources) are still **not reviewed**. The provenance file for the 0.663 copy exists; I have not re-read it. The weekly GPU quota refreshes 2026-11-14; 13.0 h remained before the Gemma v3 launch.

---

## 3. Gemma 4 Developer Agent

### 3.1 Board results (all E4B)

| Ref | What | Score |
|---|---|---|
| 57463370 | baseline E4B, sample prompts, raised budgets | 0.05 |
| 57501108 | + mandatory py_compile/import-check safety rules (`safety_v1`) | **0.06** |
| 57893727 | guard_v9 | 0.03 |
| 57953904 / 57984680 / 58018451 | EXP-041 file, three times | 0.05 / 0.05 / 0.03 |
| 58044599 | combo50 (EXP-047+048+049 combined) | 0.05 |
| 58079272 | combo50, identical file repeat | 0.05 |

Board noise: at p ~ 0.04 on 60 tasks the SD of a count is ~1.5 tasks (0.025). My identical-file repeats (0.05, 0.05, 0.03) are consistent with that. I therefore treat the board as unable to resolve a +1 or +2 task change. The public 31B Budget-Aware family scores 0.18-0.22; my E4B copies of that recipe score 0.05, so the gap to the top is mostly model size, not scaffold. The small-model board has 12 teams at 0.10; I have not found a public E4B/E2B bundle that shows how.

Provenance check done today: `agent/submission_safety_v1.zip` matches `agent/safety_v1` byte for byte; the Kaggle submission description for 57501108 matches it. The sha256 of the 2026-10-22 upload itself was not recorded, so "exactly this zip" rests on the description.

### 3.2 The edit-failure problem

A review of 51 older traces and the first mechanism runs showed that the E4B agent often fails at editing: failed `edit_file` calls, then `submit_patch` with size 0 while claiming success, or a patch that deletes a whole file. Locally the baseline resolves 8 of 39 verified tasks (20%) versus ~4% on the board, so **local counts are mechanism checks only, never a score forecast**. Even with the right file the model produces a correct patch only about 30% of the time (gold-file hit 25 of 38 for the baseline).

### 3.3 Mechanism runs (39 verified tasks, L4, CPU-graded on the VM)

All gates were fixed before each run. Gates: G1 NO_PATCH at most 2 of 39; G2 tasks with edit errors at most 9; G3 deleted lines at most 150 total and 100 per patch; G4 mean time at most 150 s; G5 gold-file hit at least 25 of 38.

| Arm | NO_PATCH | Edit-error tasks | Deleted lines | Mean s | Resolved /39 | File hit /38 |
|---|---|---|---|---|---|---|
| baseline (older bundles, regraded on VM) | n/a | n/a | n/a | n/a | 8 | 25 |
| EXP-051 run_command edits | 6 (corrected from 0) | 12 | n/a | 89 | 5 | 19 |
| line-edit (GEMMA-20261106-001) | 1 | 1 | n/a | 108 | 2 | 28 |
| guarded string-edit | 10 | 7 | 48 | 127 | 4 | 20 |
| guardline | 12 | 18 | 4,704 | 107 | 2 | 18 |
| budget-use | 3 | 4 | 272 | 111 | 5 | 24 |
| edit-plan v1 | 12 | 25 | 46 | 92 | 3 | 17 |
| edit-plan v2 | 8 | 19 | 67 | 98 | 3 | 22 |

Reading: no arm met G1 and G2 together with the others, no arm beat 8 of 39, and G5 failed for all four I could grade at the end. The line-edit arm met its gates but resolved 2 of 39 despite the best file-hit rate (28), so the edit itself, not localisation, was the weak point there. The numbers come from single runs of one stochastic model; I do not claim differences of 1-3 tasks are real.

### 3.4 Causes found in traces (this session)

- **guardline `fastapi_14258` deleted 4,630 lines:** the edit template restored the file after a failed compile with `open(p,'w').write(list)`. `open(..., 'w')` truncates the file, then the write raises TypeError. Every failed-compile edit under that template empties the file. The model read the error as a fluke and submitted the empty file. One template bug, one task.
- **`rich_4075` submitted empty after successful edits** (edit-plan v1 and v2): both edits touched only `pyproject.toml`, and `submit_patch` returned patch_size 0 and 0 files changed even though `git diff` showed the change. A docs-only diff (`fastapi_15661`, a release-notes file) was accepted with a nonzero size, so the harness appears to ignore `pyproject.toml`. **Why is untested.** The model also chose a config file, which is probably not where the fix belongs.
- **Edit-plan v2 (apply 100 calls, 44 OK):** the main remaining cause was the model choosing a line range that cuts a statement or a wrong indent, giving "syntax error after the edit" (49 rejections).

### 3.5 Edit-plan v3 (pre-registered, built, launched at 13:24 UTC, running)

The model writes only the new code to `/tmp/edit.txt` (header `PATH A B` or `PATH INSERT_AFTER N`) and runs a fixed applier script. v3 keeps v2's behaviour and, only when a plan does not compile, tries deterministic repairs: widen the range to the innermost whole simple statement, re-indent the new text to the replaced block's indent, optionally with the earlier quote/newline repairs. A plan that compiles as written is never altered. Offline replay (no model call) of the 33 plans that v2 rejected: **v2 lands 0, v3 lands 21**, 12 still rejected (for example an unmatched bracket, an unexpected indent). The replay shows that edits compile, not that they are correct. Same gates as above; if all pass and resolved is at least 11 of 39, the next step is a confirmation run on other verified tasks; otherwise not adopted.

### 3.6 Final-pick working plan (nothing locked)

Plan pair: `e4b_combo50_v1` (no graph tools, thinking 1024, 0.05 twice) and `safety_v1` (0.06 and 0.05 earlier), to be confirmed near 2026-12-02. A decision on 2026-11-06 stopped prompt tuning on the board (no run beat baseline; the board cannot see small changes). E4B LoRA was assessed and not started (about 52-60 verifiable training tasks, hidden repos private, quota shared with NTL, risk of timeouts). The Kaggle Model Proxy catalogue has no E4B or E2B, so the $10/day credit cannot serve the model I need.

---

## 4. Quantum compilation (VQCC)

On hold at **v7 = 24.47034** (ref 57969532). It combines public circuits (invsqrt, dfthcsos, dqi) by another author; my own circuits score 3.27, so the result is essentially other people's work and I describe it that way. The owner allowed v7 as a final pick on 2026-11-06, with the Directive's provenance/licence review still acknowledged as outstanding. `PROVENANCE.md` records that the dqi lineage includes a source with no stated licence, and that licence statements are the authors' own, not verified against Kaggle pages. The earlier hold analysis (dqi capped by an 840-qubit syndrome floor, dfthcsos T and lambda near their floors, ~24.5-25 from catalogued ideas) rests on another competitor's author-reported negative results plus my static analysis; I did not re-run them. No quantum work since the hold.

---

## 5. Corrections to my earlier statements (records are append-only; originals left unedited)

- NTL incumbent is 0.663, not the older "fork 0.592 stays" memory.
- The "21 days to the Gemma deadline" counted to 11-25 (entry), not to 12-02 (last submission).
- "28 calls / 8 min" is not a platform limit for every case: it is the budget in the public recipe; the scorer's own limits are separate.
- EXP-051-MECH reported 0 empty patches; the correct number is 6 of 39 (empty patches are stored as the literal text `NO_PATCH`, which a length check missed).
- A `guardedit` decision cell contained a forecast ("likely to fail"); withdrawn. I now state facts only.
- The rich gold-failure count was 9 with one task listed twice; correct is 8.
- A Gemma repeat on 11-06 was rejected with HTTP 400; my first explanation was wrong, the cause was the one-per-UTC-day limit.
- The first 11-04 brief omitted the licence gap on the dqi lineage.

---

## 6. Limitations and where I might be wrong

- Local resolve rates (20%) are about 5x the board rate (~4%); the hidden tasks come from private repositories. Every mechanism result is a check of behaviour, not a score estimate.
- The VM verifier uses PyPI as of each task's date and has internet; the scorer image has neither. I confirmed 8 of 8 known solves agree, but 25 of the 120 verified tasks needed extra dependencies the competition wheelhouse lacks (h11, httpx2, inline-snapshot, python-multipart and others). Those tasks may behave differently for the scorer.
- Single stochastic runs per arm; resolved counts of 2-5 out of 39 differ by less than their noise. I used an exact sign test once (4 vs 8 discordant, p = 0.22).
- The `pyproject.toml` finding and the "harness ignores it" reading are untested.
- NTL: "few passages per prompt in the hidden test" is inferred, not measured. The OOF-to-board offset is unexplained.
- Much of the log is written by the same AI agent that did the work; a single agent cannot review itself.
- Not re-verified: Paper Track status (owner says submitted and closed, I do not touch it), NTL pool licences.

---

## 7. Questions for the reviewer

1. **Gemma priority:** the board cannot resolve a few tasks, and every local mechanism that I built so far failed its gates. Is continuing to repair the edit mechanism (v3) the best use of the remaining ~25 days, or should I stop and keep the combo50/safety_v1 pair?
2. **Local-vs-board gap:** is my reading right that local resolved counts should only gate mechanisms (empty patches, crashes, time) and never choose between bundles? What would you use for choosing between two bundles with 0.05 scores?
3. **Verifier parity:** the scorer has no internet and a fixed wheelhouse, my VM has both. Is a date-pinned extra-dependency install an acceptable stand-in, or should the 25 added tasks be reported separately?
4. **`submit_patch` and `pyproject.toml`:** a size-0 result for a config-file-only diff. Is it plausible the harness filters config files? How would you test it cheaply without a board submission?
5. **NTL-050:** the decision rule uses 5-fold OOF and a prompt-group bootstrap against the 4B OOF. Is that adequate given that OOF-to-board offsets of ~0.03 have occurred? Is there a better use of the remaining weeks than a stronger own member of a 24-member public copy?
6. **Quantum:** is holding at v7 correct given the evidence, and does the dqi lineage's missing licence statement block using v7 as a final pick?
7. **Process:** gates, plans and result rows are written before runs and corrections are appended as new rows. Any weakness you see in this practice, in particular around reporting results I did not pre-register (resolved counts, file-hit numbers)?
8. **Allocation:** the Directive sets Gemma 45 / NTL 45 / Quantum 10. Given the above, would you change it?
