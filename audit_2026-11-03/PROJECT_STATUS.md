# PROJECT_STATUS (2026-11-03, evening UTC)

Labels: **[V]** verified today; **[H]** historical, not re-verified; **[?]** unknown. Scores marked [V] were read from the Kaggle CLI today.

## 1. Gemma 4 Developer Agent (deadline: entry 2026-11-25, final 2026-12-02) [H: dates from README]

| Item | Status |
|---|---|
| Scores (public) | 0.05 (ref 57463370), **0.06 (57501108, best)**, 0.03 (57893727). [H] |
| Pending | **EXP-041 (ref 57953904)**: public Budget-Fit prompt and budgets, E4B, one change from the public file (model). PENDING [V]. |
| Local evidence | EXP-033 (51 new tasks, paired): baseline 9/51, guard 7/51, p = 0.6875, INCONCLUSIVE. Earlier 20/31-task screens also inconclusive. [V: file read today] |
| Known noise | Identical files vary by ~±3 tasks (up to ~6) per public notebook data; one task is ~0.017. [H, third-party] |
| Small-model board | Top 0.10 (10 teams), 0.08 (42), 0.06 (116; we were rank 64 of ~501). [H, 2026-11-03 research, not re-read] |
| Outstanding approvals | None open. Standing rule: 1 submission/day, 1 pending; each needs owner approval. |
| Open uncertainties | Whether E4B + public prompt beats 0.06; why local pass rate (0.18) is far above the board (0.06). [?] |

## 2. Name That LLM (deadline: entry 2027-01-06, final 2027-01-13) [H]

| Item | Status |
|---|---|
| Best-known public LB | **0.592** (unmodified public fork). [H] Own probes: 0.591 (+own member), 0.481 (assignment), 0.520 (centred+clusters), 0.527 (plain only). [H: logged] |
| Pending | **Ref 57955024**: unmodified copy of public notebook `zbigniewkirchner/0-667-pairwise-verifier-matched-external-rows`; PENDING [V]; expected ~8 h run. Its public score of 0.667 is the original author's claim, not ours. |
| Local evidence | 5-fold plain OOF 0.556; centred (true groups) 0.648 OOF; at m = 2 passages per prompt centred 0.506 vs plain 0.557 (EXP-043, simulation on saved features). This protocol is a **hypothesis** about the hidden test, not an established property. [V] |
| Decisions on record | Centred head, cluster assignment and 8B/14B retrain dropped (owner-approved 2026-11-03). No NTL submissions without a new pre-registered idea. [V] |
| Outstanding approvals | None open. Licence review of pool and of the copy's 16+8+8 inputs not done. |
| Open uncertainties | Whether the copy reproduces ~0.667 (run could fail or score differently); hidden-test passages-per-prompt; plain OOF→LB offset (~0.03). [?] |

## 3. Google Verifiable Quantum Circuit Compilation (ends 2027-01-20) [H]

| Item | Status |
|---|---|
| Best-known public score | **3.26938** (ref 57590926, v5) [V]. Earlier: 1.66872 (v1), 1.78181 (v2), 3.16080 (v3), 3.17437 (v4). [H/V] |
| Per-task (local) | invsqrt 4.90x, dqi ~6.5x (my derived estimate from the v5 score; not in the logs), dfthcsos 1.09x. [H/derived] |
| Leaderboard position [V, today] | **2,183 teams; top-1 28.83, top-5 26.81, top-10 26.35, top-20 25.53, top-50 24.60, top-100 24.49. Our 3.269 ranks ~1843rd.** The distribution has moved since the 2026-10-24 notes (390 teams, top-5 10.9). |
| Pending | None. |
| Review status | v1/v2 reviewed by external AIs; **E6-E14 and v3-v5 not independently reviewed** [H]. |
| Git | E12-E14 artifacts (the v5 circuit) are untracked. [V] |
| Outstanding approvals | Any further submission; reuse of public notebook code; final-pick choice (2 allowed). |
| Open uncertainties | Whether the hidden evaluation matches local salts at the thin margins (dfthcsos E_gap 1.83%); whether any lever can reach the top-5 score (see PRIORITY_PLAN). |

## 4. Cross-project state

- No GPU job is running that I launched except the pending NTL rerun (Kaggle-side).
- Kaggle GPU quota remaining: **[?]** not visible via the CLI.
- Session job polls scores every ~2 h (session-only).
