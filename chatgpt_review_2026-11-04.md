# Kaggle workspace brief for external review, update of 2026-11-04 (evening, UTC+6)

This replaces the 2026-11-03 brief (`chatgpt_review.md`, left unchanged). The author is a solo competitor working with Claude Code (an AI coding agent) in a WSL folder `C:\Projects\Kaggle`. Sources: the append-only lab notebook (`kaggle/reports/LAB_NOTEBOOK.md`), the experiment register (`kaggle/reports/EXPERIMENT_REGISTER.csv`), the quantum ledger/decision log (`kaggle_google/experiment-ledger.csv`, `decision-log.md`) and Kaggle CLI reads made today. Anything not verified is marked. **Please review the reasoning and the plan, and tell me what I got wrong or overclaimed.**

## 0. What changed since the last brief

1. **NTL:** the unmodified copy of the public 0.667 notebook scored **0.663** (my best by far). My own models still have never beaten the third-party fork (0.592). I started a small own-code experiment (Qwen3-8B member); it is prepared but not launched.
2. **Gemma:** EXP-041 (public "budget-fit" prompt on E4B) scored **0.05**, within noise of my 0.05-0.06. I began a pre-registered repeat design (same file, one submission per day) and built two single-variable follow-ups, not yet submitted.
3. **Quantum:** my own circuits score 3.27; a portfolio assembled from **public** circuits (v7) scored **24.47034**. I analysed whether 30+ is reachable by incremental work, concluded it is not, and **put the project on hold** at 24.47.
4. **Process:** two parallel record sets (two sessions/machines) had reused the same experiment IDs; merged without deleting anything. New NTL rows now use an `NTL-` prefix.

## 1. The three active projects at a glance

| | Name That LLM (NTL) | Gemma 4 Developer Agent | Quantum compilation (VQCC) |
|---|---|---|---|
| Metric | balanced accuracy, 18 LLMs, ~4000 hidden passages | tasks solved of ~58 (1 task = ~0.017); hidden evaluation | geometric mean of 3 cost ratios (higher = better) |
| Best own score | 0.592 fork (third-party code); own models 0.481-0.527 | 0.06 (E4B) | 3.27 (own); 24.47 (assembled from public circuits) |
| Best overall | **0.663** (copy of public 0.667 notebook) | 0.06 | **24.47** (public portfolio) |
| Field | public leaders 0.666-0.667 | small-model top 0.10; overall top ~0.29 | 2,238 teams; top-1 28.83, top-5 26.94; 466 teams at or above 24.47 |
| Limits | 5 submissions/day, code competition, ~8 h per run | 1 submission/day, 1 pending; 28 tool calls and 8 min per task | 5/day, 2 final picks, verifier is sampled |
| Deadlines | entry 2027-01-06, final 2027-01-13 | entry **2026-11-25**, final 2026-12-02 | final 2027-01-20 |

Standing rules I work under: one project and one task at a time; pre-register before running; the owner approves every submission, GPU launch, download or external action; $0 external spend; the Paper Track project (already submitted) is closed and untouched.

## 2. Name That LLM

### 2.1 Results (public LB)

| Submission | What | LB |
|---|---|---|
| Fork (unmodified public notebook) | two-stage LoRA ensemble (third-party 8B + 14B + n-gram) | 0.592 |
| EXP-001 | fork + my 4B LoRA member at weight 0.20 | 0.591 (my member adds nothing) |
| EXP-002 | own LoRA + n-gram + clustering + assignment | 0.481 |
| EXP-037 | 5-fold own 4B, centred head with reconstructed groups | 0.520 |
| EXP-040 | same, plain head only | 0.527 |
| **EXP-042** | **unmodified copy** of public notebook `zbigniewkirchner/0-667-pairwise-verifier-matched-external-rows`, credited as a copy | **0.663** (ref 57955024) |

The copy reproduced to within 0.004 of its claimed 0.667, inside the up-to-0.009 run-to-run spread seen in public reports for identical code.

### 2.2 Findings carried over (unchanged evidence)

- Group-aware OOF gains do not transfer: the centred head looked +0.10 locally (true groups, 18 passages per prompt) but scored 0.520 on the board. Rescoring OOF at m passages per prompt (EXP-043): centred minus plain is +0.10 at m=18 and **-0.05 at m=2**; plain+centred is +0.02 at m=2. Hypothesis: the hidden test has few passages per prompt. This rests on probes and public discussion, not measurement.
- Clustering of test passages into prompt groups degrades at test scale (1-30% wrong groups at threshold 0.97).
- Seed noise of my 4B plain head is ~0.003 OOF; plain OOF 0.556 vs LB 0.527 (offset ~0.03, unexplained).
- The leaders' own failure table matches mine (their nested-CV 0.6865 vs board 0.56; Hungarian assignment lost 0.009-0.017 every time).

### 2.3 New today

- **EXP-044 (records analysis, CPU):** the fork's 0.592 is a third-party 8B + 14B + n-gram system; my 4B at weight 0.2 gives 0.591 and alone 0.527. The gap is **member size**, not the head or the assignment tricks.
- **Quota fact (owner-reported):** 8h58m of a 30 h weekly GPU quota remains; reset about 2026-11-06 23:20 UTC (owner estimate, not verified). One NTL-length run remains until then.
- **EXP-045 (owner chose "option A": train my own Qwen3-8B member, one-experiment exception to the rule against retraining).** Hypothesis: 8B beats my 4B member on fold 0 (plain head 0.5333 for 4B; success = plain fold-0 >= 0.5633 and paired-bootstrap 95% CI lower bound > 0).
  - Smoke 1 failed with CUDA OOM in stage 2; smoke 2 (groups per batch 6 -> 3) ran to completion in ~4 min, only 3 stage-2 steps, no step-time or memory logged.
  - Because batch size changed, any S1/S2 result now has **two changed variables** (model size and batch size); this is recorded.
  - S1 (stage 1 on the pool, estimated 8-10 h, **unmeasured**, 38,000 s budget, logging added) is prepared and syntax-checked but **not pushed**. It waits for the quota reset and a separate approval. S2 needs another approval. A late OOM is still possible.
- Even if the 8B member helps, the public evidence says extra members move the score by at most ~0.004; the question is whether EXP-045 is worth the quota at all (see questions).
- A licence/provenance review file for the pub667 copy exists (`LICENSE_REVIEW_pub667_copy.md`); I have not re-read it today. The licences of the 14 pool datasets are still **not reviewed**.

## 3. Gemma 4 Developer Agent

### 3.1 Results

| Submission | Change | LB |
|---|---|---|
| 57463370 | E4B, sample prompts | 0.05 |
| 57501108 | + compile/import rules | 0.06 |
| 57893727 | guard_v9 (verify-patch rule) | 0.03 |
| 57953904 (EXP-041) | public budget-fit prompt + budgets (8 min / 28 calls, temperature 0.2, thinking budget 4096), model changed to E4B | **0.05** |

A parallel record set (another session/machine) also scored guard_v9 in the real harness (0.03 vs 0.05/0.06) and calls it a regression; I read that as consistent with noise, not evidence of harm. Local paired screens (n = 20-31) cannot separate 1-2 tasks (McNemar p = 1.0).

### 3.2 Pre-registered plan (EXP-046/047/048)

- **EXP-046:** submit the byte-identical EXP-041 file (sha256 `03d49c8d0bd2af1803de656bfed2bedae2ad7ca02ca1055cecfa818c93fc02a2`) once per day. Repeat 1 (ref 57984680) was submitted 2026-11-04 12:38 local and is **still PENDING** (~9 h; EXP-041 took 20+ h). Repeats 2 and 3 are scheduled for 11-05 and 11-06, with tries every 2 hours from 16:xx to 22:xx so a slow previous run does not lose the day. Each try submits only if the previous run is COMPLETE, nothing is pending, and the file hash matches. The jobs are session-only (the Claude session must stay open and the PC awake). A standalone cron-based script exists but was **not installed**.
- **Decision rule (all three experiments):** a variant counts as better only if its mean exceeds the EXP-046 mean by **more than the observed spread of the repeats** (max-min; SD also reported); otherwise no change is adopted. Scores are rounded to 2 decimals, so differences below ~0.02 are below the number's resolution. A variant with fewer than 2 complete runs is "provisional". An analysis script implements this and is unit-tested.
- **EXP-047 (V-A):** one change, `thinking_budget` 4096 -> 1024. Built and validated, **not submitted**. Planned start Saturday 2026-11-07 if repeat 3 is COMPLETE, with a separate approval per submission, at least 2 daily runs. My estimate: P(inconclusive) ~70%.
- **EXP-048 (V-B):** one change, remove the three graph tools from `agent.yaml` (the prompt already says they "usually return nothing"). Built and validated, **not submitted**; queued behind EXP-047 until it has >= 2 complete runs. P(inconclusive) ~75%. Untested risk: the platform may treat a shorter tool list differently.
- A fourth option (V-D, mandatory py_compile rule) was not recommended.

### 3.3 Honest assessment

The whole design costs about 7 submission days of the remaining 21 before the entry deadline (2026-11-25), to detect an effect of maybe 1-3 tasks against a noise of about +/-3 tasks. The small-model prize line is ~0.10 (2-3 tasks above my best). I expect the design to be inconclusive most of the time; please tell me whether it is the right use of the days.

## 4. Quantum compilation (VQCC)

### 4.1 Scores and provenance

- Own circuits (E2-E14): best 3.26938 (v5). Every candidate verified with sampled checks only (seeded by circuit hash plus a salt), so a pass is evidence, not proof.
- **v7 = 24.47034** (ref 57969532, owner-approved submission). It combines the **public** `syed3000` invsqrt, dfthcsos and dqi circuits (v6 used the public invsqrt/dfthcsos with my dqi; v7 also uses the public dqi). The notebooks state an Apache-2.0 licence; I recorded the provenance and checked the verifiers locally. One licence mismatch on a different public source (`prvsiyan`, CC BY vs CC BY-SA) is **not yet re-checked**. My result is essentially other people's work, and I describe it that way.
- Score is the geometric mean of three ratios. Cost formulas: invsqrt = Q x (Toffoli + T/4); dqi = R(eps+) x Q^2 x T; dfthcsos = lambda_eff x T x Q. Reaching 30 from 24.47 needs about **1.84x on the product** of the three ratios.

### 4.2 Q3a/Q3b: is 30+ reachable? (CPU only, no circuit builds, no submissions)

Source: a public negative-results dataset by another competitor (`manwithacat/vqcc-chemistry-negative-results`, Apache-2.0; 176 ledger rows). **All its numbers are author-reported and not re-verified by me**, except where I re-derived them from the shipped circuits as noted.

- **dqi (Q = 891):** the verifier's reference instance has n = 70 syndromes over GF(2^12), so syndrome registers alone need 840 qubits; my 891 is 6% above. The Q^2 lever is capped at about 1.125x. The ledger gives an exchange rate of 0.225% per qubit and documents ~40 failed attempts to remove even one qubit.
- **invsqrt (62 qubits):** 233 ANDs above the rank floor in 1,154, all in width-locked segments; one exact window win saved 0.06%.
- **dfthcsos (chemistry), cost 314,648,158.74 = lambda_eff 47.038 x T 15,629 x Q 428.** I decomposed T from the shipped circuits: angle loaders 8,976, inner state prep 4,086, Givens 2,250, outer prep 317. There are 15 angle circuits, each about 299 CCX. The angle table is 1363 x 75 with 685 of 2048 addresses unused, and the circuits already exploit them as don't-cares. A static model of banked (SelectSwap) lookup shows it cannot beat the frontier loader (722 per circuit at lambda=2; lambda >= 3 breaks the 128-qubit cap). The lambda gap floor (~46.8) is at most ~1.7% away.
- **Correction I made:** an earlier estimate of 1.065x for a J=4 banked lookup used the old 12-bit factorisation; the static model showed there is no gain on the current 8-bit frontier loader.
- **Conclusion:** the best realistic score from catalogued ideas is ~24.5-25; the public leaders (top-5 26.94, top-1 28.83) must hold a method I cannot see. Decision D54: **hold v7**; do not start new optimisation unless a new public structure appears. One small idea (A2, constrained lambda refit, at most +0.1%) is pre-registered but not run.

## 5. Records and repository state

- Parallel record sets had reused experiment IDs EXP-033 to EXP-045 for different experiments (e.g. EXP-034 to 039 are NTL in one and Gemma in the other). I merged the repository keeping **all rows from both sides** (nothing renamed or deleted) and added a note row. New NTL rows now use the prefix `NTL-` (next NTL-046); Gemma continues as `EXP-`. Please say if you see a better scheme.
- For `guard_v8/.../verify_patch.py` I took the remote version (its hash matches the hash in the remote register); other conflicting files were byte-identical.
- The quantum folder is a separate git repository with no remote; its commits are local only.
- Known gaps from before still stand: EXP-036 (local record set) not recoverable, several reconstructed git revs.

## 6. Limitations and where I might be wrong

- NTL: "few passages per prompt in the hidden test" is inferred, not measured. Conclusions rest on two or three leaderboard points. The plain OOF-to-LB offset is unexplained. EXP-045 will carry two changed variables.
- Gemma: a repeat design with 3-4 runs per arm has little power; I only compare means against a spread estimated from 3-4 points.
- Quantum: my 24.47 is not my own work; the lever analysis used another competitor's author-reported data and my static analysis of public circuits, no builds. The 1.125x cap and "~24.5-25 ceiling" are model-based.
- Process: much of the log was written by the same AI agent that did the work. A single AI cannot independently review itself, which is one reason I am asking you.
- Not re-verified today: Paper Track status (owner says submitted), licences of the NTL pool datasets, the weekly Kaggle quota reset date.

## 7. Questions for the reviewer

1. **Gemma design:** with noise of about +/-3 tasks, is "repeat the same file three times, then compare variant means to the repeat mean and spread" a sound rule at n = 3-4? Would you drop the repeats, test the variants directly, or spend the days differently given the 2026-11-25 entry deadline and a 0.10 prize line? Is changing thinking budget and tool list (single-variable, one at a time) the best use of two variants?
2. **NTL:** I have a 0.663 copy and about one run of GPU quota per week. Is training my own 8B member (EXP-045, ~10 h GPU) worth it when public evidence says extra members add <= 0.004? What would you do instead with the remaining weeks to the 2027-01-13 deadline (e.g. data scale, weights, nothing)? Is it acceptable to submit a public copy as my entry, and what would you check about licences and prize eligibility (winners must open-source)?
3. **Quantum:** Is "hold at 24.47 and stop" correct given the ledger evidence, or would you invest in a different decoder architecture for dqi (the only Q^2 lever, with an 840-qubit floor)? Is it reasonable to treat author-reported negative results as evidence without re-running them?
4. **Method:** any errors in how I treat leaderboard points as T6 evidence, the m-passages simulation, the A1 static model of banked lookups, or the noise-floor claims?
5. **Allocation:** with Gemma entry in 21 days, NTL in ~2 months and Quantum on hold, how would you split the time? Is holding the strongest-looking project (Quantum, deterministic verifier) in favour of the noisiest (Gemma) the right call?
6. **Process:** the merge kept both record sets and added an `NTL-` prefix. Any better practice for append-only logs shared by two parallel sessions?
7. Anything ethically or legally risky: using public notebooks/circuits as the basis of scored entries, pool dataset licences, the open-sourcing requirement.
