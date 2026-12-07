# Independent Review — Kaggle Competition Workspace
**Reviewer:** Nemotron (independent ML / AI engineering / competition strategy reviewer)  
**Date:** 2026-12-05  
**Scope:** `/mnt/c/Projects/Kaggle` — all projects, all competitions, all strategy/planning/review documents  
**Mandate:** Review everything; do not assume; prepare solid guidance for future improvements with the goal of winning prize money.  
**Evidence base:** Every claim below is traceable to a file in this workspace. Where a number could not be re-verified, it is marked so.

---

## 0. Executive summary

You have built an operation with genuinely excellent **process discipline** (pre-registration, experiment registers, decision logs, hash tracking, licence audits, threat-to-validity analysis, five-review academic writing standard) and genuinely **poor results** relative to prize-winning positions. The process is partly *why* the results are poor: the experiment mix is dominated by mechanisms smaller than your instruments can detect, while the proven bottlenecks and the public frontier are under-attacked. Every board gain in the active projects has come from adopting external artifacts, not from internal mechanisms.

**Bottom line:** none of your three active competitions is currently on a prize-winning trajectory without a material change in strategy, not just more effort.

| Competition | Your best | Prize-eligible? | Top-5 / prize line | Gap | Verdict |
|---|---|---|---|---|---|
| NTL (balanced accuracy) | 0.684 (copied public notebook) | Copy ineligible; own code needed | ~0.747+ (rank 10) | ~0.06 BA | Copy is a floor, not a plan. Own code max ~0.592. |
| Gemma 4 Dev Agent | 0.17/0.18 (31B public bundles) | Eligible | Rank 10 = 0.24; small-model top = 0.117 | ~4–7 tasks | Bottleneck mis-identified; E4B line is sunk cost. |
| Quantum (VQCC) | v8 = 25.27821 (NOT eligible — pinned public circuits) | Ineligible | #1 = 35.27; top-5 ≈ 34.10 | Eligible best 28.72 vs 34.10 needed | Eligible portfolio ~18% below top-5. Path exists via Track A. |
| Paper Track (GraphFaultBench) | SUBMITTED, closed | n/a | n/a | n/a | Closed — do not touch. |

**Recommended portfolio re-allocation:** Quantum (Track A eligibility push) ≈ 45–50%, NTL (own-code system on top of the public-copy floor) ≈ 30–35%, Gemma (bottleneck-targeted 31B + small-model decision) ≈ 15–20%. This is the reverse of where most of your slots and GPU-hours have gone.

---

## 1. Workspace inventory (what exists)

### 1.1 Active competition projects

| Folder | Competition | Slug | Git? | State |
|---|---|---|---|---|
| `kaggle/name-that-llm/` | Name That LLM | `name-that-llm` | yes (last commit 2026-10-24; untracked work since) | Active, waiting on pending runs |
| `kaggle/gemma-4-developer-agent/` | Gemma 4 Developer Agent | `gemma-4-developer-agent` | yes | Active, entry 11-25, final 12-02 |
| `kaggle_google/` | Google Verifiable Quantum Circuit Compilation | `google-verifiable-quantum-circuit-compilation` | yes | Active, final 2027-01-20 |
| `kaggle_oct/` | Gemma 4 Paper Track (GraphFaultBench) | `gemma-4-developer-agent-paper` | yes | SUBMITTED, closed |

### 1.2 Other projects under `kaggle/` root (master plans exist but no active evidence reviewed)

| Folder | Competition | Strategy doc |
|---|---|---|
| `kaggle/connectx/` | ConnectX | `KAGGLE_CONNECTX_MASTER_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md` |
| `kaggle/generalist-gaming-agent/` | Generalist Gaming Agent | `KAGGLE_DUAL_COMPETITION_CLAUDE_MASTER_PLAN.md` + `KAGGLE_PRIVATE_MODELS_STRATEGY...md` |
| `kaggle/santa-2026/` | Santa 2026 Elf Calculator | same two docs |
| `kaggle/kaggle-s6e11-fraud/` | fraud competition | no strategy doc found |

### 1.3 Tooling folders (not competition work)

- `kaggle-claude/` — GPU/model probes from 2026-09-25; no results recorded
- `kaggle-mcp/` — DeepSeek bridge MCP server experiment; hard-coded `/home/buraqbee/` paths; not portable; not part of any submission

### 1.4 Strategy / planning / review documents at workspace root

- `CLAUDE_CODE_OPERATING_SYSTEM.md` (2026-11-03) — condensed operating rules, three active projects
- `CLAUDE_CODE_TOPPER_PLAYBOOK_2026-11-13.md` — master playbook, ranked work queue, Gemma/NTL/Quantum plans
- `KAGGLE_TOP1_Master_Claude_Code_Instructions_2026-11-07_v2.md`
- `KAGGLE_DUAL_COMPETITION_CLAUDE_MASTER_PLAN.md` — Santa + Generalist Gaming Agent
- `KAGGLE_PRIVATE_MODELS_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md` — Santa + Generalist Gaming Agent models
- `KAGGLE_CONNECTX_MASTER_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md` — ConnectX
- `glm53_plan.md` (2026-11-04) — strategist's execution plan, portfolio allocation
- `PROJECT_REVIEW_2026-11-18.md` — prior independent review (excellent, honest)
- `REVIEW_PACKET_2026-11-13.md` — review packet sent to external reviewer
- `chatgpt_review.md`, `chatgpt_review_2026-11-04.md`, `chatgpt_review_2026-11-07.md`
- `audit_2026-11-03/{WORKSPACE_AUDIT,PROJECT_STATUS,PRIORITY_PLAN,RESOURCE_RISK_REGISTER}.md`
- `PROJECT_REVIEW_2026-11-18.md` — the most recent full independent review

### 1.5 kaggle_google documents (Quantum, October–December 2026)

`PLAN.md`, `brief.md`, `current-state.md`, `decision-log.md`, `experiment-ledger.csv`, `final-report.md`, `final-recommendation.md`, `experiment-backlog.md`, `research-map.md`, `competitive-gap.md`, `licence-audit.md`, `submission-checklist.md`, `review-packet.md`, `source-register.md`, `environment-audit.md`, `model-availability.md`, `resource-budget.md`, `task-comparison.md`, `feasibility-study.md`, `Q1`–`Q12` series (Dec 2026), `Deepseek41.md`, `GLM53.md`, `google-gemini.md`, `@chatgpt.md`, `ELIGIBLE_PORTFOLIO_2026-12-01.md`, `VQCC_KBENCH_LOOP_2026-12-04.md`, `Q11_PRIZE_PLAN_2026-12-03.md`, `Q4_review_2026-11-11.md`, plus `artifacts/E1..E14`, `experiments/E1..E15`, `submission/v1..v8`.

### 1.6 kaggle_oct documents (Paper Track, submitted)

`STATUS.md` (append-only phase log through Phase 12), `README.md`, `CLAUDE.md` (three-part operating protocol), `paper/manuscript.md`, `paper/kaggle_writeup.md`, `paper/references.bib`, `research/decision_log.md`, `research/compliance.md`, `docs/human_actions.md`, plus `src/gemma_research/`, `experiments/pilot_a/`, `results/`.

---

## 2. Per-project deep review

### 2.1 Name That LLM (NTL)

#### What the evidence shows

- **Best public score: 0.684**, from an *unmodified copy* of a public notebook (`zbigniewkirchner/0-667-pairwise-verifier-matched-external-rows`, claimed 0.667; your copy scored 0.663 then 0.684 on two identical reads). Rank ~620/5,790. Top board 0.769; rank 10 = 0.747.
- **Your own models: 0.48–0.59.** Every point above 0.592 on your account comes from copying public work. Own code has *never* beaten the third-party fork.
- **The GLM contrast-feature line** has real signal (AUC 0.883/0.836–0.894 on 1,080 fresh rows; three-label recall 0.05 → 0.60) but the pre-registered full-refit balanced-accuracy gate failed twice (−0.011, CI spans 0).
- **NTL-053 was closed on a no-information result.** The S3 board test returned exactly 0.684 — the incumbent's exact value — and you could not confirm the guard ever changed a label on the scored run. Closing it as "null" is wrong; it returned "no information."
- **m = 2 passages-per-prompt hypothesis** is treated as established in places but is only inferred from probes and public discussion (forum claim r = 0.91 unverified by you). Not measured.
- **Licence review of the pool (14 datasets) and of the copy's ~16 datasets + 8 kernel outputs + 8 model sources is NOT done.** Prizes require open-source release.

#### Criticism

1. **You are optimizing on a copied floor.** The 0.684 copy is valuable as a measurement baseline, but it cannot win a prize (prizes require your own code, open-sourced if you win). Your own-code ceiling (~0.592) is ~0.15 below the rank-10 line and widening ~0.03/week.
2. **The centred-head / group-assignment machinery looks like a local artifact.** It gave +0.10 OOF at m=18 but −0.05 at m=2; board behaviour matches small-m. You do not know the hidden test's m.
3. **Underpowered local screens.** n=20–31 paired runs cannot detect 1–2 task effects; McNemar p=1.0 everywhere.
4. **License/provenance risk is live and unaddressed.** A prize win forces open-sourcing; unclear provenance of the copy's inputs creates eligibility risk.

#### What good exists

- EXP-043 m-grid rescaling is a sensible, cheap CPU experiment.
- The fork-vs-copy factor inventory (NTL-046) attributed the copy's edge at factor level.
- Noise-floor registry (NF-1…NF-9) exists.

---

### 2.2 Gemma 4 Developer Agent (coding track)

#### What the evidence shows

- **Best: 0.17/0.18** from public 31B bundles `g31b001` and `g31b004` (unmodified, copied). `g31b004` reported 0.24 publicly but scored 0.17 for you — did not reproduce.
- `g31b006` (g31b004 + edit-guard v3) = 0.15 — negative evidence against adding a rigid edit-call guard.
- **E4B line: best ~0.06** (combo50 = 0.05/0.05; safety-rules bundle 0.06 but hash not recorded/excluded). Small-model board top = 0.117. Overall top = 0.29; rank 10 = 0.24.
- **Deadlines:** entry 2026-11-25 (passed), final picks 2026-12-02 (today is 2026-12-05 — **the Gemma final selection window has passed**).
- **Bottleneck (your own data, unambiguous):** patch correctness given the right file (~30% resolved-given-file-hit for E4B; 31B failures "edited the gold region yet failed"). Localization is NOT the bottleneck (file-hit 25–29 of 38). Budget is NOT the bottleneck (0/577 E4B runs hit 480s; 31B mean 211s of 6-min allowance).

#### Criticism

1. **The E4B line was a sunk-cost trap.** ~12 scarce slots (1/day) spent on E4B scores of 0.03–0.06 before your own NOTE-2026-11-06 concluded "no public E4B/E2B bundle above 0.06 exists." Stop rule fired 11-13 — good — but only after ~2 weeks.
2. **combo50 as a final pick is ~worthless.** Small-model prize needs the *top* small entry; leader at 0.117, you at 0.050, gap = 4 tasks on 60, no E4B mechanism ever moved more than 1 task. P(win) ≈ 0. It forfeits the main-prize lottery ticket a second 31B candidate would carry.
3. **Phase C pick rule (g31b001 vs g31b004 repeats) cannot separate the files.** 3-draw mean with SD ~0.025 gives ~0.040 95% half-width on the difference; the observed gap is 0.005. The pick is not evidence-based.
4. **31B variance never characterized.** You transferred the E4B SD estimate (0.025) to 31B by assumption. g31b001's 0.17/0.18 pair suggests 31B per-draw spread may be ~1 task.
5. **g31b009 regress (repo-test verification) — the one mechanism aimed at the proven bottleneck — sat stuck for 3 days on quota.** It should have been the single highest-priority GPU item.
6. **0.24-tier artifact hunt done once, for one notebook.** 8 teams are at 0.24; the information is public and you spent one submission and a few read-only pulls on it vs ~40 submissions and ~100 GPU-hours on your own mechanisms. Ratio is backwards.
7. **Finals-day selection runbook missing.** "Keep 12-01/12-02 free" is good, but no runbook for picking the two finals, confirming model variant/hashes. Two miss-modes: stale ref, or right bundle wrong submission.
8. **Slots died with sessions three times** (power failure 11-10/11, WSL restart 11-13, session close 11-15). The standing owner go + `phasec_next.sh` existed but was never re-run after session close — a process failure, not a resource failure.

#### What good exists

- The process (pre-registration, amendments, register) is genuinely strong.
- g31b001 is the simpler, directly-verified artifact — the right provisional pick.
- The identified bottleneck (patch correctness) is correct and actionable.

---

### 2.3 Google Verifiable Quantum Circuit Compilation (VQCC) — the prize opportunity

#### What the evidence shows

**Timeline evolution (critical):**
- Oct 24: v1 = 1.66872, v2 = 1.78181, v3 = 3.16080, v4 = 3.17437, v5 = 3.26938 (all eligible, own generators)
- Nov 3: rank ~1843/2,183; top-5 = 26.81; top-1 = 28.83
- Nov 11: v8 = 25.27821 — but **NOT prize-eligible** (pinned public circuits). You know this.
- Dec 3: **eligible best = 28.716** (ref 59209466); **LB copy = 33.62340** (NOT eligible); **#1 = 35.26648; #5 = 34.10444**. Gap to #1 = 1.0489× on GM = 1.154× on product of task ratios. Top-5 line = 34.10.
- Per-task eligible vs LB-copy gaps (Dec 3): invsqrt x1.205 (all from qubits: 36q → 43q); dqi x1.103 (Toffolis: 316.1k → 356.7k); chemistry x1.208 (loaders T + Q: 405q/12,872T → 427q/14,718T).

**Per-task positions (eligible):**
| Task | Your eligible ratio | Public-notebook/frontier ratio | Gap |
|---|---|---|---|
| invsqrt | 28.67 (43q) | ~34.54 (36q, LB copy) | ~1.2× (qubits) |
| dqi | 72.62 (890q, 356.7k T) | ~80.12 (900q, 316.1k T) | ~1.1× (Toffolis) |
| chemistry | 11.37 (427q, 14,718T, λ_eff 46.94) | ~13.74 (405q, 12,872T, λ_eff 46.86) | ~1.2× (loaders T + Q) |

**Critical structural fact:** The prize is **$10k per task**, for the best per-task score among *eligible* submissions. The host requires "a circuit generator that produces the exact circuits." Only an eligible zip can win; the LB copy cannot.

**Lever values (from Q11_PRIZE_PLAN, official cost formulas):**
- invsqrt qubit: 36 → 35 = +0.317 GM points (largest single lever)
- chemistry table copy: C 45 → 44 (−81 Toffoli/pass) = +0.071 GM
- dqi qubit: 900 → 899 = +0.025 GM
- 1% on any task = +0.33% GM

**dfthcsos margin:** E_gap passes by 1.83% (thinnest margin, deterministic). λ_eff = 46.94 vs floor 49.0? No — re-read: E_gap floor is 3.914898 Ha; raw Lambda must be > 49.0. Your λ_eff is the score factor.

#### Track A vs Track B strategy (from Q11_PRIZE_PLAN)

- **Track A (eligibility — the bigger, surer gain):** Reverse-engineer the frontier into your *own generators*. If output matches frontier circuit byte-for-byte or cost-for-cost, it meets the host rule ("circuit generator that produces the exact circuits"). Upstream changes are described publicly as edits/passes (Apache-2.0):
  - invsqrt: maoxin123 36q c52e0b94, Elias Shieh deferred phase repair, Aaron Flouro Win A CCZ fold
  - chemistry: goodpjw dead-word block synthesis
  - dqi: 316k decoder chain names jday96314 (James Day) — A3 closed, keep syed's eligible dqi; frontier dqi is LB-only
- **Track B (new science):** invsqrt below 36q (B1), chemistry structure / copy drop (B2), dqi qubits by scheduling (B3). Each gets a classical cost model first (step 0) before any circuit.

**Success bars (Q11):**
- Eligible GM ≥ 32 by 12-20
- Eligible ≥ 33.7 (above your LB copy) by 01-10
- Beating 35.27 needs 1.154× on product: e.g. invsqrt −2q (1.06) + chemistry C−2 with Λ −10% (1.07) + dqi frontier (1.02)

#### Criticism

1. **Your best score (v8 = 25.28) is not prize-eligible.** This is the single most important fact in the project. You knew it ("not prize-eligible, and you know it"). Parked until after 12-02 was correct, but now (Dec 5) the eligible portfolio (28.72) is still ~18% below top-5 (34.10).
2. **The eligible gap is concentrated and addressable.** All three gaps are small multiples (1.1–1.2×). Track A (re-implementing public passes as your own generators) is the surer, bigger gain. Q11 quantifies it precisely.
3. **dfthcsos (chemistry) is the weakest eligible task (1.09× historically, 11.37 vs 13.74 now)** but has a clear lever: dead-word loader compiler (goodpjw's public description, Apache-2.0) and copy-drop (C 45 → 44).
4. **dqi frontier is LB-only (jday96314 chain).** You correctly closed A3 — keep syed's eligible dqi (890q) and don't chase the LB-only frontier dqi unless a non-jday public generator appears.
5. **Independent review never done for E6–E14 / v3–v5.** v1/v2 were reviewed by external AIs; everything after is unreviewed. Sampled verification (hash + salt) means passes are evidence, not proof.
6. **E4 optimiser run has no saved driver script** (reproducible only from stored optimiser output).
7. **E_gap 1.83% margin is thin** — deterministic, Kaggle already scored your 1.83%-margin circuit, but hidden-salt variation could cost a few percent.

#### What good exists

- Q11_PRIZE_PLAN is an excellent, quantified, cost-model-driven plan. Track A / Track B split is correct.
- Eligible best (28.72) is already close to top-5 (34.10) — only ~18% away on GM.
- Per-task gap analysis is precise (qubits for invsqrt, Toffolis for dqi, loaders for chemistry).
- You correctly recognized that micro-optimizing your own circuits is superseded (they're ~7× below the public portfolio).

---

### 2.4 Gemma 4 Paper Track (GraphFaultBench) — `kaggle_oct`

**SUBMITTED and CLOSED.** Deadline 2026-11-12 passed. Owner confirmed submitted. No further work planned. The honest-negative/mixed findings are reported correctly:
- No adaptive fallback policy validated as a reliability mechanism
- Holdout: fixed_hybrid − bm25 = +0.021, CI [0.000, 0.046], all from Django
- Gemma E2B reranker: hit@5 0.398 vs 0.333, CI [0.036, 0.097], but not held-out evidence
- Limitations honestly disclosed (6 repo clusters, holdout not strictly blind, repomap defect, gate oracle-like)

**Do not touch this project.** It is done.

---

### 2.5 Other projects (ConnectX, Generalist Gaming Agent, Santa 2026, fraud)

Master strategy documents exist (`KAGGLE_CONNECTX_MASTER_STRATEGY...`, `KAGGLE_DUAL_COMPETITION...`, `KAGGLE_PRIVATE_MODELS...`) but there is **no active evidence** that these projects have been started beyond planning. The `kaggle/connectx/`, `kaggle/generalist-gaming-agent/`, `kaggle/santa-2026/` folders exist with some structure but no reviewable results were found in the documents I read. These are **plans without execution** — either start them with the disciplined protocol they prescribe, or explicitly deprioritize them. Do not let phantom projects consume attention.

---

## 3. Cross-cutting findings (the patterns that lose prizes)

### 3.1 Process is excellent; results are poor; the process is partly why

The PROJECT_REVIEW_2026-11-18 states this bluntly and correctly. Since ~2026-10-21 you ran ~180 registered experiments. The complete list of board-score gains in that period:
1. Switching Gemma from E4B to 31B (someone else's bundle, copied): 0.05 → 0.17
2. Copying progressively better public NTL notebooks: 0.663 → 0.682 → 0.684

Everything else (~30 E4B bundles, ~10 edit-mechanism arms, guard v7–v9, reproduce-first, budget40, graph navigation, LoRA 4B/8B, sibling specialists, self-training, prior-shift, S3 re-rank) produced **zero board points**. Several were correctly killed by your gates.

**Three root causes:**

**(a) Testing mechanisms smaller than your instruments can see.** The 51-task paired rig has MDE ~5 tasks; your mechanisms have priors of 1–3 tasks. Result: INCONCLUSIVE, repeatedly. You pre-declared P(inconclusive) ~70% and ran ten such experiments. That is activity, not research.

**(b) Real bottlenecks proven, not the ones you attack.** Gemma: patch correctness given the right file (~30% resolved-given-file-hit). Quantum: dfthcsos loaders, invsqrt qubits, dqi Toffolis. You spent ~100 GPU-hours and ~40 submissions on mechanisms aimed elsewhere.

**(c) Every gain came from external artifacts; you under-spend on the external frontier.** You fetched one 0.24 Gemma notebook on 11-09 and stopped. The 0.24 tier is 8 teams deep and public.

### 3.2 Record-keeping and reproducibility gaps

1. **Experiments since 2026-10-24 have no Git commit** (NTL/Gemma). Register has "unknown (reconstructed)" revisions. Breaks the rule that every experiment cites a commit or exact source version.
2. **EXP-033 contradiction:** register says "PREPARED not launched"; lab notebook says baseline arm launched, paired report exists (baseline 9/51, guard 7/51, McNemar p=0.6875, INCONCLUSIVE). Register never updated.
3. **EXP-036 marked "unrecoverable/missing"** — not to be reconstructed.
4. **C2 still "PENDING" in the register** while its score (0.17) has been visible since ~11-16. A stale register erodes auditability.
5. **EXP-042/043 rows added but EXP-040/041 rows have fewer than 9 fields.**
6. **kaggle_google artifacts E12–E14 (the v5 circuit) untracked in Git.**
7. **Memory notes stale** (EXP-033 said "not worth running" when it had already run).
8. **Two parallel record sets reused the same experiment IDs** (merged without deleting; NTL rows now use `NTL-` prefix — good fix).

### 3.3 Slot and quota management failures

1. **Slots died with sessions three times** (power failure, WSL restart, session close). Standing owner go + `phasec_next.sh` existed but was never re-run after session close.
2. **NTL pending runs are session-only** — a session cron polls scores every ~2h but dies when the session ends. No standalone cron installed despite a script existing.
3. **Gemma 1 submission/day, 1 pending at a time** — a pending run stuck 9h+ threatens the daily slot.
4. **Kaggle GPU quota remaining unknown** [?]. Gemma uses 2× burn on L4x4.

### 3.4 Hypothesis-treated-as-fact problems

1. **NTL m=2 passages-per-prompt** — inferred, not measured. Treated as a gate in some places.
2. **NTL "plain+centred at m=2" gain** — not a clean contradiction; confounded by missing n-gram member.
3. **Gemma 31B SD** — E4B estimate (0.025) transferred by assumption to 31B.
4. **Quantum dfthcsos E9 conclusions** — from a proxy cost model that matches c11L exactly; brot 10 not built.
5. **Local/board offset unexplained** (Gemma local 0.18 vs board 0.06; NTL plain OOF 0.556 vs LB 0.527, ~0.03 offset).

### 3.5 Ethics / licence / prize-eligibility risks

1. **NTL pool licence review NOT done** (14 datasets, some restrict training on outputs). The 0.667 copy uses ~16 datasets, 8 kernel outputs, 8 model sources — licences not individually checked.
2. **Prizes require open-source release.** Unclear provenance of the copy's inputs creates eligibility risk if you win.
3. **Quantum public-circuit reuse** — v8 not eligible because it pins public circuits. Track A re-implementation is the compliant path.
4. **kaggle-mcp hard-coded `/home/buraqbee/` paths** — not portable, not part of any submission, ignore.

---

## 4. Prize-worthiness assessment (honest odds)

| Competition | Prize | Your position | Honest odds of prize | What changes it |
|---|---|---|---|---|
| NTL | 10 × $5k | 0.684 (copied), own code 0.592; rank 10 = 0.747 | Low (~5–15%) without own-code leap | Own-code system on public-copy floor + m-robust head + external matched rows |
| Gemma | $37k/$18k/$10k + $10k small-model | 0.17/0.18 (copied bundles); rank 10 = 0.24; small top = 0.117 | Low (~2–5%) | Bottleneck-targeted 31B (verify loop) + explicit small-model EV decision |
| Quantum | $10k per task (eligible) | Eligible best 28.72; top-5 = 34.10; #1 = 35.27 | Moderate (~20–40%) | Track A: re-implement frontier passes as own generators; Track B small levers |
| Paper Track | $35k pool | SUBMITTED | Decided | Closed |

**Quantum is your best near-term prize shot.** The eligible gap to top-5 is only ~18% on GM, concentrated in three small, quantified levers. Track A is executable on CPU ($0), read-only, with pre-registered gates.

---

## 5. Specific, prioritized action plan (Dec 5 → finals)

### Quantum — highest priority (≈45–50% of effort)

**Track A (eligibility — do first):**

1. **A0 lineage and generator audit** (read-only, ~2h): Which upstream notebooks publish code (passes or generators) vs only .kmb files? Any jday96314 text? Output: component → public code? → jday? → route table. [Ledger: VQCC-20261203-003-A0-LINEAGE]
2. **A1 invsqrt (36q):** Wire census of 36q vs 43q; locate the 7 saved qubits; write each as your own pass on the syed 43q output. Gate: own generator's circuit passes 3 salts with Q ≤ 36 and C ≤ 1,690. Eligible gain: ×1.20 on task → eligible GM 28.7 → 30.5. [Ledger: VQCC-20261203-004-A1-INV36-CENSUS]
3. **A2 chemistry:** Own dead-word loader compiler from goodpjw's public description, on eligible syed table. Gate: T per pass ≤ 12,872 + 5% at λ_eff ≤ 47.0, 3 salts. Gain up to ×1.2 on task.
4. **A3 dqi:** Closed — keep syed's eligible 890q dqi. Frontier dqi (jday96314 chain) is LB-only; reopen only if a non-jday public generator appears.

**Track B (new science — after Track A):**
5. **B1 invsqrt below 36q** (+0.317/q): Classical cost model first (step 0), then B1 design model. Gate: static design model shows peak ≤ 35 at C ≤ 1,720. Kill if no model under gate after 2 CPU-days.
6. **B2 chemistry structure:** Copy drop (C 45 → 44, +0.071) and/or lower Λ with new words. Smoothed one-norm continuation homotopy. Step 0 gate: errors ≤ 0.020 with Λ ≤ 283.
7. **B3 dqi qubits** (+0.025/q): Only after B1/B2; by scheduling (fewer live syndrome wires), never Toffoli trades.

**Submission strategy:** Final pair = eligible best + one LB-best. Owner go before each submission. Success bars: eligible GM ≥ 32 by 12-20; ≥ 33.7 by 01-10.

### NTL — second priority (≈30–35% of effort)

1. **Treat the 0.684 copy as a floor/baseline, not a plan.** It cannot win (prizes require your own code, open-sourced if you win).
2. **Complete the licence/provenance review** of the pool (14 datasets) and the copy's inputs (~16 datasets, 8 kernel outputs, 8 models). CPU, read-only, unblocker for all final picks.
3. **Fork-vs-copy ablation (NTL-046) — complete the attribution.** The copy's edge (~0.07 over your fork) is attributed at factor level; resolve the joint assignment or shelve further member-side work.
4. **M-robust head (NTL-048):** Design whose blended decision rule keeps both ends — plain head everywhere + centred correction gated by predicted group confidence. Gate: beats plain OOF by ≥ 2× NF-5 at simulated m. Do NOT submit threshold crawlers to infer m.
5. **Own-code final-pick candidate:** Maintain one submission genuinely your code, validated, within 0.01 of the public copy — both strategy (public copy is a floor, not a plan) and prize-eligibility insurance.
6. **Do not retrain 8B/14B by default** — EXP-045 shelved per the decision table; only via the ablation.
7. **Instrument S3 properly** (log per gated row: incumbent_label, s3_label, changed y/n; write as kernel output artifact). Resubmit once for a definitive answer — cheapest definitive experiment in the portfolio (5 NTL slots/day, using ~1/day).

### Gemma — third priority (≈15–20% of effort)

**Note:** Final picks were due 2026-12-02 (yesterday). If they have not been made, make them immediately with the selection runbook. If made, this section applies to post-Gemma learning / future similar competitions.

1. **Selection runbook** (if not already done): two picks, hash-verified, recorded in register before confirming. Do not pick a stale ref or the right bundle/wrong submission.
2. **Small-model decision (combo50):** Explicit EV calculation. combo50 (0.05) vs small-model leader (0.117): P(win) ≈ 0. Default recommendation: second 31B candidate over combo50 unless owner accepts ~0% bonus ticket.
3. **If any Gemma work continues:** g31b009 regress (repo-test verification) is the one mechanism aimed at the proven bottleneck (patch correctness). Run it. Also: g31b001 + temperature 0.0 (cheap, untested), empty-patch fallback agent (same-variant second agent invoked only on empty patch).
4. **Do not run more call/time-budget arms** — measured that cap binds only on loops; budget40 = +1 noise.
5. **Characterize 31B variance** — record `s` explicitly when draws land.

### Process / records — continuous (≈5% of effort)

1. **Install a standalone cron submitter** (Go binary or shell + flag file) on a machine that survives session end. Every 2h window 16:00–22:00; submits only if (a) approval flag exists, (b) nothing pending, (c) sha256 matches registered hash, (d) day's slot unused. Log all conditions append-only.
2. **Commit all untracked work** (NTL/Gemma since 10-24; kaggle_google E12–E14). Local commits, no push without approval.
3. **Fix the register:** close EXP-033 (INCONCLUSIVE with figures), add EXP-042/043, fix EXP-040/041 column counts, record C2's 0.17, close stale PENDING rows.
4. **Noise-floor registry** — ensure every decision cites a stated noise floor (NF-1…NF-9 exists; keep current).
5. **Effect-size gate at pre-registration:** expected effect ≥ 2× noise floor, or default `do_not_run`.
6. **Kill-quickly culture:** two consecutive runs failing success criteria → hypothesis demoted.

---

## 6. What to stop doing (evidence-based kill list)

| What | Why | Evidence |
|---|---|---|
| More Gemma E4B prompt ports / mechanism arms | E4B ceiling ~0.05–0.06; stop rule fired 11-13; no mechanism ever >1 task | NOTE-2026-11-06, review packet §3.1 |
| combo50 as a Gemma final pick | P(win small-model) ≈ 0; forfeits main-prize ticket | §2.2, math: 0.050 vs 0.117 leader |
| More 1–2 task Gemma mechanism arms | Undetectable (MDE ~5 tasks on 51-task rig) | §3.1(a), register P(inconclusive)~70% |
| NTL centred-head / Hungarian assignment as primary | Lost 0.009–0.017 every time (yours and leaders'); centred −0.05 at m=2 | §2.1, EXP-043 |
| NTL threshold-crawling submits to infer m | Probing, not diagnostics; §0 rule 7 | §5 NTL item 6 |
| Quantum micro-optimizing own circuits | ~7× below public portfolio; superseded | PRIORITY_PLAN correction, Q11 |
| Quantum dqi frontier chase (jday96314 chain) | LB-only; not eligible; A3 correctly closed | Q11 A3 |
| Untracked/parallel experiment IDs | Reproducibility breach | §3.2 |
| Session-only pending runs | Lose slots when session dies | §3.3 |

---

## 7. Reverse-engineering / artifact notes (Quantum Track A)

The Q11 plan names specific public artifacts to reverse-engineer into your own generators (Apache-2.0, re-implement — do not copy byte-for-byte unless licence permits and you re-implement):

- **invsqrt 36q:** maoxin123 commit c52e0b94, Elias Shieh's deferred phase repair, Aaron Flouro's Win A CCZ fold. The goodpjw notebook describes these in text; no generator found yet — census first, then your own passes on syed's 43q output.
- **chemistry loaders:** goodpjw2008 "shorter chemistry loaders" notebook cell 5 has `build_loader`, `build_window`, `word_bits`. No jday96314 in the loaders chain. Re-implement the builder yourself and run it on the eligible syed table.
- **dqi 316k decoder:** credit chain names ThemBones → Atakan Aldemir → SomeJoint → James Day (jday96314). jday96314 IS in this chain → A3 closed (keep syed's eligible dqi; frontier dqi is LB-only).

Rule: a copied `.kmb` file alone is not a reproducible generator and does not satisfy the host rule ("circuit generator that produces the exact circuits"). Re-implement, verify byte-for-byte or cost-for-cost on 3+ salts.

---

## 8. Reviewer's final verdict

**You have built a serious, disciplined operation.** The pre-registration, experiment registers, decision logs, hash tracking, licence audits, threat-to-validity analysis, and five-review writing standard are genuinely above typical Kaggle solo-competition practice. This process is an asset.

**But you are not on a prize-winning trajectory in any active competition without changing the strategy:**

- **NTL:** Your best score is copied public work. Your own code is ~0.15 BA below the prize line and the gap is widening. The centred-head machinery is a local artifact. Fix: build an own-code system on the public-copy floor, complete licence review, instrument S3, build m-robust head.
- **Gemma:** Your best score is copied public bundles. The E4B line is a sunk-cost trap. You identified the right bottleneck (patch correctness) but under-attacked it (g31b009 stuck on quota). Fix: bottleneck-targeted 31B work, explicit small-model EV decision, selection runbook.
- **Quantum:** Your best score (v8 = 25.28) is not prize-eligible. Your eligible best (28.72) is ~18% below top-5 (34.10), but the gap is concentrated in three small, quantified levers. Fix: Track A (re-implement frontier passes as your own generators) on CPU — this is your clearest path to prize money.

**Recommended portfolio re-allocation:** Quantum Track A ≈ 45–50%, NTL own-code system ≈ 30–35%, Gemma ≈ 15–20%. Install the standalone cron submitter, fix the register, commit untracked work, and apply the effect-size gate (expected effect ≥ 2× noise floor or do_not_run) to every future experiment.

---

**Files reviewed (complete inventory consulted):**

Workspace root: `CLAUDE_CODE_OPERATING_SYSTEM.md`, `CLAUDE_CODE_TOPPER_PLAYBOOK_2026-11-13.md`, `KAGGLE_DUAL_COMPETITION_CLAUDE_MASTER_PLAN.md`, `KAGGLE_PRIVATE_MODELS_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md`, `KAGGLE_CONNECTX_MASTER_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md`, `KAGGLE_TOP1_Master_Claude_Code_Instructions_2026-11-07_v2.md`, `glm53_plan.md`, `PROJECT_REVIEW_2026-11-18.md`, `REVIEW_PACKET_2026-11-13.md`, `chatgpt_review.md`, `chatgpt_review_2026-11-04.md`, `chatgpt_review_2026-11-07.md`, `audit_2026-11-03/{WORKSPACE_AUDIT,PROJECT_STATUS,PRIORITY_PLAN,RESOURCE_RISK_REGISTER}.md`, `glm53_plan.md`.

kaggle_google: `PLAN.md` (+A1, +A2), `brief.md`, `current-state.md`, `decision-log.md`, `experiment-ledger.csv`, `final-report.md`, `final-recommendation.md`, `competitive-gap.md`, `review-packet.md`, `source-register.md`, `environment-audit.md`, `resource-budget.md`, `task-comparison.md`, `feasibility-study.md`, `Q1`–`Q12` series, `Q11_PRIZE_PLAN_2026-12-03.md`, `Q4_review_2026-11-11.md`, `Deepseek41.md`, `GLM53.md`, `google-gemini.md`, `@chatgpt.md`, `ELIGIBLE_PORTFOLIO_2026-12-01.md`, `VQCC_KBENCH_LOOP_2026-12-04.md`, plus `artifacts/`, `experiments/`, `submission/`.

kaggle_oct: `STATUS.md` (Phases 1–12), `README.md`, `CLAUDE.md` (Parts 0–2), `paper/manuscript.md`, `paper/kaggle_writeup.md`, `paper/references.bib`, `research/decision_log.md`, `research/compliance.md`, `docs/human_actions.md`, `Gemma4_Paper_Track_Competition_Playbook.md`, `Gemma4_Research_Contingency_v2.md`, `CLAUDE_Gemma4_Research_Agent.md`.

---