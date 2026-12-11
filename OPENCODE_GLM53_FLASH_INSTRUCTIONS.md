# OpenCode × GLM-5.3-Flash (NVIDIA API) — Leaderboard Climbing Instructions

**Version:** 1.0 · **Date:** 2026-12-11
**Audience:** OpenCode sessions (every agent in `.opencode/agents/`) and the human operator
**Subordinate to:** `AGENTS.md` (canonical). Strategy source: `ACTION_PLAN_2026-12-11.md`.
**Launcher:** `scripts/opencode_glm.sh`

> **Read this first: what GLM-5.3-Flash is for here.** It is the **reasoning and coding engine
> behind OpenCode**. It is *not* a component of any submission. Kaggle code competitions run
> offline, so no NVIDIA API call can ever happen at scoring time. Using GLM-5.3 **weights** as an NTL
> feature model is a separate question, governed by licence rules (§7.1).

---

## 1. Policy position: why an override, not a new default

| Item | Decision | Why |
|---|---|---|
| Project default model | **Unchanged**: Nemotron 3 Ultra (`.opencode/opencode.jsonc`) | AGENTS.md §10 and `tests/test_agents.py` enforce it. Changing it would break the suite and the documented policy. |
| How GLM-5.3-Flash is used | **Per-session override**: `opencode run -m nvidia/<GLM id>` via `scripts/opencode_glm.sh` | Same mechanism as the documented Nemotron Bolt fallback. No config edits, no undocumented fields (AGENTS.md §15 "No Invention"). |
| When to use GLM-5.3-Flash | High-volume **coding, refactoring, kernel writing, log triage, data wrangling** | Flash-class models are fast and cheap per call, which suits iterative engineering |
| When to keep Nemotron Ultra | **Gate decisions, red-team review, final-submission audit** | Using a *different model family* for review makes it partly independent of the builder. This is a deliberate check against self-confirmation. |
| Cost | **Free tier only.** On any credit/quota response: stop, log, report. | AGENTS.md §10 |

Record the adoption once in the competition's `DECISION_LOG.md`:
`D-<date>-GLM: OpenCode builder sessions use GLM-5.3-Flash (NVIDIA free tier) via per-session override; reviewer/gate sessions stay on Nemotron Ultra.`

---

## 2. Setup and verification (run on the workstation, once per day)

AGENTS.md §15 requires us to verify the model's actual tool-calling behaviour before relying on it.

```bash
# 0. Key lives in .env (gitignored). Never paste it into prompts, code or configs.
grep -q '^NVIDIA_API_KEY=' .env || echo "add NVIDIA_API_KEY to .env"

# 1. Resolve the exact model id from NVIDIA's live catalogue (never guess it)
scripts/opencode_glm.sh resolve
#    -> prints e.g. <publisher>/glm-5.3-flash   (actual publisher prefix varies)
#    If 0 or >1 matches: the script lists candidates; pin one:
export GLM_MODEL_ID="<exact id from the list>"

# 2. Smoke test: chat + tool call (OpenCode agents are useless without tool calling)
scripts/opencode_glm.sh verify        # must print "PASS: chat + tool-calling OK"

# 3. Confirm OpenCode itself resolves it (flags differ across versions; check --help)
opencode --help | grep -E -- '-m|--model|--agent'
scripts/opencode_glm.sh run experiment-manager "List the files in competitions/ and stop."
```

**Uncertain or version-specific facts. Verify; do not assume:**
- That GLM-5.3-Flash is in the NVIDIA catalogue for *your* key, and its exact id. Step 1 settles both.
- That it is free-tier. Check the model card on build.nvidia.com and record the answer in `RESOURCE_REPORT.md`.
- Its context window and rate limits. Read them off the model card. Until known, assume **≤ 2 parallel agents** (the limit that fixed the 429s in commit `1a12a45`) and back off for **≥ 60 s** on HTTP 429.

If `verify` fails on tool calling, **do not use GLM for agent work**. Fall back to the Nemotron default and log it.

---

## 3. Session protocol (every GLM OpenCode session)

### 3.1 Context loading order (keep it short; Flash models degrade with bloated context)

1. `AGENTS.md` (loaded automatically)
2. `ACTION_PLAN_2026-12-11.md`: §1 portfolio and **only the lane section you are working on**
3. The newest `MASTER_STATUS_*.md`
4. The lane workspace: `TASK_LEDGER.json`, `DECISION_LOG.md`, latest `EXPERIMENT_LOG.md` entries
5. Only the source files the task touches, by explicit path

Do **not** load the `chatgpt_*`, `glm53_plan.md`, `nemotron_*` or `*_MASTER_PLAN.md` documents unless the task asks for them. They are superseded and contradict each other.

### 3.2 The climbing loop

```
1. REFRESH   pull live state (Kaggle submissions, LB, kernel status, quota) → MASTER_STATUS
2. SELECT    top task in lane queue by  (expected gain × P(success)) / cost
3. PRE-REG   write the gate BEFORE running: metric, threshold, n, noise floor, kill rule, time-box
4. BUILD     GLM session implements; small diff; tests added; runs locally/CPU first
5. VERIFY    validation-auditor (Nemotron) re-computes the metric independently
6. CHALLENGE red-team-reviewer (Nemotron) attacks any gain > noise floor or any submission candidate
7. DECIDE    commander: PROMOTE / KILL / REVISE → DECISION_LOG + EXPERIMENT_REGISTER
8. SUBMIT    only with explicit OWNER GO, recorded with ref id, file hash, pipeline, expected score
```

### 3.3 Hard rules (any violation means stop and report)

| # | Rule |
|---|---|
| H1 | **No submission, no kernel > 4 GPU-h, no public dataset push** without an explicit owner go in this session |
| H2 | **No external weights, data or code in an eligible build** before a licence audit entry exists (§7) |
| H3 | No test-label access or reconstruction, no multiple accounts, no exceeding the submission cap (AGENTS.md §4) |
| H4 | No paid endpoints, ever. Free-tier exhaustion protocol: stop, log in `RESOURCE_REPORT.md`, report |
| H5 | Secrets only via environment. Run `python -m warroom.secrets_scan <dir>` on changed directories (or the pre-commit hook) before every commit; repo-wide hits in `tests/test_secrets_scan.py` are intentional fixtures |
| H6 | Never claim a gain smaller than 2× the lane's measured noise floor |
| H7 | Every kernel source goes into the versioned repo **before** it is pushed to Kaggle. Never keep it only in `/tmp` |
| H8 | `python -m pytest tests/ -q` must be green before any commit |

### 3.4 GLM-specific working style

- **Ask for diffs, not essays.** Prompt pattern: *"Edit `<path>` to do X. Show the diff. Add or adjust a test. Run it. Report pass/fail with output."*
- **One task per session.** Flash models lose track across long multi-goal sessions. Hand off between sessions with a JSON summary (AGENTS.md §11).
- **Make it show its numbers.** Every metric claim must carry the command that produced it and the raw output line.
- **Use temperature 0–0.3 for code** and higher only for idea generation (research-scientist brainstorming).
- **Escalate reasoning-heavy steps** (gate design, statistical tests, licence interpretation) to a Nemotron Ultra session. Do not let Flash adjudicate them.

---

## 4. Ready-to-run task cards

Run each card with:
```bash
scripts/opencode_glm.sh run <agent> "$(cat <<'EOF'
<card text>
EOF
)"
```
Each card has a **gate** and a **stop condition**. Cards marked 🔒 need an owner go before the step that spends quota.

### 4.1 Generalist Gaming Agent (GGA): primary prize bet, 35% of effort

**GGA-1 Calibrate local → leaderboard** (`experiment-manager`) 🔒 submit step
> Read the GGA EXPERIMENT_LOG and every recorded (local score, LB score) pair. Build `reports/gga_local_vs_lb.csv` and compute the Spearman rank correlation. Prepare the 0.456 kernel stack as a submission candidate with its file hash. Do NOT submit. Print the exact submit command for the owner. After the owner submits, schedule 2 more identical submissions on different days to measure run-to-run SD.
> **Gate:** LB ≥ 0.42. **Stop:** if LB < 0.353 (the current best), open a regression investigation before any new feature work.

**GGA-2 Breadth reflexes** (`algorithm-engineer`, one session per component, in this order)
1. Start-screen solver (detect a static title screen, then try Enter, Space, click-centre and common keys)
2. Input-family probe (measure screen change per keys/click/drag in the first seconds and lock in the responsive family)
3. Novelty/screen-change exploration reward
4. Game-over detection, restart and best-run tracking
5. HUD score reader (OCR/digit template) feeding the coach

> For component <N>: implement it behind a feature flag in the agent package. Add unit tests on recorded frames. Run the local harness on the 4 public games **and** the proxy suite (GGA-3). Report the per-game delta and SD over ≥ 3 seeds.
> **Gate:** proxy-suite mean gain > 2 SD and no game regresses by > 0.05. **Stop:** two failed gates on a component, then KILL it.

**GGA-3 Board-predictive proxy suite** (`data-engineer`)
> Assemble 20–40 open-source, licence-compatible games across genres (platformer, puzzle, shooter, racing, arcade, menu-heavy) that run headless with the same observation/action interface. Record each game's licence in `DATA_AUDIT.md`. Re-score every historical submission's agent on the suite.
> **Gate:** Spearman(suite, LB) ≥ 0.7. Until then, no component is promoted on the 4 public games alone.

**GGA-4 Per-genre controllers** (`ml-architect`, January)
> A two-timescale design: fast reflex actor plus slow coach that classifies genre within the first N seconds and loads a controller. Cross-game memory stores general behaviours, never game identities.
> **Gate:** proxy suite +0.05 over GGA-2; LB ≥ 0.55.

**GGA-5 Robustness freeze** (`validation-auditor`, February)
> Runtime headroom ≥ 25%, exception → reflex-only fallback, 3 full no-crash runs, determinism check, licence audit of every bundled model. Freeze on 2027-02-20.

### 4.2 VQCC (Quantum): deterministic climb, 25% of effort, final 2027-01-20

**Q-G0 Eligibility audit** (`research-scientist` builds; `validation-auditor` on Nemotron signs off) **runs first**
> For each v10 component (Rithvik 37q invsqrt `d2148a7c`, syed dqi `fc2564c6`, syed chem loaders), record: licence, redistribution rights, generator provenance and compliance with the "own work"/winner-release rule. Output `reports/Q-G0_eligibility.md` with PASS/FAIL per component.
> **Stop:** any FAIL, then that component must be replaced before any new submission.

**Q1 Own invsqrt at ≤ 35 qubits** (`algorithm-engineer`)
> Follow pre-registration VQCC-20261206-001. Static design model first (CPU), then build and run the official verifier with 3 salts.
> **Gate:** verifier pass and qubits ≤ 35 within the Toffoli budget. Lever ≈ +0.634 GM per the Q11 table.

**Q2 Chemistry copy drop C45 → 44** (`algorithm-engineer`)
> Regenerate the missing NPZ (pin numpy/scipy versions to match the hash), then follow VQCC-20261206-002.
> **Gate:** verifier pass, +0.071 GM.

**Q4 Construction literature sweep** (`research-scientist`, 2-day time-box)
> Survey recent constructions for inverse-square-root arithmetic and QROM/table loading (windowed arithmetic, measurement-based uncomputation, qubit-count/Toffoli trade-offs). Output ≤ 3 concrete constructions, each with an estimated qubit and Toffoli count against our current numbers.
> **Stop:** none beats current counts on paper, so close Q4.

Bars: GM ≥ 33.7 by 2027-01-10 (top-5 territory). Beating #1 (35.27) requires Q4 to land.

### 4.3 Name That LLM (NTL): conditional, 25% until the 2026-12-18 gate

**N0 8B stage-1 verification** (`experiment-manager`)
> Fetch the `ntl076-gpu-8b-s1` log. Confirm `loaded truncated fp16 base`, `saved stage 1`, `s1.pt True` and no OOM. Only if all four hold, prepare (do not push) `ntl076-gpu-8b-folds`, plus a push command for the owner. 🔒
> **Gate:** 5-fold plain OOF > 0.58. **Stop:** ≤ 0.58, then stop 8B spend.

**N1 Licence-clean likelihood features**: the decisive lever (`research-scientist` + `data-engineer`)
> (a) Map each of the 18 label models to an open-weight model (itself, a same-family sibling or its base) whose **upstream** licence permits redistribution. Cite the model card URL and licence for each. (b) For approved models, quantise **from the official upstream weights** ourselves and publish them as our own private Kaggle dataset with the licence file. 🔒 for the dataset push. (c) Extract per-text token log-prob features (mean, SD, quantiles, rank stats) on the 40k pool; stack them with lora_plain + ngramG + Sinkhorn under the existing group-free CV.
> **Gate (2026-12-18):** likelihood-only OOF ≥ 0.50 **and** blend OOF ≥ 0.62. **Stop:** miss, then NTL drops to a final safe submission only; budget moves to GGA.

**N2 Runtime feasibility** (`algorithm-engineer`)
> Estimate (test rows × models × tokens) ÷ measured tokens/s on the allocated GPU. Must fit in ≤ 7 h of the 9 h offline limit; otherwise drop models in order of marginal OOF gain.

**Standing rules:** keep Sinkhorn; **never** hard panel assignment (board −0.009 to −0.017); never re-use the unknown-licence GGUF mirrors.

### 4.4 Santa 2026: maintain, 10% of effort, final 2027-01-28

**S1 Daily merge (automate)** (`experiment-manager`)
> Script the daily licence-clean public-pool merge plus `validate`, `referee` and `elf_verify`. Emit a candidate only if it is strictly shorter, with the new total and the changed puzzles. 🔒 submit.

**S2 Gap forensics** (`data-intelligence`)
> For every puzzle, record our length, the best public length and a lower bound. Report whether the ~2,480-instruction gap is concentrated (top-k puzzles hold > 50%) or diffuse.

**S3 One new method family** (`research-scientist` chooses, `algorithm-engineer` builds), ≤ 20 core-h, closes 2026-12-31
> Pre-register one family suited to S2's answer (e.g. exact whole-program synthesis with an incremental length bound on the concentrated puzzles, or equality-saturation rewriting).
> **Gate:** ≥ 50 instructions saved on the target set. **Stop:** miss, then Santa reverts to S1 only.

---

## 5. Cadence and quota

| Rhythm | Action |
|---|---|
| Daily, start | `scripts/opencode_glm.sh verify`, then a REFRESH session that writes `MASTER_STATUS_<date>.md` |
| Daily | Santa S1, plus one or two lane cards. **≤ 2 concurrent GLM sessions**, ≤ 2 Kaggle GPU kernels |
| Before each GPU push | Resource estimate in `DECISION_LOG.md`, then owner go |
| Weekly (Friday) | Commander (Nemotron) portfolio review: gains vs plan, reallocate per §1 of the action plan |
| Gate dates | NTL 2026-12-18 · Santa S3 2026-12-31 · VQCC bar 2027-01-10 · GGA freeze 2027-02-20 |
| Final-pick runbooks | Written ≥ 7 days before each final deadline (NTL, VQCC, Santa, GGA) |

---

## 6. Failure handling

| Symptom | Action |
|---|---|
| HTTP 429 | Back off ≥ 60 s, then exponentially; cut to 1 concurrent session; batch prompts |
| HTTP 402/403 (credits/quota) | **Stop all GLM work.** Log in `RESOURCE_REPORT.md`; continue on Nemotron or local tooling; report to the owner |
| Model id disappears from the catalogue | `resolve` fails, so switch to the Nemotron default for the session and record it |
| Tool calls malformed or ignored | Re-run `verify`. If it fails, GLM is unfit that day; use Nemotron |
| GLM output contradicts test output | Tests win. Record the discrepancy and do not merge |
| Kaggle kernel OOM/timeout | Do not relaunch blind. Diagnose from the log first (see the NTL 8B bugs in MASTER_STATUS 12-07) |

---

## 7. Compliance specifics

### 7.1 GLM weights as an NTL feature model (separate from the API)
GLM-5.3 likely matters as a *label* in NTL, and its likelihood features power the public 0.73 notebook. It may enter a prize-eligible notebook **only** if:
1. the upstream GLM weight licence permits redistribution and commercial use (check the official model card; terms are version-specific), **and**
2. we produce the quantised artefact ourselves from the official weights and publish it with its licence, **never** using the unknown-licence GGUF mirrors, **and**
3. it fits the offline runtime (N2).

### 7.2 Use of an LLM assistant
Using an AI coding assistant during development is normally allowed. Still, check each competition's Rules page and record the interpretation in `DECISION_LOG.md`. Winner code must be our own and releasable under the winner licence. **Review every GLM-generated file the same way you would review an external contributor's.**

---

## 8. Reporting template (end of every GLM session)

```json
{
  "task_id": "GGA-2.1",
  "agent": "algorithm-engineer",
  "model": "nvidia/<GLM id>",
  "status": "PROMOTE | KILL | REVISE | BLOCKED",
  "gate": {"metric": "...", "threshold": "...", "observed": "...", "n": 0, "noise_floor": "..."},
  "evidence": ["<command> -> <raw output line>"],
  "files_changed": ["path", "..."],
  "tests": "pytest: N passed",
  "resource_use": {"gpu_h": 0, "api_calls": 0},
  "owner_go_needed": "none | submit | kernel | dataset",
  "next_action": "..."
}
```

Append it to the lane's `RESEARCH_LOG.md`. The commander (Nemotron) is the only role that changes `TASK_LEDGER.json` status to DONE.

---

## 9. Definition of done, per lane

| Lane | Done when |
|---|---|
| GGA | Two final picks selected by 2027-03-01, both licence-audited, frozen ≥ 7 days earlier, proxy-suite and LB evidence recorded |
| VQCC | Final pick verified with 3 salts, Q-G0 PASS on every component, selected before 2027-01-20 |
| NTL | Licence-clean picks selected by the entry/final deadline (confirm the dates; plans disagree), no assignment, no unknown-licence assets |
| Santa | Two verified picks by 2027-01-28 |
