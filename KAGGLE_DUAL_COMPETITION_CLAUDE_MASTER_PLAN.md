# Kaggle Dual-Competition Master Plan for Claude Code

**Competitions:**
- Generalist Gaming Agent — https://www.kaggle.com/competitions/generalist-gaming-agent
- Santa 2026 – The Elf Calculator — https://www.kaggle.com/competitions/santa-2026

**Plan date:** 30 November 2026  
**Mission:** Build technically strong, reproducible, rules-compliant solutions and pursue top leaderboard positions. Do not promise a podium; optimise through measured experiments and verified evidence.

---

## 0. Instructions to Claude Code: operating contract

You are the engineering lead for two independent Kaggle competition workstreams. Treat this as a research and engineering programme, not a one-shot code-generation task.

### Non-negotiable rules

1. **Read the current official Kaggle Overview, Data, Evaluation, Rules and Timeline pages before implementation.** Kaggle pages and competition rules are authoritative. Search results, blogs, GitHub repositories and public notebooks are secondary evidence. Record the date and URL for every rule extracted. If an external source conflicts with the Kaggle page, follow Kaggle and flag the discrepancy.
2. **Do not assume the submission interface.** Inspect the current starter notebook, sample submission, data files, helper packages and runtime. Derive the exact input/output contract from files and executable tests.
3. **Never fabricate a leaderboard score, runtime, model capability, test result or rule.** Every reported metric must have a reproducible run ID, code commit and output artifact.
4. **Do not inspect, infer, scrape or attempt to access hidden evaluation games or private evaluation data.** Use only competition-provided practice material, public resources allowed by the rules and the normal submission interface.
5. **No external API calls during a competition run unless the current rules explicitly permit them.** Build an offline, self-contained submission. Do not depend on Claude, OpenAI, Anthropic, Gemini, DeepSeek or any other hosted API at inference time.
6. **No account creation, credential sharing or credential hard-coding.** Use the user's already-authorised Kaggle CLI/API configuration. Never print tokens, cookies or secrets to logs. Do not submit to Kaggle until the user explicitly approves the submission action.
7. **Audit third-party code and data licences before reuse.** Preserve required copyright and licence notices. For Generalist Gaming Agent, verify the official winner-release licence requirement and keep the final distributable compatible with it; use MIT for our own final release unless the official Rules page says otherwise. Do not assume that a public notebook is automatically reusable.
8. **Keep the competitions fully separate.** Separate repositories, virtual environments, dependencies, experiment databases, data directories and submission artifacts. Do not mix solver code or dataset files between them.
9. **Make changes in small, testable increments.** Every meaningful change needs a baseline comparison, regression test and recorded result. Keep the previous best solution immutable.
10. **Do not optimise only for a single public score.** Track the full per-instance or per-game score distribution, runtime, variance and failure rate. Avoid overfitting to the four practice games or to the public subset.

### Agent orchestration

Use Claude Code subagents or equivalent isolated workers where available. If subagents are unavailable, perform the same roles sequentially. Avoid concurrent edits to the same files. Parallel workers must use separate branches/worktrees or produce research notes only. The lead agent is the only integrator and must review every merge.

Create and maintain:
- `docs/RULES_AUDIT.md`
- `docs/RESEARCH_LEDGER.md`
- `docs/ARCHITECTURE.md`
- `docs/EXPERIMENT_LOG.md`
- `docs/DECISIONS.md`
- `docs/KNOWN_LIMITATIONS.md`
- `artifacts/best/` (immutable best-known artefacts)

Every experiment record must include: experiment ID, date/time, commit SHA, configuration, random seed, data/version, hardware/runtime, metric, per-instance results, output path, and a one-line conclusion.

---

## 1. Competition facts and priorities to verify

### A. Santa 2026 – The Elf Calculator

The task is to generate every target value for each of 1,000 scored puzzles using a short arithmetic program. The machine has 48 registers. Instructions use `+`, `-`, `*` or exact `/`; values must remain positive integers and not exceed the puzzle's `value_limit`. The objective is to minimise the **total number of instructions over all 1,000 puzzles**. One invalid program can invalidate the submission, so correctness is a first-class objective, not a final cosmetic check.

Current public references discovered on 30 November 2026:
- A public Kaggle notebook titled **“Santa is not happy”** reports a score of **127,160**. This is a strong visible reference, not proof that it is the current overall leaderboard winner.
- A public **LNS + CP-SAT recombination** notebook reports **132,256**.
- A public community dataset advertises **141,339 verified programs** across the 1,000 scored puzzles, with source attribution and C++ exact-search/verifier tooling under Apache-2.0. Confirm its actual Kaggle dataset metadata and contents before use.
- The sample submission has been reported at 1,490,379 instructions; independently reproduce this from the downloaded official sample before treating it as our baseline.

Timeline references indicate entry/team-merger deadline 21 January 2027 and final submission deadline 28 January 2027, 23:59 UTC. Confirm both dates and the exact cutoff against the live Kaggle Timeline page. Bangladesh is UTC+6; convert all deadlines into local time in the runbook.

**Metric direction:** lower is better. There is no public/private split reported for this competition; verify this in the live Evaluation page.

### B. Generalist Gaming Agent

Build one offline agent/notebook that plays 32 unfamiliar real-time games. The official benchmark description says four practice games are public and the other 28 are hidden. A game is played for 10 minutes; the agent receives the screen plus a short description and acts through keyboard/mouse. The agent must work in real time, and memory carries from one game to the next. The benchmark score is the mean of 32 game scores, each normalised from 0 to 1; the benchmark documentation reports a human score of 0.701.

A dated third-party Kaggle-board snapshot from 30 November shows a leading public score of **0.588**, followed by **0.477** and **0.448**. Treat this as a dated scouting reference, not the final result. The same research board lists public notebooks around 0.36, suggesting that the top score is not explained by a trivial starter. Inspect the actual Kaggle leaderboard and public notebooks before deciding which implementation is the best baseline.

Timeline references indicate final submission deadline 1 March 2027, 23:59 UTC. Some secondary references indicate an entry/team-merger deadline of 22 February 2027. Verify the official Kaggle Timeline and Rules pages. The public leaderboard is reported to use 16 games (including the four practice games), while the private set uses the other 16; verify the precise split in the official Rules/Evaluation pages.

The official benchmark site states that the games are private, that the action model receives image frames and returns an action-probability distribution, and that the harness samples an action. Its benchmark page describes a 247-action example; do not hard-code 247 until the competition starter and runtime contract confirm the exact action-space shape.

**Metric direction:** higher is better. The public score is only a proxy for final performance; optimise for transfer to unseen games.

---

## 2. Workstream priority and execution cadence

The Santa deadline is earlier. Prioritise it until 28 January without allowing Generalist Gaming Agent to go dormant.

Suggested allocation:
- **Now to 15 December:** establish both baselines; Santa data/validator/portfolio first, Generalist interface and first agent in parallel.
- **16 December to 10 January:** Santa solver search and per-puzzle portfolio improvements; Generalist transfer-learning, policy and adaptive-control experiments.
- **11 January to 28 January:** Santa freeze, regression, score improvements and final validation. Keep a smaller fixed Generalist research cadence.
- **29 January to 15 February:** shift primary engineering effort to Generalist Gaming Agent; use Santa learnings only where relevant (experiment discipline, portfolio selection, exact validation).
- **16 February to 1 March:** Generalist robustness, runtime headroom, final ablations and submission freeze.

Do not wait until the last day to discover an interface or dependency failure. Create a valid end-to-end submission early, then improve it.

---

# PART I — SANTA 2026: ELF CALCULATOR

## 3. Santa agent team and sequential responsibilities

### SANTA-01 — Rules and data auditor

- Download the official competition files using the already-configured Kaggle CLI.
- Inspect `puzzles.csv`, `practice_puzzles.csv`, `sample_submission.csv`, official rules and evaluation text.
- Extract exact schema, IDs, target/start-value definitions, register count, value limits, maximum instruction count, program byte limit, row count, CSV escaping and scoring direction.
- Verify entry and team-merger dates.
- Produce `docs/RULES_AUDIT.md` and a machine-readable schema manifest.
- Stop implementation if the data contract remains ambiguous.

### SANTA-02 — Independent referee and validator

Build a small, trusted reference interpreter using Python arbitrary-precision integers. It must independently check:

- Exact required IDs: all scored puzzle IDs exactly once, no missing or duplicate IDs.
- Exactly the required CSV columns and column order.
- Valid JSON instruction array and four fields per instruction.
- Allowed operator only: `+`, `-`, `*`, `/`.
- Source/destination register indices in range.
- Both sources defined before reading.
- Read-before-write semantics, including legal in-place overwrite.
- Positive integer result; no fractional division; no division by zero.
- Per-puzzle `value_limit` for every intermediate value.
- Every target observed in a register at least once, even if overwritten later.
- Program instruction count and UTF-8 byte-size limits.
- No floating-point arithmetic in validation or search correctness checks.

Create unit tests for boundary cases, random legal programs, deliberately invalid programs, register aliasing, target coverage followed by overwrite, and large integers. Cross-check the implementation against a second independent verifier (for example the public C++ checker after licence and code audit). The final submission must pass both.

### SANTA-03 — Public-solution and programme-pool scout

- Search Kaggle public notebooks, datasets and permitted open-source repositories.
- Prioritise the 127,160-score notebook, the 132,256 LNS + CP-SAT notebook and the 141,339-program portfolio dataset discovered in research.
- Inspect notebook code and version history; identify the exact source of each candidate program and the method used to generate it.
- Verify all source licences and comply with attribution requirements.
- Never blindly trust a reported score: download candidate artefacts and replay every program with SANTA-02.
- Build a source-attributed candidate store keyed by puzzle ID. Preserve multiple candidates per puzzle, not only one global submission.
- Record candidate provenance, instruction count, validator result, source licence and hash.

### SANTA-04 — Constructive arithmetic-chain solver

Develop independent candidate generators, each with strict time budgets per puzzle:

1. **Safe baseline:** reproduce the official sample exactly and retain it as a guaranteed fallback.
2. **Binary/positional construction:** addition chains, repeated doubling, balanced signed-digit expansions, and alternative bases. Include intermediate-value and register constraints.
3. **Factoring and multiplicative construction:** search factorisations, squares, products and useful quotients. Do not assume multiplication is always superior; compare instruction counts.
4. **Overshoot/subtract:** deliberately construct a nearby legal larger value and subtract a known anchor when this reduces steps.
5. **Anchor reuse:** generate useful small constants (including 1 where possible), then build multiple targets from shared existing values.
6. **Shared-intermediate DAG:** search for reusable subexpressions across the entire target set, not just one target at a time.
7. **Backward search:** investigate bounded reverse/meet-in-the-middle searches for targets with useful divisors, factors or near-neighbour relations.

Every solver returns a candidate program plus a detailed trace. It must never return unvalidated output as a valid solution.

### SANTA-05 — Exact and heuristic search researcher

- Benchmark iterative-deepening/exact search on small puzzles to establish lower bounds and identify missed constructions.
- Evaluate beam search, bidirectional search, bounded addition-subtraction chains, and target-order permutations.
- Evaluate CP-SAT or integer-programming formulations only where tractable; avoid assuming a solver will scale to all 1,000 puzzles.
- Explore large-neighbourhood search (LNS) and local repair of portions of an existing instruction DAG.
- Use search budget adaptively: spend more time on puzzles with the largest instruction counts or largest gap to the best known candidate.
- Use practice-puzzle metadata for error analysis and solver selection; do not assume practice families perfectly describe the scored set.

### SANTA-06 — Register allocator and programme optimiser

The 48 registers are a constrained resource. Build a compiler-like pass that:

- Computes liveness of each intermediate value.
- Retains values needed for future targets or expressions.
- Reuses dead registers safely.
- Schedules independent instructions to minimise register pressure.
- Preserves the exact moment at which each target is generated.
- Removes instructions only when they are provably unnecessary and no target event is lost.
- Replays the transformed program after every optimisation.

Do not concatenate two independent programs naïvely: their source/destination register assumptions may conflict. Build a real trace-aware DAG/program merger that remaps registers and maintains target coverage.

### SANTA-07 — Portfolio manager and score integrator

Maintain a **per-puzzle portfolio**, not a single monolithic solver. For each puzzle, choose the shortest candidate that passes the independent validators. If a candidate has a shorter length but fails even one legality check, reject it.

Produce:
- Best candidate and fallback candidate for every puzzle.
- Per-puzzle instruction counts and source attribution.
- Total score and distribution (min/median/p90/max).
- Comparison against sample and all imported public candidate sets.
- A reproducible `submission.csv` and a machine-readable validation report.

Retain every best-known version immutably. A new portfolio replaces the old one only if its complete validation passes and its total score improves.

### SANTA-08 — Red-team reviewer

Try to break the complete output. Fuzz CSV quoting, JSON parsing, IDs, register reuse, arithmetic edge cases, `value_limit`, byte limits, missing targets and empty/starting-value targets. Independently recompute the full score. Review the source/licence manifest. Sign off only when the exact submission artifact is reproducible.

## 4. Santa technical strategy

The key competitive advantage is **best-program selection plus targeted improvement**. The public programme-pool dataset is potentially valuable because it may offer multiple verified candidates for each puzzle. First reproduce its claimed score locally. Then use it as a baseline portfolio and improve the weakest puzzles.

Priority order:

1. Get exact sample reproduction and validator parity.
2. Import all licence-compliant public candidates and replay them.
3. Build a per-puzzle champion table; establish the best verified aggregate score.
4. Rank puzzles by instruction count and by the distance between the current champion and the best alternative.
5. Run focused search on the top-cost puzzles, with short time budgets initially and longer budgets only where the expected score gain is high.
6. Add global shared-intermediate and register-scheduling passes.
7. Re-run both validators over all 1,000 programs after every merge.

### Useful algorithmic ideas to test

- Short addition chains and addition-subtraction chains.
- Balanced-base and signed-window representations.
- Multiplicative decompositions, squares and quotient reuse.
- Shared factors and shared subexpressions across target lists.
- Searching for a common anchor `a` that makes many targets cheap as `a*q + r` or `a*q - r`.
- Backward factor/divisor search from large targets.
- Programme DAG scheduling and register liveness.
- LNS/CP-SAT recombination as a candidate generator, never as a correctness authority.

Do not assume GPU acceleration will help. This is primarily a discrete search and integer-programming problem. Profile first; parallel CPU workers, C++/Rust inner loops and a careful candidate cache are likely more useful than consuming scarce GPU time.

### Santa acceptance gates

- **Gate S1:** official files and schema audited; baseline score independently reproduced.
- **Gate S2:** all imported candidate programs replay successfully; source licences documented.
- **Gate S3:** candidate portfolio beats the reproduced sample baseline by a substantial margin.
- **Gate S4:** new search improves the portfolio on a held-out practice set and/or scored puzzles without invalid candidates.
- **Gate S5:** complete 1,000-row submission passes two independent validators and exact score reproduction.
- **Gate S6:** final notebook runs in the Kaggle environment with no internet dependency and creates the exact CSV artifact.

---

# PART II — GENERALIST GAMING AGENT

## 5. Generalist Gaming Agent team and sequential responsibilities

### GGA-01 — Rules, interface and runtime auditor

- Download the official starter notebook, practice data and all competition-provided assets.
- Inspect the official rules, evaluation and timeline.
- Extract the exact notebook contract: observations, image dimensions, frame cadence, previous-frame availability, text description format, action list/shape, probability/logit requirements, episode boundaries, memory persistence, timeout behaviour, GPU/CPU limits, package availability, internet policy and output format.
- Execute the untouched starter successfully before changing it.
- Create a small protocol conformance test suite. Never infer the action count from an external benchmark example if the actual runtime supplies a different value.

### GGA-02 — Public research and leaderboard scout

- Inspect all top public notebooks and public implementation repos available at the time of each review.
- Start with the strongest visible public notebook, then inspect competing approaches that combine a fast actor with a slower/background coach or use an adaptive visual policy.
- Extract architecture, model weights, licence, input preprocessing, action mapping, inference latency, memory use, failure modes and score evidence.
- Reproduce the strongest accessible baseline in our own isolated branch before proposing changes.
- Keep public-board snapshots date-stamped. Separate confirmed Kaggle results from third-party leaderboard tracking.

### GGA-03 — Perception and state-estimation engineer

Build a lightweight observation pipeline using only the allowed screen and description inputs:

- Normalise frame sizes, colour channels and pixel values.
- Use current and previous frames to estimate motion, direction, scene change and object movement.
- Parse the textual game objective and control instructions.
- Extract simple, robust visual features: edges, colour regions, connected components, motion masks, HUD regions and likely interactive regions.
- Investigate OCR only where text is visibly present and useful (score, life, timer, objective); benchmark its latency and error rate.
- Maintain a compact state summary between decisions.

Do not rely on hidden game state, browser internals, DOM access, evaluator memory or any information not exposed through the official interface.

### GGA-04 — Fast policy/actor engineer

Build a low-latency actor that emits the required action-probability distribution. The actor should be cheap enough to run at the required decision cadence.

Candidate designs to compare:
- Deterministic action heuristics for menus, start screens, obvious controls and stalled states.
- A compact CNN or vision encoder over one/two frames plus an embedding of the game description.
- A policy head over the exact action space.
- A hybrid policy that combines visual logits, textual objective/control hints, state history and action-effect estimates.
- Temporal smoothing and action-duration logic, only if compatible with the official action API.

Use a stable, legal fallback distribution for every exceptional condition. Never emit NaN, infinity, negative probabilities or a vector with the wrong number of actions.

### GGA-05 — Slow coach and game-strategy classifier

Investigate a **two-timescale architecture**:

- Fast actor: rapid reflex decisions from compact visual features.
- Slow coach: infrequent strategic interpretation of game description and recent observations; it proposes an objective, candidate control pattern, or mode switch.

The coach may use a compact, open-weight vision-language model only if the model is permitted, its weights are available offline, its licence is compatible, and measured latency/memory fit the complete notebook budget. Never use a hosted API at evaluation time. Do not run a large VLM on every frame.

Compare the coach against a purely algorithmic state machine. Retain it only if ablation tests show a reliable score gain after accounting for runtime and variance.

### GGA-06 — Online adaptation and continual-memory engineer

Use the allowed cross-game memory to learn **general behaviours**, not hidden game identities:

- Record the relation between recent actions and subsequent frame changes.
- Estimate whether an action caused progress, obstruction, damage, loss of control or no visible effect.
- During a short, controlled exploration phase, probe a small number of plausible actions when uncertainty is high; account for the fact that the game does not pause.
- Update action preferences using observable progress proxies and confidence.
- Detect stagnation and trigger a strategy/mode change rather than repeating a failing action indefinitely.
- Carry compact lessons across games: control semantics, useful movement patterns, likely menu interactions and exploration heuristics.
- Reset episode-specific state at the correct boundary while preserving permitted cross-game memory.

The evaluator's internal score may not be exposed to the agent. Never assume it is. Build visual proxies from the allowed observations and validate their usefulness.

### GGA-07 — Evaluation scientist

Create a disciplined evaluation harness for the four public practice games:

- Reproduce starter performance.
- Run repeat seeds/episodes where supported.
- Use leave-one-practice-game-out evaluation to test whether a policy transfers rather than memorises one game.
- Track per-game score, mean, median, worst game, lower quartile, variance, failure/timeout rate, decision latency, frames per second, GPU memory and total notebook runtime.
- Run ablations: vision only, text only, frame difference, coach on/off, online adaptation on/off, memory on/off, each game-mode router on/off.
- Keep model selection separate from final submission selection.
- Do not treat four practice games as representative of all 32 hidden games.

### GGA-08 — Performance and packaging engineer

- Profile end-to-end, including preprocessing, model load, inference, memory updates and notebook overhead.
- Confirm every dependency and model weight is available in the Kaggle environment without runtime network access.
- Pin package versions where possible and remove unnecessary imports.
- Measure complete 32-game execution time if the official harness permits it; otherwise calculate and stress-test the maximum workload conservatively.
- Preserve sufficient runtime headroom for variance, model loading and final output generation.
- Test restart behaviour, missing assets, low-confidence observations and malformed frames.

### GGA-09 — Red-team and generalisation reviewer

- Look for overfitting to practice-game appearance, fixed screen positions, game order, one random seed or one action sequence.
- Test adversarial cases: blank/stuck frames, rapid scene changes, unreadable HUD, unexpected aspect ratio, menu loops and actions with no visible effect.
- Check that the agent follows only the permitted image/text/action interface.
- Verify the final source and dependencies satisfy the official licence and external-model rules.
- Reject any improvement that increases practice score but materially worsens leave-one-game-out transfer or runtime reliability.

## 6. Generalist technical strategy

The most promising starting point is a **hierarchical, adaptive, low-latency agent**, not an LLM that reasons from scratch on every frame.

### Recommended architecture

`Official observation -> frame/text preprocessing -> compact state estimator -> strategy router -> fast actor -> action distribution`

A slower coach and continual-memory module update the strategy router and actor bias at controlled intervals:

`recent transitions + description + state summary -> coach/adaptation -> strategy/memory update`

Key principles:

1. **Perception:** use two-frame temporal information rather than treating every image as an isolated screenshot.
2. **Control grounding:** parse the game's described controls and map them to the actual action vocabulary.
3. **Exploration:** use a limited, hypothesis-driven exploration budget; random actions for the full game are not a strategy.
4. **Exploitation:** favour action patterns with repeated evidence of progress, while retaining enough exploration to recover when the game changes.
5. **Stagnation detection:** detect low visual change or repeated states; switch action mode and test a new hypothesis.
6. **Memory:** preserve reusable control/interaction lessons across games, but clear episode-specific state.
7. **Generalisation:** use the four practice games to test transfer and policy robustness, not to hard-code four independent scripts.
8. **Model budget:** heavy reasoning should be sparse and asynchronous from the fast control path. A compact model that completes every decision reliably can beat a larger model that misses timing constraints.
9. **Portfolio of strategies:** use a router to combine universal reflexes with a small set of reusable strategy families (navigation/platforming, aiming/shooting, racing/steering, grid/puzzle interaction, menu/UI progression), but only when game evidence supports the classification.
10. **Public/private robustness:** score every game separately and avoid sacrificing a large fraction of games for a small gain on one practice game.

### Key experiments

- Starter vs deterministic heuristic baseline.
- Single-frame vs two-frame input.
- CNN actor vs feature-based actor vs hybrid.
- Description/control-conditioned policy vs visual-only policy.
- Coach disabled vs sparse coach vs more frequent coach.
- Fixed strategy vs adaptive strategy router.
- No memory vs cross-game memory.
- Random exploration vs uncertainty-driven action probes.
- Action-effect learning vs static action priors.
- Different action smoothing/duration policies, subject to interface rules.

For every run, report not only mean score but per-game performance and the worst games. A model is not accepted because one public score rose once.

### Generalist milestone targets

Treat the currently reported 0.588 leader as a moving benchmark, not a promise or an estimate of what our agent can immediately achieve. Establish a robust baseline first, then close the gap in measured steps. A sensible progression is: end-to-end valid submission; reproducible score; stable transfer across held-out practice games; then successive score improvements with no loss of runtime or reliability. Recalculate targets from the live leaderboard weekly.

### Generalist acceptance gates

- **Gate G1:** official interface and rules audited; untouched starter runs successfully.
- **Gate G2:** baseline agent produces valid action distributions and completes a full evaluation run.
- **Gate G3:** all practice-game runs are reproducible and logged with per-game scores.
- **Gate G4:** new policy beats baseline across repeated tests and held-out practice-game evaluation.
- **Gate G5:** no external inference/network dependency; model/dependency licences cleared; runtime headroom demonstrated.
- **Gate G6:** final notebook has a clean restart-and-run test and a complete source/asset manifest.

---

## 7. Repo layout and implementation discipline

Use separate roots. Adapt paths to the user's existing workspace rather than assuming a directory name.

```text
workspace/
  santa-2026/
    data/                 # official input and permitted public datasets
    src/                  # validator, solvers, search, allocator, portfolio
    notebooks/            # final Kaggle notebook and experiments
    tests/                # validators, property and regression tests
    artifacts/best/       # immutable best portfolio and CSV
    docs/
  generalist-gaming-agent/
    data/                 # practice assets and permitted model files
    src/                  # preprocessing, actor, coach, memory, router
    notebooks/            # final Kaggle notebook and experiments
    tests/                # protocol and model tests
    artifacts/best/       # immutable notebook, weights and reports
    docs/
```

Do not place competition data, Kaggle credentials, private notebook outputs or large weight files in public Git. Add `.gitignore` rules. Keep a public-source manifest and a separate local secret-free configuration.

For every model or algorithm change:

1. State the hypothesis and expected measurable effect.
2. Change one major variable at a time.
3. Run unit tests and the smallest useful benchmark.
4. Run the full practice/scored evaluation when the small benchmark passes.
5. Compare against the current champion using the correct metric direction.
6. Record the result and either promote or revert.

Use a common experiment schema, but do not share code dependencies across the two projects merely for convenience.

---

## 8. Final submission protocol

### Santa

- Freeze the selected per-puzzle portfolio.
- Regenerate the CSV from source data; do not hand-edit it.
- Verify exact columns, IDs, CSV quoting, JSON shape, program sizes and instruction counts.
- Run both independent validators on the final file.
- Recompute total score from the final file, not from an earlier in-memory object.
- Save the final CSV, checksum, validation report, source manifest and execution log.
- Run the final notebook in a clean Kaggle session with internet disabled.

### Generalist Gaming Agent

- Freeze the exact notebook and all model assets.
- Restart the notebook from a clean Kaggle session.
- Verify all assets load without internet and all actions obey the official protocol.
- Run the permitted full evaluation path and confirm runtime/memory headroom.
- Save notebook version, commit, asset hashes, logs and per-game analysis.
- Check live limits on daily submissions and final-submission selection before any upload.

### Submission control

Prepare the artefact and a submission summary, but do not upload or select final submissions until the user explicitly approves. Never make a final submission based on an unverified notebook or a score copied from a third-party page.

---

## 9. First Claude Code session: required sequence

Do not start by writing a giant solver or a giant agent. Execute this sequence and stop at the end of each phase to report findings and blockers.

**Phase 1 — Workspace and environment reconnaissance**
- Inspect current directory, repositories, Git status, Python/C++/Rust availability, Kaggle CLI configuration status (without exposing secrets), available CPU/RAM/GPU and existing local code.
- Do not overwrite or delete existing work.

**Phase 2 — Competition rule and asset audit**
- Inspect both official competition pages and download official files/starter notebooks using the user's existing Kaggle authentication.
- Produce two independent `RULES_AUDIT.md` files.
- Report exact submission contracts, dates in Bangladesh time, notebook/runtime limits, allowed assets, licence obligations and unresolved ambiguities.

**Phase 3 — Baseline reproduction**
- Santa: replay official sample, build the independent validator and confirm its total score.
- Generalist: run the official starter unchanged and record its actual score, runtime and action protocol.
- Do not make performance claims until both baselines are reproduced.

**Phase 4 — Public baseline archaeology**
- Santa: inspect public candidate portfolios and leading notebooks, audit licences, replay their programs and compare per-puzzle quality.
- Generalist: inspect leading public notebooks and their methods; reproduce the best accessible, licence-compatible approach.
- Produce a comparison matrix and recommend the first three experiments for each competition.

**Phase 5 — Implementation plan**
- Build a dependency graph, file-level implementation plan and test plan.
- Identify what can be parallelised safely.
- Estimate CPU/GPU/memory/runtime needs using measurements, not guesswork.
- Do not begin large-scale search/training until a valid fallback submission exists.

**Phase 6 — Experiment loop**
- Implement one hypothesis at a time, evaluate, record, promote or revert.
- Review the current leaderboard and public code weekly; do not blindly copy new notebooks.

At the end of each phase, produce a concise report with: findings, verified facts, unknowns, files changed, tests run, metrics, next experiment and any decision requiring user approval.

---

## 10. Research references to begin with

These are starting points, not substitutes for the official live Kaggle pages and rules:

### Official competition / benchmark pages
- Generalist Gaming Agent: https://www.kaggle.com/competitions/generalist-gaming-agent
- Generalist Gaming Agent benchmark: https://generalistgaming.org/competition/
- Generalist Gaming Agent FAQ: https://generalistgaming.org/faq/
- Generalist Gaming Agent benchmark mechanics: https://generalistgaming.org/benchmark/
- Santa 2026 – The Elf Calculator: https://www.kaggle.com/competitions/santa-2026

### Public Santa research leads
- “Santa is not happy” (reported public score 127,160): https://www.kaggle.com/code/prvsiyan/santa-is-not-happy
- “Santa 2026 | LNS + CP-SAT Recombine” (reported public score 132,256): https://www.kaggle.com/code/goodpjw2008/santa-2026-lns-cp-sat-recombine-lb-133-804
- Community programme pool and experiment dataset: https://www.kaggle.com/datasets/asteriospanoras/santa-2026-elf-programs-and-experiments
- Arithmetic-machine introduction and rules walkthrough: https://malcolmlow.com/2026/11/21/kaggle-santa-2026-elf-calculator-introduction/

### Generalist public leaderboard / notebook scouting leads
- Third-party dated board tracker: https://alexchilton.github.io/ml-competitions/board.html
- Kaggle Generalist Gaming Agent notebooks: https://www.kaggle.com/competitions/generalist-gaming-agent/code
- Public leaderboard: https://www.kaggle.com/competitions/generalist-gaming-agent/leaderboard

**Important:** Kaggle leaderboard values and deadlines can change. Refresh the official competition page before each submission and final decision.

---

# Copy/paste kickoff prompt

Read this entire `KAGGLE_DUAL_COMPETITION_CLAUDE_MASTER_PLAN.md` before acting. You are the technical lead for both competitions, but you must keep them in separate workspaces and follow the phase sequence in Section 9. Start with Phase 1 only, then Phase 2. Do not begin speculative optimisation yet. Audit the current official Kaggle rules, inspect the existing workspace without overwriting anything, and identify the exact starter/data/submission contracts. Use specialised subagents for independent research and code review where available, with one lead integrator. Never expose Kaggle credentials, never rely on hosted model APIs during evaluation, never access hidden evaluation material, and do not submit anything without my explicit approval. Report verified findings separately from assumptions and unresolved questions. Your goal is to build the strongest reproducible, rules-compliant solutions possible—not to claim a top rank without evidence.
