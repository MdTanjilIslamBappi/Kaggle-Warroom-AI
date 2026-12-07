# Kaggle ConnectX — Competitive Strategy and Claude Code Execution Instructions

**Project:** Kaggle ConnectX (`https://www.kaggle.com/competitions/connectx`)

**Prepared:** 3 December 2026  
**Operating principle:** Maximise the agent's legitimate playing strength. No cheating, environment manipulation, hidden-information access, external communications during evaluation, or rule circumvention.

---

## 1. Executive strategy

ConnectX should be treated as a deterministic, perfect-information game-engineering problem—not primarily as a large-language-model or GPU-training problem.

Our strongest route is to build a fast, reliable search agent with:

1. Correct board parsing and legal-move generation for the supplied configuration.
2. Immediate win detection and forced-loss prevention.
3. Iterative-deepening Negamax with alpha-beta pruning.
4. Excellent move ordering, transposition caching and symmetry reduction.
5. Connect-Four tactical knowledge: playable threats, double threats, parity, support squares and zugzwang.
6. A compact, independently verified opening/endgame knowledge base where it gives measurable value.
7. A robust evaluation function for positions outside the completed search horizon.
8. A tournament harness that tests both player positions and a varied opponent pool.
9. A strict runtime guard that always returns a legal move within Kaggle's deadline.

Do not assume that using more AI models will make this agent stronger. LLMs can help Claude research and review algorithms during development, but the submitted agent should make decisions using deterministic local computation. If a learned model is tested, it must demonstrate a measurable improvement over search alone and fit all execution requirements.

## 2. Competition facts and constraints to verify at every release

The ConnectX competition is a rolling simulation competition. Agents play games against other submitted agents and receive a dynamically updated skill rating. It is not a conventional fixed train/test leaderboard.

The currently published environment rules specify:

- Submission is an agent that returns an action.
- Only modules available in the Kaggle Kernels notebook image may be used.
- The agent's sole purpose is to generate an action.
- Maximum agent file size: 100 MB.
- Action deadline: 2 seconds per invocation; 60 seconds for the first invocation.
- An error, exception, timeout or invalid action loses the episode and may invalidate the submission.
- The public competition rules state a maximum of two submissions per day.
- The leaderboard is rolling; a submission older than two months is invalidated from the leaderboard.
- Evaluation may make episode replays and actions publicly available.
- No ingress or egress is permitted during evaluation: the agent must not pull external information or send information out.

Before every submission, re-open the official Rules and Environment Rules pages. Rules and implementation details may change. Validate the accepted upload format against the current official starter notebook / Kaggle CLI instructions.

Official references:
- Competition: https://www.kaggle.com/competitions/connectx
- Rules: https://www.kaggle.com/c/connectx/rules
- Environment rules: https://www.kaggle.com/competitions/connectx/overview/environment-rules
- Evaluation: https://www.kaggle.com/competitions/connectx/overview/evaluation
- Kaggle Environments source: https://github.com/Kaggle/kaggle-environments

## 3. What “victory in every scenario” can and cannot mean

We must pursue the strongest legitimate policy, but must not claim an impossible guarantee.

Standard Connect Four (7 columns × 6 rows, connect 4) is solved: with perfect play from the initial position, the first player has a forced win. Consequently, a second player cannot guarantee a win—or even a draw—against a perfect first player. A first player can force a win only by following a correct strategy; careless play can throw away that advantage.

The ConnectX environment exposes `rows`, `columns` and `inarow`, so do not assume every game necessarily uses the standard 7×6/4 configuration. The theoretical result for standard Connect Four must not be applied blindly to other board dimensions or win lengths.

Our objective is therefore:

- Take every immediate win.
- Never miss a forced block when one exists.
- Avoid moves that permit a forced loss when a safer outcome exists.
- Prove wins where search or a trusted tablebase permits it.
- Otherwise maximise the minimax outcome (win > draw > loss) and, against non-optimal agents, maximise empirically measured win probability without violating tactical safety.
- Always return a legal move before the deadline.

## 4. Architecture

### 4.1 Runtime agent

The final submission should expose the competition's expected callable interface, normally:

```python
def agent(observation, configuration):
    ...
    return column_index
```

The runtime path must be self-contained. It must not use network access, shell commands, filesystem discovery outside its own packaged assets, online model services, Kaggle APIs, external databases or any process that sends data outside the submission.

Use only standard-library modules unless the team verifies that an additional module is present in the Kaggle notebook image and allowed by the current environment rules. Prefer a standard-library-only implementation to reduce packaging and import risk.

### 4.2 Configuration-general board representation

Read all dimensions from `configuration`:

- `rows`
- `columns`
- `inarow`

Read `observation.board` and `observation.mark` from the observation. Treat the board as a flattened row-major grid, consistent with the Kaggle environment specification. Verify this interpretation with the actual installed `kaggle-environments` package and tests; do not infer dimensions from a hard-coded constant.

For each column, determine the landing row by scanning from the bottom upward. A legal action is a column with at least one empty cell. Confirm against the actual environment implementation and starter notebook before finalising the parser.

Implement two internal representations:

1. **Generic representation:** a compact list/array grid and general win-checking logic that works for arbitrary legal `rows`, `columns` and `inarow` configurations.
2. **Optimised standard representation:** a Connect-Four bitboard representation for the common 7×6/4 configuration, with a proven mapping and exhaustive unit tests.

Use the generic engine as the correctness reference. The optimised path may be enabled only when the configuration exactly matches the dimensions and assumptions it supports.

### 4.3 Search engine

Implement a Negamax search with alpha-beta pruning and iterative deepening.

Required components:

- Legal move generation.
- Immediate-win detection for the current player.
- Immediate-win detection for the opponent and forced blocking.
- Move ordering: immediate wins first; forced blocks next; then moves ordered by centre preference and tactical potential.
- Alpha-beta bounds and terminal scores that prefer faster wins and slower losses.
- Transposition table keyed by a collision-safe position/side-to-move representation, with depth and bound type (exact/lower/upper).
- Board reflection symmetry canonicalisation where applicable.
- Search-depth and node-count instrumentation in development builds.
- Iterative deepening so there is always a completed result available if the time budget expires.
- A safe fallback move chosen from the last fully completed depth (or a validated legal-move heuristic if no depth completes).

For standard Connect Four, evaluate a bitboard implementation using the common sentinel-row layout (one unused bit per column) only after validating its win detection, move generation, keying and terminal handling against the generic grid implementation.

### 4.4 Tactical evaluator

The evaluator should understand more than raw piece counts. Include and test:

- Centre control, weighted by distance from the centre.
- Count of unblocked `inarow` windows and their occupancy.
- Threats with one empty cell, but only when that empty cell is currently playable or can become playable safely.
- Vertical, horizontal and both diagonal threats.
- Double-threat creation and prevention.
- Gravity: an empty cell is not an immediate threat if pieces must first be placed below it.
- Whether a move makes a winning square playable for the opponent.
- Odd/even row parity and move-order consequences in endgames.
- Terminal win/draw/loss above all heuristic terms.

Avoid naïve scoring that rewards a three-in-a-row without checking whether its completion square is reachable or whether it gives the opponent a win. Add tactical regression tests for these cases.

### 4.5 Optional advanced search

Explore only after the baseline agent is correct and strong:

- Threat-space search and proof-number search for forcing lines.
- PVS (Principal Variation Search) after alpha-beta is stable.
- Aspiration windows after iterative deepening is stable.
- Killer/history heuristics if benchmarks prove useful.
- Exact endgame solving when the remaining state space is small.
- Compact opening book generated from our own verified solver or from sources whose licence and usage rights have been checked.

Do not spend time implementing several advanced algorithms simultaneously. Benchmark each addition independently and retain it only if it improves playing strength under the actual runtime budget.

## 5. Use of Kaggle private models and datasets

ConnectX is small and deterministic enough that a conventional neural policy is not the first priority. A search engine should be the core decision-maker.

Kaggle private assets may still add value in narrowly defined roles:

### 5.1 Private dataset: positions and outcomes

Create a versioned private dataset containing only data we are entitled to use:

- Board state and configuration.
- Side to move.
- Legal moves.
- Search depth and node count.
- Search-derived outcome: forced win / draw / loss where established.
- Search-derived score and principal variation where available.
- Move selected by the strongest verified search agent.
- Outcome against a named internal baseline (our own version identifier, not private information about other users).
- Source and licence metadata for any public opponent implementation used.

Generate training/evaluation splits by game or opening family, not random individual positions alone, to reduce leakage between near-identical positions.

### 5.2 Optional private models

Only test compact models for:

- Move ordering (predict which legal move is most promising to search first).
- Position-value approximation at shallow depth.
- Opponent-style classification based solely on the current episode's publicly observable move history.

The model must never override a proven immediate win, a forced block, a proven minimax result or a safety check. Neural inference must remain optional and must not jeopardise the 2-second action limit.

A learned model is accepted only when a controlled tournament shows a repeatable improvement over the non-neural search baseline. Otherwise, remove it.

### 5.3 Packaging rule

Do not assume a Kaggle Models attachment is available to a ConnectX `.py` agent at runtime. Verify the competition's actual submission interface. If the agent must be a single Python file or an accepted archive, package only the compact, permitted assets in that submission and remain below 100 MB. Do not rely on an online Kaggle model download during evaluation.

## 6. Opponent modelling — legitimate use only

Use only information legitimately available to the agent in the current observation and public competition materials.

Allowed development/research examples, subject to the current rules:

- Analyse publicly downloadable episode replays.
- Compare our own versions against public baseline agents.
- Study public, OSI-approved open-source agents while complying with their licences.
- Infer simple tendencies from the opponent's legal moves already visible on the current board.
- In positions where multiple moves have comparable minimax values, select the move with the best empirically supported exploitative value.

The submitted agent must not:

- Identify opponents through external lookups during evaluation.
- Make network requests or send telemetry.
- Read another agent's private files, memory or process state.
- Depend on private non-public code or data shared outside an authorised team.
- Alter Kaggle's environment, rating process, replay system or opponent execution.
- Return invalid actions, crash deliberately, stall or attempt to exceed runtime limits.

Use a robust objective: minimax safety first, opponent exploitation second. If opponent inference is uncertain, fall back to the strongest general strategy.

## 7. Development and experiment plan

### Phase 0 — Rules and environment audit

1. Confirm competition participation and current rules acceptance.
2. Download/inspect the official starter notebook and current environment implementation.
3. Record the exact observation/action schema and default configuration.
4. Confirm the actual runtime constraints and submission format.
5. Inspect the current leaderboard as a dated snapshot; do not hard-code a target rating as if it were permanent.
6. Confirm the local `kaggle-environments` version and available test setup.

Deliverable: `CONNECTX_RULES_AND_ENVIRONMENT_AUDIT.md`.

### Phase 1 — Correct baseline

1. Implement a legal-move baseline.
2. Implement generic grid parsing and win detection.
3. Add immediate-win and forced-block logic.
4. Add a centre-first heuristic.
5. Build a local evaluation harness.
6. Verify that the agent plays itself without errors and never returns an invalid move.

Deliverable: `connectx_agent_v0.py` and a passing correctness test suite.

### Phase 2 — Search baseline

1. Implement Negamax + alpha-beta.
2. Add iterative deepening and a hard deadline guard.
3. Add transposition caching and move ordering.
4. Add tactical evaluation and standard-board bitboard acceleration.
5. Run controlled tournaments against all baselines.

Deliverable: `connectx_agent_v1.py`, benchmark table and profiling report.

### Phase 3 — Tactical strength

1. Add double-threat detection and gravity-aware threats.
2. Add symmetry reduction and endgame search.
3. Investigate opening knowledge and a compact endgame database.
4. Add tactical regression positions, including known traps and forced lines.
5. Confirm first-player and second-player performance separately.

Deliverable: `connectx_agent_v2.py` and tactical test report.

### Phase 4 — Opponent robustness and optional learned guidance

1. Benchmark against random, greedy, heuristic, minimax and our previous agent versions.
2. Include open-source opponents only when licences permit use and redistribution.
3. Test public replay-derived patterns offline.
4. Try a compact move-ordering model only if it can be trained from permitted data.
5. Compare model-guided search with identical search without the model.
6. Reject any model that worsens runtime, correctness or tournament results.

Deliverable: ablation report and a decision to retain/remove learned guidance.

### Phase 5 — Packaging and release

1. Produce the exact accepted submission format.
2. Keep all assets under the 100 MB limit.
3. Verify only allowed imports are used.
4. Run the packaged agent in the actual Kaggle environment, not just unit tests.
5. Measure worst-case and percentile action latency on representative positions.
6. Test first invocation and later invocations.
7. Test malformed observations defensively where feasible; always return a legal move for valid input.
8. Confirm no network, file-exfiltration or external-service dependencies.
9. Submit only with user approval.
10. Track the rolling rating and preserve the best known version.

Deliverable: release candidate, hash, build notes, test evidence and submission notes.

## 8. Tournament methodology

A single self-play result is not sufficient evidence.

Create a local tournament harness with:

- Alternating player positions for every matchup.
- A fixed, recorded set of opening positions.
- Randomised tie-breaking only in offline experiments (unless deterministic production behaviour is preferred).
- Repeated matches across the same candidate set.
- Both win rate and draw rate.
- Confidence intervals or bootstrap intervals for win-rate comparisons.
- Separate reporting for first-player and second-player results.
- Runtime: median, 95th percentile and maximum action latency.
- Node count and reached depth.
- Invalid-action count and timeout count (both must be zero).

Opponent pool:

1. Kaggle random agent.
2. Simple centre-first baseline.
3. Immediate-win/block heuristic.
4. Greedy window evaluator.
5. Previous internal release.
6. Search variants with different depth/time settings.
7. Open-source external agents with verified OSI-approved licences.

Avoid overfitting to only one internal opponent. Maintain a held-out tournament pool and do not tune against it every iteration.

## 9. Correctness test requirements

The following must be automated:

- Flattened board index ↔ row/column conversion.
- Gravity and landing-row calculation.
- Full-column detection.
- Legal move generation.
- Horizontal, vertical and both diagonal win detection.
- Detection of immediate winning moves for either side.
- Forced single-threat block.
- Multiple simultaneous threats and unavoidable-loss detection.
- No move may create an immediate opponent win if another safe move exists.
- Search score sign and side-to-move correctness.
- Transposition-table bound semantics.
- Symmetry transformation consistency.
- Terminal states and full-board draws.
- Generic fallback on non-standard configurations.
- Deadline fallback always returns a legal action.
- Agent self-play under the Kaggle environment.

Cross-check the optimised bitboard engine against the generic grid engine over a large corpus of legal reachable positions generated by random play and search.

## 10. Runtime engineering

The environment rule is strict. Use a conservative internal budget below the official 2-second action deadline. The exact budget must be measured in Kaggle's execution environment; begin with a safe target around 1.3–1.5 seconds for subsequent actions and tune only with evidence. Never rely on using the full deadline.

- Use `time.monotonic()` for elapsed time.
- Check the deadline periodically during search.
- Preserve the last completed iterative-deepening result.
- Keep a prevalidated legal fallback move ready.
- Avoid expensive imports and initialisation during normal turns.
- Do not run offline training or model construction inside the agent invocation.
- Keep stdout/stderr quiet unless the interface explicitly supports bounded diagnostics.

The first invocation has a separate, longer limit, but still initialise efficiently and do not rely on the first-turn allowance to make later turns viable.

## 11. Claude Code operating protocol

You are the lead ConnectX game-engineering researcher and implementation agent.

Work in the existing ConnectX project directory if present. Do not overwrite unrelated files. Start by inspecting the workspace and preserving existing work.

### Your responsibilities

- Read the official competition and environment rules before coding.
- Inspect the official starter notebook and source implementation.
- Use specialised subagents where available, with non-overlapping tasks:
  - Rules Auditor: constraints, interface and packaging.
  - Search Engineer: Negamax, alpha-beta and transposition table.
  - Tactical Analyst: threats, parity, opening/endgame theory.
  - Test Engineer: reference implementation, regression and fuzz tests.
  - Tournament Analyst: opponent pool, statistics and performance.
  - Red-Team Reviewer: find correctness bugs, timeout paths and rule risks.
- The integration lead owns the interface and merges only tested changes.
- Do not allow multiple agents to edit the same core file concurrently.

### Evidence-first development

For every proposed improvement:

1. State the hypothesis.
2. Implement it behind a feature flag or in an isolated branch/file.
3. Run correctness tests.
4. Run the same tournament corpus against the baseline.
5. Report first-player/second-player win and draw rates.
6. Report action latency and memory/file size.
7. Keep or reject the change based on measured evidence.

Never claim an improvement without benchmark results.

### Mandatory safeguards

- No paid API usage. Any Gemini/other API usage must remain disabled for this project unless separately approved, and it is not needed for the runtime agent.
- No external network calls in the submitted agent.
- No hidden-state access, opponent process inspection, environment tampering, telemetry, rating manipulation or invalid-action tricks.
- No unlicensed copied code or models.
- Do not submit without explicit user approval.
- Do not make absolute claims that every game can be won. Explain theoretical limits by player position and configuration.

## 12. Exact first prompt for Claude Code

Copy the following prompt into Claude Code:

---

You are leading our Kaggle ConnectX competition project. Read this entire document before taking action.

Our objective is to create the strongest legitimate ConnectX agent we can. We want to compete for the top rolling leaderboard position, but must obey all Kaggle competition and environment rules. We will not use cheating, hidden-state access, environment manipulation, network calls, telemetry, rating abuse or unlicensed code.

**Start with Phase 0 and Phase 1 only. Do not submit anything.**

1. Inspect the existing workspace and preserve all existing files.
2. Audit the current official ConnectX rules, Environment Rules, starter notebook, Kaggle Environments implementation and accepted submission format.
3. Record the exact `observation`, `configuration`, board layout, action schema, available modules, 100 MB limit and action timeouts.
4. Build a generic, configuration-aware reference engine and correctness tests.
5. Implement a safe baseline that takes immediate wins, blocks immediate losses and otherwise selects a legal central move.
6. Create a Kaggle Environments self-play test and test against the random agent.
7. Verify that the agent never emits an illegal action, crashes or exceeds the measured runtime.
8. Produce `CONNECTX_RULES_AND_ENVIRONMENT_AUDIT.md`, `connectx_agent_v0.py`, automated tests, a benchmark report and a list of unresolved questions.

Do not begin advanced search, neural training, model downloads or Kaggle submission until Phase 0/1 evidence has been reviewed. Then propose the next implementation steps with estimated compute requirements and measurable acceptance criteria.

Remember: standard 7×6 Connect Four is a proven first-player win under perfect play. Do not promise that the second player can always win against a perfect first player. Optimise the achievable game-theoretic result and exploit mistakes only through legal decisions based on the visible board.

---

## 13. Definition of done

A ConnectX release is eligible for submission only when:

- It passes all automated correctness tests.
- It plays complete episodes against itself and the official environment without invalid actions.
- It has zero known timeout/crash conditions in the benchmark suite.
- Its action latency is safely below the limit in representative worst-case positions.
- It performs better than the previous version in a controlled tournament, or has a clearly documented strategic reason for release.
- Its exact package complies with the current agent size, import and submission rules.
- It contains no network dependency, hidden-state access, exfiltration or other prohibited behaviour.
- The user has approved the submission.

**Primary measure:** robust tournament performance and rolling skill rating, supported by reproducible experiments—not code volume, model size, number of agents or unverified claims.
