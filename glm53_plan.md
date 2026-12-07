# GLM53执行计划 — Competition strategy & execution plan for Claude Code

**Written:** 2026-11-04 (post-review of `chatgpt_review_2026-11-04.md`, reviewer stance: competition strategist)
**Audience:** Claude Code (the in-repo agent) and the owner.
**Scope:** the three active projects — Name That LLM (NTL), Gemma 4 Developer Agent, Quantum compilation (VQCC) — plus process/records.
**Status of this file:** guidance, not pre-registration. Every experiment below still needs its own pre-registration row before it runs, per standing rules.

---

## 0. Standing rules (unchanged, apply to everything in this file)

1. **One project, one task at a time.** No parallel GPU runs, no interleaved experiment states.
2. **Pre-register before running.** Hypothesis, success/failure criteria, changed variables, cost — into `EXPERIMENT_REGISTER.csv` BEFORE any launch.
3. **Owner approval before:** every submission, GPU launch, download, external send, or anything outside the repo. Pre-approval may be granted as a *flag file* the cron script checks (§6.3) — the approval still happens once, explicitly.
4. **$0 external spend.** No paid APIs, no paid compute.
5. **Evidence tiers.** Label every claim: T1 measured locally, T2 measured on this machine's artifacts, T3 leaderboard/public, T4 author-reported (unverified), T5 model/static estimate, T6 inferred. The brief's worst habit is mixing T3 evidence into T1 conclusions.
6. **Append-only records.** Never delete or edit a register row; correct by adding a new row with a note.
7. **Ethical boundary (hard lines):** no hidden-test leakage exploitation beyond reasoning that is available to every public competitor; no probing submissions whose only purpose is to reverse-engineer the hidden set (one diagnostic rescore that checks a *method hypothesis* is legitimate; a stream of threshold-crawling submits is not); full attribution for public notebooks/circuits/datasets; every score-bearing artifact must survive a "winners must open-source + is this your work?" review; licences checked before any final pick touches a dataset.

---

## 1. Portfolio allocation (the strategist's verdict)

| Project | Time share | Goal | Honest odds |
|---|---|---|---|
| **NTL** | ~55–60% | **Medal, top-1 attempt.** The only board where "top" is plausible (0.663 vs leaders 0.666–0.667). | Gold ~30–40%, top-1 ~5–15% |
| **Gemma** | ~15% | Maximize true mean, minimal manual time, survive noise. It is a lottery; buy tickets cheaply. | Top-1 ~2–5%; largely a noise draw (±0.05 on a ~0.10 prize line) |
| **Quantum** | ~15% | **Bank the ~+1.0 cheap point (option A stack) → ~25.4 ≈ rank 20–60.** Do NOT chase 30+. | Silver-plausible; top-1 (28.83) needs an unpublished method — out of scope |
| Process/records | ~5% (front-loaded) | Close the audit risks (licences, ID scheme) within days, not weeks. | — |

**Core principle: stop spending days on experiments that are inconclusive by design.** Gemma's ±3-task noise cannot detect 1–2-task effects. Either change something big enough to clear 4 tasks, or don't spend the day. Same logic everywhere: every pre-registered experiment must have an expected effect ≥ 2× its noise floor, or it gets a "do not run" default.

---

## 2. Timeline (today → all three deadlines)

Key dates: Gemma entry **2026-11-25**, final **2026-12-02**. NTL entry **2027-01-06**, final **2027-01-13**. Quantum final **2027-01-20**. NTL GPU quota: ~9h left, resets ~2026-11-06 23:20 UTC (`T4` — **first action: verify with a login read**, quota math must be based on T1 facts). Expected cadence after reset: ~25–30 NTL-runnable hours/week ≈ 2–3 big runs + fills.

### Week 0 (2026-11-04 → 11-09) — *Foundations; no GPU*

| Day | Project | Action |
|---|---|---|
| D0–D1 | Process | ID-scheme fix (§5), register the NTL- prefix rule; verify quota reset date via `kaggle` CLI. |
| D0–D1 | NTL | **Licence audit of the 14 pool datasets** (`T1` reading task, CPU). Blocker for all final picks. Also re-check `prvsiyan` CC BY vs BY-SA mismatch. |
| D0–D2 | NTL | **Fork-vs-copy ablation design + diff** (§3.1, EXP priority 1). CPU only. This is the single highest-value question in the portfolio. |
| D2–D3 | Gemma | Install the cron submitter with approval-flag gate (§6.3); set fixed early-UTC submission slot. |
| D2–D6 | Gemma | Finish baseline repeats (EXP-046 repeats 2, 3) via cron; nobody babysits pending runs. |
| D3–D6 | NTL | CPU: OOF rescoring at **m = 1, 2, 3** (bracket the m-hypothesis, don't just check m=2); build the fast rescoring engine (§7.1) while jobs run. |
| D4–D7 | Quantum | Option A groundwork: pre-register the chemistry stack experiments; no builds yet. |

### Week 1 (11-09 → 11-15) — *NTL diagnosis + Gemma decision deadline*

- NTL: complete fork-vs-copy ablation; decide EXP-045's fate from evidence (§3.2 decision table). First post-reset GPU run goes to whichever lever the ablation reveals, not to the 8B by default.
- Gemma: **entry deadline 11-25 approaches — do not leave joining/registration to the last week.** Start the alternating A/B design (§6.2) once ≥3 baseline repeats exist.
- Quantum: chemistry stack build 1 (J=4 banked lookup — the previously mis-estimated lever, now statically shown ≈0 on the 8-bit frontier loader; verify before build whether it is truly dead or only under old assumptions).

### Week 2 (11-16 → 11-25) — *Gemma endgame only*

- Gemma owns the submission slot: alternating A/B continues; final-pick decision meeting **2026-11-23** (50% CI-based mean comparison; picks go to the two best-mean variants, never best-single-run).
- NTL: background CPU work only (m-robust head design; n-gram/blending improvements; pool v3 if data exists).
- Quantum: chemistry build 2 (combined refit + gauge on the 423-q structure) if build 1 validated locally.

### Weeks 3–9 (11-26 → 2027-01-06) — *NTL is the mission*

- NTL is the mission
- 2–3 GPU runs/week, each pre-registered, each ≥2× its noise floor in expected effect.
- Every Tuesday: leaderboard read; update the rank table; if the top cluster moves (e.g. new public method → 0.675+), re-plan immediately rather than finishing a stale plan.
- Maintain one "Own final-pick candidate" at all times: a submission that is genuinely your code, validated, and within 0.01 of the public copy. This is both the strategy (public copy is a floor, not a plan) and the prize-eligibility insurance.

### Weeks 10–11 (2027-01-06 → 01-13 + 01-20) — *Finals discipline*

- NTL: pick 2 finals = **(a) best-mean copy-based system + (b) own m-robust design** (diversity captures the m=18 vs m=2 uncertainty; +0.10 vs +0.02 is a real fork in outcome).
- Quantum: 2 final picks from validated portfolio entries; re-verify every licence chain one last time.
- Then: open-source packages for winners requirement. Prepare in week 10, not on deadline day.

---

## 3. NTL — the centerpiece

### 3.1 Priority 1: the 0.592 ↔ 0.663 mystery (blocks all other NTL strategy)

The brief explains own-models (0.527) vs fork (0.592) as member size. **It never explains fork (0.592) vs unmodified public copy (0.663).** That ~0.07 is ~17× the best-supported member effect and it sits in our own submission history. Until it is measured, every other NTL decision is a guess.

Pre-registered as **NTL-046 (ablation, CPU) — status after the 2026-11-04 inventory: FACTOR TABLE COMPLETE, attribution pending** (see `name-that-llm/reports/ntl046_ablation/README.md`). Findings so far:
1. ~~Obtain/have both the fork lineage and the pub667 copy lineage~~ — done: the copy's notebook flattened cell-by-cell; the fork is `ntl_ens_v2/run_ens.py`.
2. Factor inventory done: the copy is ~24 member checkpoints across **4 architectures** (Qwen3-8B/14B, Qwen2.5-7B/14B, Llama-3.1-8B) + DeBERTa member + two-stage seed-7 variant, plus downstream machinery the fork lacks entirely: typography evidence 1.35, sibling-style residual, V34.1 evidence-aware pairwise verifier conditioned on the mercurydust A/B annotation dataset, ATLAS source-conditioned likelihood at 20%, shared-prompt Gaussian head, Sinkhorn 0.30 balancing.
3. The "matched-external-rows" element resolved: the copy draws Open Pool v11 rows by `match_weight` (typography/length-matched per model) as the TF-IDF/distort/SVC member pool — cell 5 of the flattened notebook.
4. Licence outcome: `POOL_LICENSES.md` (2026-10-21) **already covers the 14 pool datasets** (CC BY 4.0 except prvsiyans-extended, CC BY-SA 4.0 + provider terms + the 252 `train_regen` leak rows). Remaining to review before final picks: the copy's three new inputs — crtproduction Open Pool (CC BY-SA 4.0), mercurydust `ntllm-chatgpt-a-b` (unchecked), alexchilton Llama-3.1-8B upload (Llama 3.1 Community License).
5. Outcome for EXP-045 (decision table below): with ~24 public members already available, assembling public checkpoints into a copy-like stack dominates any *new* 8B training on current evidence. The table stays, and now references NTL-046's outputs.

Success condition: the ranked table narrows it to ≤2 candidate causes with a plan to separate them in ≤2 submissions. Failure condition (also useful): the copy's edge is unreproducible → treat the copy as a black box, run §3.2 D-row.

Status note (2026-11-04 session): the inventory is complete and the fork↔copy edge is now **attributed at factor level with public single-change LB deltas covering several knobs** (the copy's own intro table: svc_w, Sinkhorn, stack %, target mix, ATLAS % each move the board 0.002–0.013). The residual unknown is the *joint* assignment — resolving it further would cost submissions, so the plan proceeds to §3.2 with "member breadth + rows + machinery" as the working verdict and EXP-045 shelved.

### 3.2 EXP-045 (own 8B member): decision table — do NOT run by default

The prior review noted: "extra members add ≤0.004" comes from adding a *4B* to a system that already had 8B+14B. That does not prove an 8B is ≤0.004 *in the fork context*. Two errors, opposite sign; therefore: decide from the ablation, not from vibes.

| Ablation result | EXP-045 verdict |
|---|---|
| Copy's edge is model-side (their 8B/14B do the work; fork's members are weak/absent) | **Neither EXP-045 nor assembly first** — first attach the *public* 8B+14B members to our own head (EXP-049, CPU/1-sub). If our head wastes good members, then training a clean 8B (EXP-045) becomes rational. |
| Copy's edge is the external matched rows | Rule out member-side entirely; pursue the rows (with licence audit first). EXP-045 = shelved; re-pre-register only if the rows path is exhausted AND members remain the best residual gap. |
| Copy's edge is downstream (n-gram/assignment/head calibration) | Rule out member-side entirely; fix our head. |
| Unresolvable ≤2-submission budget | Default: **shelve EXP-045**; its worst-case value (~+0.004) equals exactly one noise unit (run spread 0.004–0.009) — an experiment you can literally never read off the LB is not a competition experiment. |

EXP-045 stays *prepared* (quota cost already sunk into smoke tests). It is not deleted; the decision above decides when — or whether — it launches.

### 3.3 The m-passages program (our best private edge)

Evidence so far (updated 2026-11-04, NTL-047): EXP-043's grid exists at m∈{1,2,3,5,18} for plain/centred/mix/ngramG2; NTL-047 added pooled (fold,draw) CIs from the precomputed probabilities: plain OOF ≈0.551 at **all** m; m-protocol draw noise half-widths registered as NF-5 (±0.20 at m=1 down to ±0.02 at m=18); ngramG2-plain ≈ −0.085 (significant only at m≥6).

Two consequences:
1. **The plain OOF→LB offset (~0.03) is NOT explained by the m-protocol.** The plain 95% CI covers the 0.527 LB only at m=1, where the CI is ±0.20 wide — not an explanation. The offset has a different cause (standing candidates: hidden-test composition drift vs train OOF, e.g. fresh generations/external-like rows; or the submitted plain head being a different fit than the saved ones). Do not m-tune against the board until the faithful rerun lands.
2. Head designs differing by <2×NF-5 at the target m cannot be read off this protocol locally; small-effect head surgery is out (see NF-5), which pushes the group-aware program toward design *robustness across m* rather than fine-tuning at an assumed m.

Steps:
1. **Bracket** — done at the point-estimate level (EXP-043); CI level done for plain/ngramG2 (NTL-047). The remaining faithful piece is the **subset-centred** centred/mix rerun on the machine holding `feat_oof_fold{k}.npy` (primary machine; queue as the remaining half of NTL-047 — on this machine the saved probs carry full-fold centring, so the m<18 centred/mix columns are invalid and were marked so in the JSON).
2. Defer the public-leaderboard-probing question: we do NOT submit threshold crawlers to infer m (§0 rule 7). The m-hypothesis is tested by *designing heads that are robust across m*, not by probing the board.
3. **M-robust head (pre-register as NTL-048):** a design whose blended decision rule keeps both ends: e.g. plain head everywhere + centred correction gated by predicted group confidence (from the clustering quality score we already measure). Success on OOF: ≥ plain-0.556 at simulated m=2 AND ≥ 0.640 at m=18. Gate before GPU: the m-robust design beats plain OOF by ≥2×NF-5 at the simulated m that best matches the (still unknown) board geometry; given NF-5's width at small m, that means the gain must be large or measured on the faithful (feature-level) rerun. If the faithful rerun lands such that m=1/2 plain is indistinguishable from m=18 (it is at CI width ~±0.14), the group-aware program is a lottery and its GPU budget reverts to the member/rows path (§3.2) — that is the realistic branch as of today.

### 3.4 NTL improvement catalogue (ranked by expected effect / cost)

1. **External matched rows in the public copy** (T3 hint, effect unknown, possibly ~0.07) — licence audit then reproduce/extend. Cost: CPU.
2. **Member quality gap** (8B/14B vs our 4B, ≈0.03–0.07 per EXP-044's reading, `T6` confounded) — assembly before training (§3.2). Cost: CPU + 1 sub.
3. **M-robust head** — protects against the final rerun reshuffle; value is optionality, not a guaranteed LB number (T5 estimate: ±0.05 depending on true m). Cost: CPU now, later 1–2 GPU runs.
4. **Blend/weight search over existing members + n-gram** (cubically cheap grid on OOF; typical win +0.004–0.01) — do it as filler CPU work, never as a dedicated GPU run.
5. **Own 8B training** (EXP-045, ~10 GPU-h) — only via the decision table above.
6. **Data-scale own-4B/8B retrains (pool v3)** — parking lot; only if member-size verdict lands "yes, bigger is better" AND quota is abundant after weeks 3–8.

Deliberately rejected: Hungarian assignment experiments (lost 0.009–0.017 in *every* test, ours and leaders'), further clustering-threshold grid searches (1–30% error regime), more seed repeats to shrink a 0.003 OOF spread (nobody can act on σ=0.003 when LB spread is 0.009).

---

## 4. Gemma — probability-lottery protocol

### 4.1 Reframing (adopt this in the decision log)

The observed spread (±3 tasks ≈ ±0.05) vs the 0.06→0.10 prize gap (2–3 tasks) means **current leaderboard gaps are not yet skill gaps.** Goal: maximize the *true mean* of the final-pick designs; treat single scores as lottery draws. Power reality: at n=3–4 per arm, the minimum detectable effect is ~4–5 tasks. Any variant predicted below that is *inconclusive by design* — the old plan allocated 7/21 days to exactly such variants (EXP-047 P(inconclusive) ~0.70, EXP-048 ~0.75). Not repeated.

### 4.2 Revised submission schedule (21 days, 1/UTC day, days already partly committed)

- **Repeats of EXP-041 baseline: cap at 3 total** (repeat 1 already pending; 2 and 3 via cron). These buy the noise-floor estimate; do not extend to a 4th just to narrow a CI we cannot use.
- **Then alternating A/B:** EXP-041 baseline and the best big-jump variant alternate daily (A B A B …). Pattern reasons: (a) contrast information every day, not after a repeat phase; (b) robust to any single lost day; (c) drift detection comes free (six-day baseline moving average).
- **Variant priority (big jumps first):**
  1. **V-C (new): repair/verify loop** — spend the last ~30–40% of the 8-min/28-call budget on a mandatory verify→fix→verify pass over the agent's own diff. Expected effect: plausibly ≥4 tasks (this is the kind of change that moved public leaders from ~0.05 to ~0.10; `T6`). Pre-register with explicit per-task call accounting.
  2. **V-B (existing): remove the three graph tools** — bigger than the brief gave it credit: it reallocates calls; the "platform may treat the shorter list differently" risk is a one-submission read.
  3. **V-D (existing): mandatory py_compile gate** — cheap pair with V-C if V-C's diag replay shows compile failures at failure-time.
  4. **EXP-047 thinking_budget 1024** — demoted: expected effect under the detection floor; run only as a filler day if nothing bigger is ready.
  5. **Model swap test** (E4B vs the smaller/faster allowed variant → more calls inside 8 min) — evaluate as a candidate when V-C's accounting reveals calls are the binding constraint.
- **Decision rule (fixed now):** adopt a variant only if (mean over ≥3 paired days) − (baseline mean) ≥ **+2 tasks** AND the paired sign test is sign-consistent (≥ 5 files of 7 better). Report SD, but do *not* gate on max-min of repeats — that estimator is biased low with n=3 (it is the single statistical error in the old plan). If after 10 alternating days nothing clears +2 tasks → final picks = the two highest-mean designs and accept the lottery.
- **Final-pick choice (by 2026-11-23):** best-mean design + its most-diverse runner-up (e.g. V-C system vs V-B system), never two variants of the same family; the final rerun is a fresh noise draw with unknown drift.

### 4.3 Automation requirement (the old plan's weakest operational point)

"Session-only jobs" lose days when a laptop sleeps — and a pending run stuck 9h already threatens the daily slot. Deliverable (pre-registered as a tool, not an experiment):

- A cron-based submitter (see §7.3 for language choice) running on this machine: every 2 h window 16:00–22:00 local, posts the day's submission **only if** (a) the approval flag file for that submission exists, (b) nothing is pending (must be COMPLETE or nothing), (c) the submission file's sha256 matches the registered hash, (d) the day's slot is unused. Every condition logged to an append-only audit.
- Owner retains the approval gate *once per artifact*; cron executes an already-approved action. This is within standing rule 3; note the distinction in the decision log explicitly.

---

## 5. Quantum — bank the cheap point, keep the hold

### 5.1 D54 is right about 30+, wrong (as written) about +1

Q3a analysis: catalogued levers sum to ~1.11x on the product → **~25.4 ≈ rank 20–60**. That is a real medal-range move from ~466th for bounded offline work and zero GPU-quota cost. Decision: **split D54 into D54a (hold on new architecture search — CONFIRMED) and D54b (run the bounded chemistry stack — APPROVED-pending-owner).**

### 5.2 Chemistry stack (option A) — two pre-registered builds

- **Q-EXP-A1 (build): combined refit + gauge on the 423-q structure (NR-0118).** One variable relative to the public dfthcsos chain; expected +2–5% on the chemistry ratio (T4/lever analysis); verification per the sampled-check protocol (hash+salt).
- **Q-EXP-A2 (build): J=4 banked lookup, rebuilt on the current 8-bit frontier loader.** The 1.065x estimate was corrected to ~0 using the old 12-bit factorization; A2 exists to *confirm* zero (cheap kill) or find the interaction effect static models miss (small upside). Build only if A1 is in flight and tooling time is free — never both builds in one day (standing rule 1).
- **Q-EXP-A3 (CPU, filler): sensitivity-aware freeze-order probe for brot≤7** using the existing straight-sweep artifacts — no-circuit proxy per the GLM53.md finding (gate: continuous/rounded floor below ~0.019 before any circuit belief). This is the one identified lever on dfthcsos with up-to-~2x headroom at a public level; treat as research-with-gate, never as promised score.
- **Carried idea A4 (pre-registered but unrun): constrained lambda refit** — at most +0.1%; run only as filler.

### 5.3 Rejected work (do not re-litigate without new public evidence)

- dqi decoder architecture redesign (43 documented kill/nulls at author level; Q floor 840; the lever exists only "through a new design" — a research project, not a competition action). Trigger to revisit: a new public structure/notebook appears on the board.
- invsqrt window search at scale (1 win / 405 segments; headroom 1.01x).
- Any build that can't state its expected geomean effect and its kill criteria before it starts — that's what "at floor" means.

### 5.4 Provenance/licence hygiene (embedded in every future submission)

- Re-check `prvsiyan` (CC BY vs CC BY-SA) before any final mix includes it (share-alike contaminates derivations).
- Maintain `PROVENANCE.md` as the single source: for every public circuit used in a scored entry — source URL, licence, notebook version, sha, date checked. Finals get a one-page per-entry licence sheet (this doubles as the winners-open-source package skeleton).

---

## 6. NTL execution mechanics (how work flows)

Wait — § numbering: this section is the general execution loop; project-specific mechanics above. Consolidated weekly loop:

1. **Daily (agent):** read registers → check pending submissions → advance the currently pre-registered experiment → log any LB changes (CLI read at a fixed time, once per day) → append notebook rows. No new pre-registrations after 18:00 local without owner sign-off.
2. **Daily (Gemma slot):** cron submitter (§4.3) owns the slot; agent only intervenes on failure conditions.
3. **Weekly (Tue):** LB/rank table update; progress vs §2 milestones; one "what did evidence change" note; re-check quota balance before approving any GPU launch.
4. **Weekly (Sun):** records reconciliation — merge parallel-session rows, verify no ID collisions, sync scratchpad (existing `archive/scripts/sync_scratch.sh`), commit the quantum repo (local-only repo: also produce a sha512 manifest and keep it in `kaggle/reports/` in case the WSL volume misbehaves — cheap insurance against losing a git repo with no remote).
5. **Gates (stop-rules):** any two consecutive NTL GPU runs that fail their success criteria → next run defaults to the decision-table shelving, i.e. nothing until the ablation explains something. Gemma: if nothing clears +2 tasks after 10 alternating days, stop variant testing entirely. Quantum: any build failing local verification once → the experiment ends, no fixed-anyway resubmission.

---

## 7. Language & tooling: where Golang/Rust genuinely help (and where they don't)

Principle: **score-critical paths run wherever the platform runs them** (Kaggle notebooks = Python, full stop). Compiled languages enter where *this machine* does heavy local work or where reliability/scheduling matters. No rewrite of working Python. House venv (`../.venv`) stays Python for the pipeline.

### 7.1 Rust — the local heavy-lifting candidates

- **"Rescore-engine" — JUDGED UNNECESSARY at the 2026-11-04 check (do not build until a workload needs it).** The planned m-grid bootstrap (10k draws × m∈{1..18}) was prototyped as pure numpy over the precomputed `probs_oof_fold{k}.npy` archives and completed in minutes (NTL-047, `src/exp047_m_passages_ci.py`): the input space is 5 × ~540 val rows and per-draw work is an O(keep × 18) argmax, so Rust's expected 10–100× speedup applies only if per-draw *re-inference or feature-space* work is on the table (e.g. re-centring features per draw — that rerun needs the `feat_oof_fold{k}.npy` archives and belongs to NTL-047's remaining half on the primary machine; even that is numpy-scale: ~540×20480 matmuls per draw are 10 GFLOPs total, seconds in torch-on-CPU). Keep the Rust option documented for the two genuine future heavy compute candidates: (a) quantum window/enumeration search if A3's freeze-order probe grows teeth, (b) any cross-fold assembly search over member blends if the copy-like reassembly reaches that stage. Property-test rule unchanged: any compiled scorer needs a Python reference and bit-for-bit differential test before it informs registrations.
- Not Rust: torch inference/LoRA (stays Python/Kaggle), verifier runs (Python only — every compiled substitution is an extra mismatch risk against the host's Python math, see the rotation-cost-model lesson in `kaggle_google/GLM53.md`).

### 7.2 Go — orchestration and reliability

- **Scheduler/submitter daemon (recommended, second deliverable):** the §4.3 cron logic as a single static Go binary: lockfile for slot exclusion, atomic state file, JSON-lines audit log, strict time-zone handling, no network beyond the `kaggle` CLI subprocess. Go's single-binary + stdlib time/LD semantics make it the least-likely-to-break option for something that must run unattended for weeks in WSL. Alternative that is also acceptable: plain cron + shell if the owner prefers zero new toolchains — the design (flag-gate + hash check + pending check) matters more than the language.
- **LB-read/audit CLI (optional):** wraps the daily `kaggle` reads into the append-only ledger (rank snapshots, quota balance). ~150 lines; prevents "hand-copied number" errors. Python is acceptable here too.

### 7.3 What stays Python and why (anti-temptation list)

Member training/inference, OOF generation, clustering, Hungarian assignment, agent notebooks, verifier runs, circuit builders — Python, because that is where the ecosystem is load-bearing and the host runs it. Compile languages are for *our local margins*, not for inventing a second scoring stack. Rule: any non-Python artifact must (a) have a Python reference implementation with a differential test, (b) be pure CLI (no daemon dependency in the scoring path), (c) be registered in the records with the same pre-registration discipline as an experiment.

Alternative methodologies worth one hour of thought each (parking lot, no commitment): polars in Python for parquet-heavy fixes (may make the Rust engine unnecessary — check before writing Rust); GPT-2-style fast-tokenizer alignments for passage-matching analysis; BLAKE3/xxhash fingerprints for dataset dedupe (either language); a tiny protobuf/JSON schema for the cross-session register entries (kills ID collisions structurally).

---

## 8. Improvement loop (how decisions get better over time)

1. **Convert every LB number into a mechanism claim.** "0.520 vs 0.527" is not knowledge; "plain≥centred iff m≤k, k≈2 from the rescore grid" is. Every register row's conclusion field must state mechanism or "no mechanism identified yet" (and then it stays an open question, not a fact).
2. **Noise-floor registry:** a small table in `reports/` listing, per decision, the noise floor used and where it came from (NTL run spread 0.004–0.009 T3; Gemma ±3 tasks — updating as repeats land; Quantum verifier sampling — hash+salt protocol). No decision cites an unstated noise floor. This table is what fixes the §4.1 mistake permanently.
3. **Effect-size gate at pre-registration time:** a row that can't write "expected effect ≥ 2× floor because …" gets `do_not_run` as its default status. The owner can override with one line.
4. **Kill-quickly culture:** TWO consecutive runs failing success criteria = the hypothesis is demoted (see gates), regardless of sunk cost (EXP-045's smoke tests are sunk cost; the quota is not).
5. **Re-plan triggers (pre-committed):** any public method appearing at ≥0.68 on NTL; any Gemma variant clearing +4 tasks twice; any new public quantum structure above our top public components; quota reset date proving materially wrong.

---

## 9. Risk register (current, §10 will shrink it)

| Risk | Tier | Mitigation |
|---|---|---|
| Pool/licence exposure → prize ineligibility late | reduced, not closed | Pool-14 table existed (2026-10-21) — brief claim was stale; remaining closure = extend `POOL_LICENSES.md` with the pub667 copy's three new inputs (Open Pool CC BY-SA, mercurydust A/B, Llama-8B upload) before any final pick |
| `prvsiyan` CC BY vs BY-SA contaminating a derived entry | live | Re-check before any mix includes it; keep it isolated until resolved |
| Fork↔copy gap unexplained → all NTL levers mischosen | live | §3.1 ablation, blocks EXP-045 |
| Gemma day-loss from session-only scheduling | live | §4.3 cron + approval-flag design |
| Hidden m unknown → m-robust head built against wrong target | controlled | Bracket m∈{1,2,3,6} locally before any GPU spend |
| Late OOM in EXP-045 if eventually launched | controlled | Batch-6 config already validated (~4 min, 3 steps); keep groups/batch frozen now so S1/S2 changes one variable (model size) only |
| Quantum repo is local-only git | low | Sun-week manifest export to `kaggle/reports/` |
| Records tend to conflate "probing" with "diagnostics" | policy | §0 rule 7 wording; every diagnostic submission must name the method hypothesis it tests — none may be aimed at discovering the hidden set's *composition* |
| Winners-open-source requirement catching an unclear-authored final | low-mid | Maintain one own-code final candidate; per-entry licence sheets (§5.4) |

---

## 10. Immediate action list (next 48 hours, in order)

1. ~~Verify quota reset date via `kaggle` CLI~~ — pending owner-side read (no programmatic quota endpoint; do it at the next manual login; the plan's date is T4 until then).
2. ~~Licence audit of the 14 pool datasets~~ — **already done as of 2026-10-21** (`name-that-llm/POOL_LICENSES.md`: CC BY 4.0 except prvsiyans-extended CC BY-SA 4.0 + provider terms + 252 `train_regen` leak rows). Remaining: extend the table with the pub667 copy's three new inputs (crtproduction Open Pool CC BY-SA 4.0, mercurydust `ntllm-chatgpt-a-b`, alexchilton Llama-3.1-8B upload) — books a same-day slot.
3. ~~Fork-vs-copy diff workspace + pre-registration~~ — **done 2026-11-04** (NTL-046; factor table in `name-that-llm/reports/ntl046_ablation/README.md`; EXP-045 shelved per §3.2).
4. Gemma: install the cron submitter (approval-flag design), schedule repeats 2/3 — *primary machine; the identical-file repeat submitter exists (`exp046_autosubmit.py`, dry-run tested, not installed per git log) — this item is the install + flag-file gate there*.
5. ~~Set up the Rust rescore workspace; differential test; run the m-grid~~ — **resolved in Python instead** (NTL-047 run: 5-fold × 7 m × 200 draws in minutes from precomputed probabilities; §7.1). Remaining NTL-047 half: faithful subset-centred rerun on the machine holding the feature artifacts.
6. Split D54 into D54a/D54b in the decision log; pre-register Q-EXP-A1.
7. ~~Noise-floor registry table~~ — **done 2026-11-04** (`kaggle/reports/NOISE_FLOOR_REGISTRY.md`; NF-1…NF-9).

*This plan supersedes ad-hoc priority ordering in prior briefs but does not supersede any standing rule. Where it conflicts with owner instructions, the owner wins, and this file gets an appended correction row — never a silent edit.*
