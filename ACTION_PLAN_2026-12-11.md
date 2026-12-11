# Warroom Agentic Action Plan — 2026-12-11

**Author:** Claude Code (commander-level review)
**Supersedes for planning purposes:** `WARROOM_FOCUS_PLAN.md` (2026-12-08). Status facts remain in `MASTER_STATUS_2026-12-07.md` until the next status refresh.
**Scope:** Every live competition: Name That LLM (NTL), Generalist Gaming Agent (GGA), Google VQCC (Quantum), Santa 2026.
**Evidence base:** The documents in this repo only. The competition code lives in the `kaggle/`, `kaggle_google/`, `kaggle_oct*` submodules, which are **not checked out in this cloud session**, and kaggle.com is not on this session's network allowlist. Every live number below is therefore as of the last recorded status (2026-12-07/08) and **must be refreshed** (step D0-1) before anyone acts on it.

---

## 0. Session review: what I found

| # | Finding | Severity | Action |
|---|---|---|---|
| R1 | The status ledger is 3 days stale. The last commit (12-08) says the NTL 8B kernel is RUNNING and the GGA eval kernel COMPLETED at **0.456**. Neither result has been verified against the gate in writing. | High | D0-1 |
| R2 | The test suite **failed at collection** (`Tuple` not imported in `warroom/utils.py`). That broke 3 test modules, so the "red-team remediation" commit was never green. **Fixed in this session:** 181 pass, 1 skipped. | Medium | Done; add CI (§6) |
| R3 | The GGA figure of 0.456 is a **local/kernel mean**, not a leaderboard score. Your own notes say local hold-out does not predict the board. The best board score is still 0.353 (leader 0.588). | High | GGA-G1 |
| R4 | The plans disagree on the NTL deadline: the focus plan says "submission deadline 2027-01-06" and also "2027-01-13". | Medium | D0-2: confirm both entry and final dates on the Rules page |
| R5 | The "Quantum Advantage Assessment" workspace (VQC for NTL, QAOA for GGA) is **not a competition**. It also has close to zero expected value against classical baselines on these problems, yet it holds 17% of GPU and 40% of NVIDIA API budget. | Medium | Demote to backlog (§2) |
| R6 | The 2026-12-05 independent review found that every board gain came from adopting external artefacts, not from internal mechanisms. The process is excellent, but too many experiments target effects below instrument resolution. | Strategic | Shapes the whole plan |
| R7 | The prize-eligible VQCC stack (v10) is built on third-party components (Rithvik 37q invsqrt, syed dqi/chem). Their **licence and redistribution rights** need the same scrutiny that removed the NTL 0.73 copy. | High | Q-G0 |
| R8 | The `competitions/*` workspaces are empty in git. Real state lives in the submodules and in `/tmp/opencode/...` on the workstation. Kernel sources in `/tmp` will be lost on reboot. | Medium | D0-3 |

---

## 1. Can we win first prize everywhere? No, so maximise expected prize money

I'm challenging the brief deliberately. Planning as if first place is reachable in all four competitions would spread effort evenly, which is exactly the failure mode the 12-05 review identified. Gaps as last recorded:

| Comp | Prize structure | Our eligible best | #1 / prize line | Gap | Time left | P(1st) | P(any prize) | Verdict |
|---|---|---|---|---|---|---|---|---|
| **GGA** | $50k, 5 prizes | 0.353 LB (0.456 local, unverified) | 0.588 #1 | −0.235 LB | ~11 weeks (to 2027-03-01) | Low but **highest of the four** | Moderate | **Primary bet** |
| **VQCC** | Prizes (check Rules) | **32.00 GM** (v10, bar 1) | 35.27 #1; top-5 ≈ 34.1 | −3.27 GM | ~5.5 weeks (final 2027-01-20) | Low | Moderate (top-5) | **Secondary bet** |
| **NTL** | 10 × $5k | ~0.52–0.55 LB own code | ~0.708 prize line; #1 ~0.77 | −0.16+ | ~4.5 weeks (final 2027-01-13) | ≈0 | Low; conditional on N1 | **Conditional**: one decisive lever, then decide |
| **Santa** | Prizes (check Rules) | 125,065 | ~122.6k | −2.0% (~2,480 instr.) | ~7 weeks (final 2027-01-28) | ≈0 with current methods | Low | **Maintain**, plus one time-boxed pivot |

**Portfolio allocation (effort and GPU), replacing the 12-08 caps:**

| Lane | Share | Rationale |
|---|---:|---|
| GGA | 35% | Longest runway and a generalisation-heavy task, where careful engineering beats leaderboard tuning |
| VQCC | 25% | Gains are deterministic and verifiable (qubit/Toffoli counts), and the lever values are already known |
| NTL | 25% until the N1 gate (2026-12-18), then 0–25% | One high-leverage, licence-clean idea remains (§3.1); everything else is below the noise floor |
| Santa | 10% | Daily merges are cheap and certain; one pre-registered new-method probe |
| Infra / quantum research | 5% | CI, status automation; quantum-advantage work goes to the backlog |

---

## 2. Operating model for the agents

**Loop (every lane, every working session):**

```
commander: refresh status → pick top item from lane queue by (expected gain × P(success)) / cost
   → specialist executes against a PRE-REGISTERED gate (metric, threshold, n, kill rule)
   → validation-auditor checks the gate independently
   → red-team-reviewer challenges any claimed gain > noise floor or any submission candidate
   → commander: PROMOTE / KILL / REVISE, logged in DECISION_LOG + EXPERIMENT_REGISTER
   → owner go/no-go for any submission or GPU kernel > 4 h
```

**Rules I'm adding (best practice, not optional):**

1. **Minimum detectable effect before compute.** No experiment runs unless its expected effect exceeds 2× the lane's measured noise floor (the NTL NF-1…NF-9 registry; GGA run-to-run SD; VQCC is deterministic, so any gain counts).
2. **Time-boxes and kill rules on every exploratory line**, written before launch. Three consecutive zero-gain passes close a method family (Santa already follows this).
3. **Licence gate before integration, not before submission.** Any external weight, dataset or code is licence-audited before it enters an eligible build (lessons from NTL R7 and VQCC R7).
4. **Concurrency:** at most 2 Kaggle GPU kernels (platform limit) and 3 specialist sessions (AGENTS.md §12). GPU slots are the binding constraint, so the commander books them a day ahead.
5. **Status automation:** one script per lane pulls Kaggle submissions, leaderboard and kernel status into `MASTER_STATUS_<date>.md` daily. This removes the R1 staleness class entirely. Today it is done manually.

**Agent-to-lane mapping:**

| Lane | Lead | Builders | Gatekeepers |
|---|---|---|---|
| GGA | ml-architect | algorithm-engineer, data-engineer | validation-auditor, red-team-reviewer |
| VQCC | algorithm-engineer | quantum-researcher | validation-auditor (official verifier, 3 salts) |
| NTL | ml-architect | data-engineer, research-scientist (licence + model mapping) | validation-auditor, red-team-reviewer |
| Santa | algorithm-engineer | research-scientist (new-method scan) | validation-auditor (`validate`/`referee`/`elf_verify`) |
| Cross-lane | competition-commander, experiment-manager | — | — |

---

## 3. Lane plans

### 3.1 NTL: one decisive lever, then a hard decision

**Diagnosis.** We're short on reader strength, not on tricks. Hard assignment is dead (board −0.009 to −0.017; documented in NTL-076). The 0.73 public recipe gets most of its margin from **causal-likelihood features**: per-token log-probabilities of each text under candidate LLMs. It was rejected because its *GGUF mirror datasets* have unknown licences. **The technique itself is not the licence problem; the mirror's provenance is.**

| ID | Lever | Expected gain | Cost | Gate / kill |
|---|---|---|---|---|
| **N0** | Read the `ntl076-gpu-8b-s1` log: `loaded truncated fp16 base`, `saved stage 1`, `s1.pt True`, no OOM. If clean, push `-folds`. | 8B plain OOF; prior fold-0 +0.039 vs 4B | ~1 kernel | OOF > 0.58, otherwise stop 8B spend |
| **N1** | **Licence-clean likelihood features.** (a) research-scientist maps each of the 18 label models to an open-weight model whose **upstream** licence allows redistribution: the model itself, a same-family sibling, or a public base. (b) Quantise from the official upstream weights ourselves, publish as **our own** Kaggle dataset with the licence attached. (c) Compute mean, variance and quantile token log-prob features for each text and stack them with lora_plain + ngramG + Sinkhorn. | The public recipe suggests most of the 0.55 → 0.73 gap. **Unverified until measured.** | 2–4 days of engineering; GPU for scoring the 40k pool | Gate by 2026-12-18: likelihood-only OOF ≥ 0.50 **and** blend OOF ≥ 0.62. Kill on miss. |
| N2 | Runtime feasibility of N1 inside the 9 h offline limit (test size × models × tokens/s on the allocated GPU) | Needed for eligibility | 0.5 day CPU estimate + 1 probe | Must fit in ≤ 7 h with headroom, or drop models by marginal gain |
| N3 | Keep Sinkhorn in inference; **never** hard assignment | +0.004 | Nil | Already decided |
| N4 | Record score of unscored submission 59472723 | Information | Nil | — |

**Decision on 2026-12-18:** if N1 passes, NTL takes 25% through the final with a licence-clean 0.62–0.70 target (a top-10 prize is plausible). If N1 fails, NTL drops to 0% beyond a final safe submission, and the budget moves to GGA. **Uncertainty:** the redistribution terms of the specific GLM/other weights are version-specific. Verify on the upstream model card, not from memory.

**Final selection (by the entry deadline, confirm the date per R4):** two picks, both licence-clean: (1) best honest-OOF blend, (2) a safer variant with lower OOF–LB divergence risk. Write the pick runbook a week before (lesson from Gemma).

### 3.2 GGA: primary prize bet

**Diagnosis.** 32 unseen real-time games, 4 public. The score is a mean of per-game normalised scores, so **breadth beats depth**: a generic agent that scores *something* on 28 hidden games outperforms one that masters the 4 public ones. Human baseline 0.701, leader 0.588.

| Phase | Dates | Work | Gate |
|---|---|---|---|
| **G1 Calibrate** | 12-11 → 12-14 | Submit the 0.456 kernel stack (owner go). Build a **local→LB mapping** from all historical (local, LB) pairs. Measure run-to-run SD over 3 identical submissions spread across days (5 subs/day). | LB ≥ 0.42 (milestone 1). Local–LB rank correlation reported. |
| **G2 Breadth reflexes** | 12-15 → 12-31 | Ranked by expected value across unknown games: (1) start-screen solver, (2) input-family probe (keys/click/drag by screen-change response), (3) novelty/screen-change exploration reward, (4) game-over detection + restart + best-run tracking, (5) HUD score reader feeding the coach. | Each component behind a feature flag; promote only on a hold-out gain > 2 SD |
| **G3 Proxy benchmark** | Parallel, by 12-24 | data-engineer builds a **licence-clean proxy suite of 20–40 open-source games** across genres, run headless. This is the board-predictive validation the status files say is missing. Never tune on the 4 public games alone. | Proxy-suite score must rank historical submissions in the same order as the LB (Spearman ≥ 0.7) |
| **G4 Per-genre controllers** | 01-01 → 01-31 | Two-timescale architecture: fast reflex actor + slow coach that classifies genre from the first N seconds and loads a controller. Cross-game memory stores **general behaviours**, never game identities. | Proxy suite ≥ +0.05 over G2; LB ≥ 0.55 |
| **G5 Robustness + freeze** | 02-01 → 02-20 | Runtime headroom ≥ 25%, fallback to reflex-only on any exception, ablations, determinism. Freeze 02-20. | No crash across 3 full runs; LB ≥ 0.60 target |
| Final picks | by 03-01 | Best LB + best proxy-suite (diversified) | Licence audit of all bundled models |

**Risks:** overfitting to the public subset (mitigated by G3), slot contention with NTL in December (book slots ahead), and model licence for any bundled VLM (audit in G1).

### 3.3 VQCC (Quantum): deterministic climb to top-5, stretch to #1

Gains here are **exact**. The official verifier is ground truth, so this lane has the best gain-per-hour ratio when a lever lands.

| ID | Lever (Q11 values) | GM effect | Gate |
|---|---|---|---|
| **Q-G0** | **Licence/eligibility audit** of every v10 component (Rithvik invsqrt, syed dqi/chem): redistribution rights, generator provenance, the "own work" clause | Protects the existing 32.00 | Must pass before any further submission |
| Q1 (B1) | Own invsqrt design at ≤ 35 qubits within the Toffoli budget (static design model first, CPU) | ≈ +0.634 per Q11 lever table | Pre-reg VQCC-20261206-001; verifier 3-salt pass |
| Q2 (B2) | Chemistry table copy drop C45→44 (regenerate the missing NPZ first) | +0.071 per copy | Pre-reg VQCC-20261206-002 |
| Q3 | dqi qubit reductions | +0.025 per qubit | Batch only; low priority |
| Q4 | research-scientist literature sweep on recent arithmetic-circuit compression for inverse square root and QROM/table loading (measurement-based uncomputation, windowed arithmetic) | Unknown; this is where a +2–3 GM jump would come from | Time-box 2 days; must name a concrete construction + estimated count |

Bars: eligible GM ≥ 33.7 by 2027-01-10 (top-5 territory); ≥ 35.3 would beat #1. **Honest assessment:** the known levers sum to roughly +1 GM. Reaching #1 needs Q4 to find a new construction, so treat #1 as a stretch goal.

### 3.4 Santa 2026: maintain, plus one new idea

Fourteen method families have been killed and extended CP-SAT gains 0. A 2% gap means the leaders use a **qualitatively different method**, not a better-tuned version of ours.

| ID | Work | Budget | Gate |
|---|---|---|---|
| S1 | Daily licence-clean public-pool merge plus `validate`/`referee`/`elf_verify` (automate it) | Minutes/day | Submit only if strictly shorter |
| S2 | **Gap forensics:** per-puzzle length vs best-known public length vs a lower bound. Find whether the 2,480-instruction gap is concentrated (few puzzles, structural trick) or diffuse (systematic method). | 0.5 day CPU | Output decides S3's target set |
| S3 | **One** pre-registered new-method family chosen by research-scientist from S2 (candidates: whole-program exact synthesis with an incremental length bound, CEGIS-style, on the concentrated puzzles; or equality-saturation rewriting) | ≤ 20 core-h, closes 2026-12-31 | ≥ 50 instructions saved on the target set, otherwise close Santa to S1 only |
| Final | Two picks by 2027-01-28 (best and second-best verified) | — | All verifiers pass |

---

## 4. Integrated calendar

| Date | GGA | VQCC | NTL | Santa |
|---|---|---|---|---|
| 12-11 → 12-14 | G1 calibrate, submit 0.456 stack | Q-G0 licence audit | N0 log check → push folds | S1 automate, S2 forensics |
| 12-15 → 12-18 | G2 reflexes start; G3 proxy suite | Q1 static model; Q4 sweep | **N1 + N2 → GO/KILL 12-18** | S3 pre-reg |
| 12-19 → 12-31 | G2 complete; LB ≥ 0.50 target | Q1/Q2 build + verify | If GO: N1 at scale | S3 runs, closes 12-31 |
| 01-01 → 01-13 | G4 per-genre controllers | Bar 33.7 by 01-10 | **Final picks** (confirm entry date) | S1 |
| 01-14 → 01-28 | G4 | **Final 01-20** | Closed | **Final 01-28** |
| 02-01 → 03-01 | G5 robustness, freeze 02-20, final picks | — | — | — |

---

## 5. Resource budget (refresh from the Kaggle quota page; last recorded 39.3 GPU-h left, resets 12-12)

| Week of | GPU-h plan | Main consumers |
|---|---|---|
| 12-12 | GGA 12, NTL 15 (N0 folds + N1 scoring probe), VQCC 0 (CPU), slack 3 | Slot-bound, so book ahead |
| 12-19 | Gate-dependent: NTL GO → NTL 15 / GGA 12; NTL KILL → GGA 25 | — |
| Jan | GGA ≥ 60%, NTL final runs only | — |

The no-paid-API rule (AGENTS.md §10) stands. Local GPU goes to the G3 proxy suite and N1 feature extraction where licences allow.

---

## 6. Infrastructure actions

| ID | Action | Status |
|---|---|---|
| I1 | Fix `Tuple` import in `warroom/utils.py`; full suite green | **Done** (181 pass, 1 skip) |
| I2 | GitHub Actions workflow running `pytest` + the secret scanner on every push, so R2 cannot recur | To do |
| I3 | Move kernel sources from `/tmp/opencode/` into the versioned `kaggle/` submodule (R8) | To do, on the workstation |
| I4 | Daily status scraper (Kaggle API → `MASTER_STATUS_<date>.md`) | To do, on the workstation |
| I5 | Root-level cleanup: archive superseded plans (`chatgpt_*`, `glm53_plan.md`, older `MASTER_STATUS`) into `archive/` so agents load one current plan | To do; low risk |

---

## 7. Next 72 hours

| # | Action | Owner |
|---|---|---|
| D0-1 | Refresh live state: NTL 8B kernel log, GGA kernel output, VQCC/Santa leaderboards, GPU quota | Workstation (this cloud session can't reach kaggle.com or the submodules) |
| D0-2 | Confirm entry and final deadlines for all four on the Rules pages; fix R4 | commander |
| D0-3 | Commit kernel sources from `/tmp` into the submodule | experiment-manager |
| 1 | NTL N0: verify stage-1 log → push folds kernel | ml-architect |
| 2 | GGA G1: submit the 0.456 stack, **owner go needed** | owner |
| 3 | VQCC Q-G0: licence/eligibility audit of the v10 components | research-scientist + validation-auditor |
| 4 | NTL N1(a): label → open-weight model mapping with upstream licence evidence | research-scientist |
| 5 | Santa S2: gap forensics | algorithm-engineer |

**Owner decisions required:** (a) approve the reallocation in §1, (b) go/no-go on the GGA G1 submission, (c) accept the 2026-12-18 NTL kill rule.
