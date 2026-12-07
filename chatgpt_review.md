# Kaggle workspace brief for external review (4 competition projects, 1 already submitted; + 2 tooling folders)

Written 2026-11-03 (late evening UTC) for an independent review. The author is a solo competitor working with Claude Code (an AI coding agent) in a WSL folder `/mnt/c/Projects/Kaggle`. Everything below is taken from the project's own lab notebook (`kaggle/reports/LAB_NOTEBOOK.md`, append-only) and experiment register (`kaggle/reports/EXPERIMENT_REGISTER.csv`). Where something is unknown or unverified it says so.

**Scope:** the workspace `C:\Projects\Kaggle` holds four competition projects (the Paper Track one is already submitted). Sections 2-3 cover the two currently active ones (Name That LLM and the Gemma 4 Developer Agent leaderboard). Section 3B covers the Google Quantum AI compilation project and Section 3C the Gemma 4 Paper Track entry (GraphFaultBench). Section 3D lists two small tooling folders. The first draft of this file omitted 3B-3D by mistake; they are now included. The Paper Track (3C) is submitted and out of scope for further work, so the active projects are NTL, the Gemma leaderboard and the Quantum project. Caveat for 3B-3D: that I re-read them only today and their last full logs are from 2026-10-24.

**What I want from the review** is in the last section. In short: is the strategy sound, and is anything in the method or the reasoning wrong or overclaimed?

---

## 1. The two leaderboard competitions (the other two projects are in 3B and 3C)

| | Name That LLM (NTL) | Gemma 4 Developer Agent |
|---|---|---|
| Task | Classify ~4000 hidden-test passages (40-250 words) into 18 LLMs | Build an agent (Google ADK `agent.yaml` bundle) that fixes software issues, SWE-Bench style |
| Metric | Balanced accuracy | Tasks solved / ~58 public tasks (one task is ~0.017) |
| Train data | 2,699 passages, 150 prompts (`prompt_id`); test prompts are unseen | Task set with snapshots and graphs |
| Format | Code competition: submit a notebook version, output `submission.parquet`, 9 h limit, internet off | Upload `submission.zip`, 1 submission/day, 1 pending at a time, 12 h total for all tasks |
| Deadlines | Entry 2027-01-06, final 2027-01-13 | Entry 2026-11-25, final 2026-12-02 |
| Prizes | 10 x $5k; winners must open-source code | $37k/$18k/$10k plus a $10k small-model (E2B/E4B) bonus |

Constraints that shape everything: shared GPU quota on Kaggle, 5 NTL submissions/day, 1 Gemma submission/day, and large run-to-run noise on both leaderboards.

---

## 2. Name That LLM: what was done and how

### 2.1 Pipeline built (all CPU or Kaggle GPU, group-aware CV by prompt)

- **Baselines on CPU** (GroupKFold by prompt): TF-IDF + LR 0.330; stylometry + gradient boosting 0.261; DeBERTa fine-tune 0.219; 4-view n-gram SVC on train+pool 0.440. A blend plus per-cluster Hungarian assignment reached 0.595 on the local cross-validation at that time.
- **Pool:** 14 public datasets merged into 38,982 passages (later ~25k after filters used in the n-gram experiments). Used for stage-1 training and n-gram fitting. Licence review of the pool datasets has **not** been done (some providers restrict training on outputs).
- **Own LoRA model:** Qwen3-4B-Base, first 24 layers, LoRA r16/alpha32, 8 pooled hidden-state depths with per-depth LayerNorm, two heads: a "plain" per-passage head and a "centred" head that subtracts the group (same-prompt) mean. Two-stage training: stage 1 on pool, stage 2 on train. 5-fold prompt-grouped OOF.
- **Test-time grouping:** the hidden test contains several answers per prompt. I recovered the prompt groups by TF-IDF clustering (threshold 0.97, later compared with 0.85), then used the centred head, Hungarian assignment within clusters, and Sinkhorn balancing.
- **Reference submission ("fork"):** I copied the public notebook `nishantdahal/two-stage-lora-on-the-public-pool` unmodified (credit to its author). It scored **0.592** and remained my best until today.

### 2.2 Leaderboard results (public LB, NTL)

| Submission | Idea | OOF (local) | Public LB |
|---|---|---|---|
| Fork (unmodified public notebook) | public two-stage LoRA ensemble | n/a | **0.592** |
| EXP-001 | fork + own 4B member (w 0.20) + global Sinkhorn | n/a | 0.591 |
| EXP-002 | own LoRA + n-gram + adaptive clustering + per-cluster assignment | fold-0 0.77 | **0.481** |
| Ensemble probe | n/a | n/a | 0.584 |
| EXP-037 | 5-fold LoRA ensemble, centred head with reconstructed groups, no n-gram | OOF 0.6435 | **0.520** |
| EXP-040 | same 5-fold LoRA, **plain head only**, no clustering/assignment | plain OOF 0.556 | **0.527** |
| EXP-042 | unmodified copy of the public 0.667 notebook | n/a | **pending** (submitted 17:05 UTC 2026-11-03, ~8 h run) |

### 2.3 Key findings (with evidence)

1. **Group-aware OOF gains do not transfer.** The centred head looked great locally (plain 0.552 -> centred 0.648 on 5-fold OOF with true groups, +0.10). On the leaderboard the centred submission scored 0.520 and the plain-only probe 0.527. So the +0.10 is not real on the hidden test.
2. **Why (hypothesis, partly supported):** the hidden test seems to have **few passages per prompt**, not 18 per prompt. Evidence:
   - EXP-039 (CPU, saved OOF features): centred head with 25% of rows in a wrong group falls to 0.569, about the plain level; 50% wrong -> 0.530, below plain.
   - EXP-043 (CPU, new today): rescored OOF keeping only m random passages per prompt (50 draws per fold; centred head uses the group mean over only the kept rows). Mean over 5 folds:

     | m passages/prompt | plain | centred | plain+centred | n-gram |
     |---|---|---|---|---|
     | 2 | 0.557 | **0.506** | 0.578 | 0.464 |
     | 3 | 0.548 | 0.563 | 0.591 | 0.465 |
     | 5 | 0.549 | 0.604 | 0.608 | 0.466 |
     | 18 | 0.552 | 0.648 | 0.627 | 0.466 |

     Centred gains +0.10 at m=18 but loses 0.05 at m=2. The leaderboard behaviour matches the small-m picture.
   - Caveat: this is two or three leaderboard points, so no correlation is claimed. The plain-OOF to LB offset (0.556 to 0.527, about 0.03) is not explained.
   - Caveat on "plain+centred at m=2" (0.578 > plain 0.557): EXP-037 used that mix with noisy reconstructed groups and did not show a gain, but it also lacked the n-gram member, so this is not a clean contradiction.
3. **Clustering quality degrades at test scale** (EXP-038, stress test): at threshold 0.97, 1-30% of rows land in a wrong group on test-like sets; at 0.85, 0.6-12%. Pool "groups" can share topics across sources, so these are upper-bound-style numbers.
4. **Noise floors:** seed noise of the 4B plain head is about 0.003 on OOF (EXP-030, 95% CI [-0.007, +0.013]); public community reports up to 0.009 spread on the NTL leaderboard for identical code.
5. **Data volume matters for n-gram** (EXP-018): 25% / 50% / 100% of the pool -> OOF 0.420 / 0.441 / 0.466.
6. **Per-class structure** (EXP-029): 60% of errors are same-vendor (18% expected by chance); glm-5.3, glm-5.3-flash and claude-fable-5 are mutually confused.
7. **Rejected or null ideas:** bigger n-gram capacity (-0.0007), dropping detectable generated sources (-0.016), flagged-row removal (-0.004), frozen small encoders as blend members (no gain), LoRA trained on a "less detectable" pool (no gain).

### 2.4 What the public leaderboard leaders do (read 2026-11-03, from public Kaggle notebooks)

Public leaders score 0.666-0.667 versus my 0.592. I read `alexchilton/name-that-llm-0-667-all-public-what-failed` and the intro of `lightningv08/0-666-qwen3-8-27b-lora-weighted-ensemble`, and listed the sources of `zbigniewkirchner/0-667-pairwise-verifier-matched-external-rows`.

- Chain of public improvements: nlm-v27 0.651 -> Tamrazov 0.654 -> mercurydust V31 0.660 -> ATLAS (source-conditioned likelihood, 20% weight) 0.663 -> Sovereign Gold Apex (pairwise same-model verifier, sibling-style residual, typography evidence) 0.666 -> matched external rows from the Open Pool (198k passages) 0.667.
- Members: Qwen3-8B, 14B and Qwen2.5-7B LoRA24, a 4-view n-gram SVC at weight 12, TF-IDF and distortion members, a complementary frozen-feature stack at 15%, a Gaussian shared-prompt head.
- **Their own failure table matches mine:** their own five-backbone two-stage LoRA blend scored 0.6865 in nested CV but 0.559-0.560 on the board; prompt clusters with centred heads 0.567; "twin" rule 0.588; Hungarian assignment lost 0.009-0.017 every time; extra members moved the score by at most 0.004. They conclude the hidden test has few passages per prompt.
- A forum tip (credited to "GoPain" in their notebook): scoring OOF on **2 answers per prompt** tracks the board (r = 0.91) versus r = 0.13 when scoring on all 18. I have **not** independently verified that correlation. EXP-043 is my first use of that protocol.
- Their own-trained model enters at a small share (7% in lightningv08's recipe).
- The 0.667 notebook needs ~8 h of T4 time for the hidden-test rerun (its ATLAS budget is 8.3 h against the 9 h limit); every input it reads is a public Kaggle dataset or model.

### 2.5 Actions taken today (2026-11-03)

- Probed the plain-only head (LB 0.527) and concluded the centred head and cluster assignment should be dropped. Deferred the 8B/14B retrain indefinitely.
- Made a **private, unmodified copy** of the public 0.667 notebook (`tanjil360/ntl-pub667-copy-zbigniewkirchner-unmodified` v1), checked that its short commit run completed, and submitted it (ref 57955024). Score is pending. This is a copy of other people's public work and is described as such in the submission message.
- Wrote and ran the 2-per-prompt rescoring (EXP-043).

---

## 3. Gemma 4 Developer Agent: what was done and how

### 3.1 Build

- Agent bundles are Google ADK `agent.yaml` files with prompts, skills and a `configs/sampling.yaml`. Models: `gemma-4-{31b,12b,e4b,e2b}-it-qat-w4a16-ct`.
- Local verification: a CPU gold-patch run on 7 tasks confirmed the verifier works (resolved 4, 4 inline_snapshot tasks fail in this environment).
- Local paired screening on fixed task sets (20 tasks, then 31 and a planned 51), comparing a no-guard baseline and a "guard" variant (tool guards, prompt rules, `verify_patch` skill).

### 3.2 Leaderboard results

| Submission | Model / change | Public LB |
|---|---|---|
| 57463370 | E4B, sample prompts, 300 s / 40 calls / 6 min / 60 turns | 0.05 |
| 57501108 | + compile/import safety rules in system prompt | **0.06** (best; rank 64 of ~501 on the small-model board) |
| 57893727 | + guard_v9 (verify-patch rule) | 0.03 |
| 57953904 (EXP-041) | public "Budget-Fit" prompt and budgets (8 min / 28 calls / 240 s / 80 turns, temperature 0.2, thinking 4096), only change `model:` to E4B | pending (submitted ~16:00 UTC) |

### 3.3 Findings

- Local paired screens (n = 20 and 31) cannot rank changes of 1-2 tasks: McNemar p = 1.0 everywhere (e.g. 2/20 vs 3/20, 2/31 vs 1/31).
- Public notebook data says identical files vary by up to ~6 tasks run to run (examples 7, 7, 9, 11, 13 solved), so my 0.03-0.06 spread is within noise. The guard "loss" is not evidence of harm.
- The `verify_patch` guard cannot be enforced in code at `submit_patch` (the harness's tool and callback registries are closed, EXP-032), so it remains prompt-mediated.
- Time is the binding constraint: ~120 tasks in 12 h is about 6 minutes per task. A 12B run with the same cap exceeded the limit.
- Small-model leaderboard: top is 0.10 (10 teams), 0.08 (42 teams), 0.06 (116 teams). The gap from our best to the top is 2-3 tasks. The overall top (31B-class) is 0.29.
- EXP-041 tests an untried hypothesis: the public call-plan prompt and limits help E4B.
- Planned follow-up: resubmit the same file two or three more times (one per day) and compare the **average** to our 0.05-0.06, since one score is not informative.

---

## 3B. Google Quantum AI - Verifiable Quantum Circuit Compilation (folder `kaggle_google`)

**Task.** Submit one zip with three quantum circuits (`invsqrt.kmb`, `dqi.kmb`, `dfthcsos/`). The score is the geometric mean over the three tasks of `reference_cost / our_cost`, so higher is better and the reference submission is 1.0. Costs: invsqrt = Q x (Toffoli + T/4) with phase accuracy checked for all x in 1..3,133,452; dqi = R(eps+) x Q^2 x T (decoder failures allowed but they raise R); dfthcsos = lambda_eff x T x Q with hard floors on Lambda (>49.0) and E_gap (>3.914898) and per-circuit error limits. 5 submissions/day, 2 final picks, ends **2027-01-20**. Owner constraints: US$0 spend, no paid APIs, owner approves every external action.

**Method.** Reproduced the three reference costs exactly with the shipped verifier. Then rebuilt each circuit generator: a Chien-Forney inverse for dqi (E3b), a Berlekamp-Massey decoder with swap-based routing (E6), a rebuilt invsqrt circuit (E7), a structure search for dfthcsos (E4), then a cheaper GF(2^12) tower inverse (E13) and a restored scratch register (E14). Every candidate is sampled-verified with the official verifier on several salts; the logs carry an experiment ledger (`experiment-ledger.csv`), a decision log (D1-D36) and git history. Two AI reviewers (DeepSeek, GLM) and an OpenCode run were used for independent review of v1/v2; E6/E7/E8/v3 onward have **not** been independently reviewed.

**Results (public leaderboard, all read with the Kaggle CLI):**

| Version | Contents | Local expectation | Kaggle |
|---|---|---|---|
| v1 | E2 invsqrt + E3a dqi + E4 dfthcsos | 1.668723 | 1.66872 |
| v2 | dqi -> E3b (Chien-Forney inverse, 315 -> 78 Toffolis) | 1.781812 | 1.78181 |
| v3 | invsqrt E7-b2 (4.90x), dqi E6-d6 (5.85x), dfthcsos E4 c11L (1.09x) | 3.1505-3.1732 | 3.16080 |
| v4 | dqi -> E6-d6a1 | 3.182-3.196 | 3.17437 |
| v5 | dqi -> E14 c13r1 (cheaper tower inverse + restored register) | projected ~3.251 (model) | **3.26938** (just checked) |

Per-task ratios to the reference: invsqrt ~4.9x, dqi ~6x, dfthcsos 1.09x (weakest, thinnest margin: E_gap passes by 1.83%).

**Standing against the field (as of 2026-10-24):** 390 teams, we ranked about 241 with v3; top-1 was 12.7, top-5 10.9, top-10 9.9. Third-party (unverified) reports suggest invsqrt ~165k, dqi ~2.3e12 and dfthcsos ~2.35e9 are achievable, which is roughly 2.6x, 1.8x and 1.3x better than ours. I have not re-checked the leaderboard today.

**Findings and cautions.**
- Local arithmetic matched Kaggle for v1/v2 exactly; for v3-v5 Kaggle landed inside or slightly below the local salt range (the hidden dqi salt is not ours). v4 came in about 0.008 below the local preflight range, consistent with more phase errors on the hidden stream.
- Verification is **sampled** (seeded by circuit hash plus a salt), so a pass is evidence, not proof. dqi shows 3-11 phase errors per 102,400 shots, and the c13 candidate was blocked once because the S[35..] zero-register assumption failed on BM-failure shots; E14 fixed this by hosting differently. A worse hidden salt costs a few percent, not correctness, by the model.
- Candidates E2 and E4 regenerate byte-identically; the E4 optimiser run itself has no saved driver script.
- Open items: independent review of E6-E14 and the v5 submission; dfthcsos (1.09x) is the biggest remaining gap; owner decisions pending on reusing public notebook code.

---

## 3C. Gemma 4 Developer Agent **Paper Track** - GraphFaultBench (SUBMITTED, closed) (folder `kaggle_oct`; `kaggle_oct_public` and `kaggle_oct_release_proposal` are staging copies of the same repo)

**Task.** A solo Paper Track entry (a written paper plus optional code, not a leaderboard score): $35,000 pool, $10,000 Best New Resource, **deadline 2026-11-12 23:59 UTC**, 3,000-word writeup, AI-assistance disclosure required.

**What it is.** GraphFaultBench is a benchmark harness that applies deterministic, severity-graduated corruption operators to statically-built code dependency graphs (five operators, including edge deletion and `stale_rewire`) and scores five retrieval/localisation policies (`bm25`, `graph_expansion`, `fixed_hybrid`, `repomap`, an adaptive `DiagnosticGate`) on real **Loc-Bench V1** issue-localisation tasks. Metrics: Hit@k, MRR, strict accuracy, clustered bootstrap CIs. A secondary demonstration reranks a fixed candidate pool with a real Gemma 4 E2B checkpoint.

**Method and process.** Pre-registered pilot (three repos, then six) with a separate dev/eval split enforced by assertion, a pre-registered holdout (95 tasks, six unseen repositories), an audit trail (60 CPU tests, a decision log, a baseline audit, a threats-to-validity document, a bootstrap audit and an independent re-scoring audit of the reranker). Rules (deadline, prize, rubric) were confirmed on the live Kaggle pages and the owner self-certified eligibility.

**Findings (reported honestly as a negative / mixed result).**
- No adaptive fallback policy tested is supported as a validated reliability mechanism. On the healthy graph `fixed_hybrid` and `bm25` solve almost the same tasks, i.e. little graph headroom (the draft's claim "exactly the same 18 of 54" was corrected: one task each way).
- Holdout: healthy fixed_hybrid minus bm25 = +0.021, CI [0.000, 0.046], all from Django; the gate selects `fixed_hybrid` on 855/855 rows (so the gate is effectively inactive).
- Gemma E2B reranker (v2): hit@5 0.398 vs 0.333, paired CI [0.036, 0.097], pool ceiling 0.417; 7 calls over 6 tasks gained, none lost; independently rescored with 0 mismatches. Kept as secondary, non-held-out evidence.
- Audit findings that limit the claims: bootstrap CIs rest on only six repository clusters (exact enumeration differs from stored CIs by at most 0.016); `repomap` has a dangling-pseudo-node defect, quantified post hoc (hit@5 changed by at most net two tasks); the gate's `reference_node_count` is oracle-like and abstain never fires; the holdout was pre-registered but not strictly blind; effective sample is 54 tasks, not the row count.

**Status.** The owner confirmed on 2026-11-03 that the Paper Track writeup is **already submitted** (deadline 2026-11-12 was not at risk). I did not verify which Kaggle writeup card is the submitted one (the browser extension was not connected, and the CLI does not track writeups). An older log (2026-10-22) mentioned two cards on the Writeups tab, so which version is the live one is taken on the owner's word. The revised drafts in `submission/REVISED_PAPER.md` were, per the logs, not uploaded by me. This project is now **closed from my side: no more work is planned on it**. The owner also decided to target postgraduate entry in 2028 with peer review during 2027; nothing has been posted to arXiv, Zenodo or elsewhere, and a Loc-Bench V1 redistribution decision was recorded as "proposal only; nothing pushed".

---

## 3D. Tooling folders (no competition)

- `kaggle-claude`: small GPU/model probe scripts from 2026-09-25 (`gpu_test.py`, `model_probe.py` loading `Qwen/Qwen3-14B-AWQ`, `gptqmodel_probe.py`, `package_probe.py`) with a kernel metadata file; used to learn what a Kaggle GPU environment supports. No results recorded in the folder.
- `kaggle-mcp`: a local MCP server (`server.py`) and install/repair scripts for a "DeepSeek bridge", an experiment from 2026-09-25/26 to drive a Kaggle job from an agent. Several `.backup` files and repair scripts indicate it took multiple repair passes. Not part of any submission. It has hard-coded paths under `/home/buraqbee/` (another machine/user), so it is not portable as is.

---

## 4. Plan (written now; nothing below is launched)

**NTL**
1. Wait for EXP-042 (public 0.667 copy). Expected about 0.66-0.67 if it reproduces. If it fails or scores low, read the run log first.
2. If it reproduces, it becomes the base; the 0.592 fork retires. Do not spend GPU time on my own LoRA/8B/14B retrain, centred head or assignment.
3. Only then consider one pre-registered change at a time on top of it, for example adding my 4B plain-head member at small weight, or the ATLAS weight. The public evidence says such members add at most about 0.004 while identical code varies by up to 0.009, so any gain under about 0.01 from one run is treated as noise. Group-aware changes get judged at m=2 passages per prompt, with m=18 as an upper bound only.
4. Possible but unresolved: whether it is worth rebuilding something closer to the leaders' Open Pool (190k rows vs my ~25k), since both leaders credit that data plus the n-gram SVC at weight 12 for much of the lift.
5. Housekeeping not done: fitted blend weights, a licence review of the pool datasets, WSL disk compaction.

**Gemma (leaderboard)**
1. Collect the EXP-041 score. If it is not clearly above 0.06, resubmit the same file on later days and average.
2. Only after that, consider prompt changes toward the $10k small-model prize (top 0.10).
3. Standing rule: no GPU launches or submissions without the owner's explicit approval.

**Quantum compilation (3B)** - plan stated in the project logs, not decided today: independent review of E6-E14 and v5 first; then the weakest task, dfthcsos (1.09x), then dqi/invsqrt gaps to the reported 2.3e12/165k levels. No new submission without owner approval (5/day, 2 final picks).

**Paper Track (3C)** - submitted; no further work planned. Focus is now on the other three projects.

**Priority and time-split question for the reviewer:** with three active projects and one person, deadlines are Gemma leaderboard 2026-11-25 (entry) / 2026-12-02 (final), NTL 2027-01-06 / 2027-01-13, Quantum 2027-01-20 (and the Paper Track is already submitted).

---

## 5. Honest limitations and open issues

- **Reproducibility gaps in my own record:** EXP-036 is not recoverable (empty), several git revs are "unknown (reconstructed)", and EXP-034/035/037 were reconstructed from artefacts after the fact. The lab notebook says so.
- **The NTL hidden-test structure is unknown.** "Few passages per prompt" is inferred from my probes and from public discussion. It is not measured.
- **OOF vs LB offset (0.03) for the plain head is unexplained** (possible ordinary test shift plus noise).
- **Several conclusions rest on two or three leaderboard points** (plain 0.527, centred 0.520, fork 0.592). Public noise of up to 0.009 means even those differences need care.
- **Gemma:** local screens have too little power; the guard hypothesis was never resolved (it did not help and may not hurt).
- **Licensing:** the NTL pool (public datasets) has not had its terms reviewed; code must be open-sourced (OSI) if I win a prize.
- **Provenance:** my best NTL score is entirely other people's public work. My own model has never improved on it on the leaderboard (0.591 vs 0.592, then lower).
- I have read only one of the three public 0.66x notebooks in full; the other two were read in part.
- Sections 3B-3D were re-read quickly today from the logs, not re-verified; numbers in 3B/3C come from the project's own records except the v5 Kaggle score, which I read from the CLI.
- The Quantum and Paper Track projects have had less independent scrutiny than NTL; AI reviewers were used for v1/v2 only.
- Across projects the same pattern recurs: sampled or small-sample local evidence that does not carry to the hidden evaluation (NTL OOF vs LB, Gemma local screens, Quantum salts). I would like a view on whether that is a method problem or just noise.

---

## 6. Questions for the reviewer

1. Is the conclusion "the centred head and assignment tricks are a trap; use plain per-passage methods plus a strong n-gram and external data" sound given the evidence in 2.3? What would make you doubt it?
2. Is the 2-per-prompt validation a sensible proxy? How would you test it properly with only three leaderboard points?
3. For NTL, what is the best use of the remaining time and quota (deadline 2027-01-13): reproduce and lightly tune the public chain, rebuild data (Open Pool-scale), or something else? Where would a solo competitor have an edge over the public chain?
4. For Gemma, given noise of about +/-3 tasks per run, how should one decide between prompt variants with one submission per day? Is "average of repeats of the same file" the right design, and is it worth it for a 0.10 prize threshold?
5. Any methodological errors in how I derived or reported the numbers above (for example the paired bootstrap, the m-passages simulation, or the noise-floor claims)?
6. Anything in this plan that is ethically or legally risky (using public notebooks and datasets, the pool licences, open-sourcing requirement)?
7. With three active projects and one person, how would you split the remaining time? Gemma has the nearest deadline (2026-11-25 entry) but is noise-limited and a small-model prize needs only ~2-3 more tasks; the Quantum project is climbing steadily (3.27) with a deadline of 2027-01-20; NTL hinges on the pending public-notebook copy.
8. For the Quantum project: given sampled verification and a hidden salt, how much safety margin should be kept before choosing the 2 final submissions? Is a 1.83% E_gap margin on dfthcsos acceptable?
