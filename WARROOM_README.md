# Kaggle Warroom AI — Working Implementation

**Version:** 1.0 · **Status:** Verified working · **Date:** 2026-12-08

This document describes what actually exists and works in this repository —
verified by automated tests (146 passing) and live runtime checks.

## What this is

A reusable, multidisciplinary Kaggle competition research and engineering
agent system running on OpenCode v2.4.5 (and mirrored for Claude Code),
powered exclusively by NVIDIA's free API (Nemotron 3 Ultra).

## Canonical instructions

| File | Role |
|------|------|
| `AGENTS.md` | Single source of truth for all agent behaviour. OpenCode loads it automatically as project instructions. |
| `CLAUDE.md` | Claude Code entry point. Contains the literal `@AGENTS.md` import plus Claude-Code-specific integration notes. Never duplicates shared content. |

## Agents (10, verified)

Native OpenCode subagents in `.opencode/agents/*.md` (Markdown + V2 frontmatter):

| Agent | Mode | Role |
|-------|------|------|
| `competition-commander` | **primary** | Orchestration, delegation, final decisions, submission approval |
| `research-scientist` | subagent | Literature surveys, novel approaches, theoretical validation |
| `data-intelligence` | subagent | Dataset forensics, leakage detection, feature hypotheses |
| `ml-architect` | subagent | Architecture, CV strategy, ensembles, calibration |
| `quantum-researcher` | subagent | Quantum/hybrid advantage assessment (go/no-go) |
| `algorithm-engineer` | subagent | Custom algorithm + C++/CUDA implementation, benchmarks |
| `data-engineer` | subagent | Leakage-safe pipelines, feature stores, pipeline tests |
| `experiment-manager` | subagent | SQLite experiment tracker, resource estimates, lineage |
| `validation-auditor` | subagent | Independent validation, statistical rigour, sign-off |
| `red-team-reviewer` | subagent | Adversarial challenge (edit-denied, read-only guardrails) |

Claude Code equivalents live in `.claude/agents/*.md`.

**Live-verified behaviours:** commander is selectable as primary
(`opencode run --agent competition-commander`), specialists execute on their
configured model, and commander→specialist delegation works via the subagent
tool (research-scientist acknowledged a delegated task end-to-end).

**Model note (important):** OpenCode fails to resolve a bare
`provider/publisher/model` string (it splits on the last slash) and silently
falls back to a different model. All agent files therefore use the expanded
object form, which is verified to resolve:

```yaml
model:
  providerID: nvidia
  model: nvidia/nemotron-3-ultra-550b-a55b
```

`nemotron-3.5-bolt-e4b` may be selected per-session as a rate-limit fallback
but is NOT the configured default.

## Skills (15 × 2 platforms, verified discoverable)

Identical Markdown skills in `.opencode/skills/` and `.claude/skills/`
(OpenCode discovers both natively). Each has `name`/`description` frontmatter —
required, because skills without a description are not advertised to the model.

competition-discovery · competition-rule-audit · scientific-research ·
dataset-forensics · leakage-detection · baseline-development ·
algorithm-discovery · feature-engineering · model-optimisation ·
quantum-algorithm-research · experiment-management · statistical-validation ·
submission-validation · resource-optimisation · final-competition-audit

## Configuration (`.opencode/opencode.jsonc`)

Uses only documented V2 schema fields:

- `model`: `nvidia/nvidia/nemotron-3-ultra-550b-a55b`
- `default_agent`: `competition-commander`
- `permissions`: skills load without approval

Undocumented fields (`model_options`, `max_parallel_agents`) were removed —
they are not part of the published schema and would silently do nothing.

## Python package (`warroom/`)

| Module | Purpose |
|--------|---------|
| `experiment_tracker.py` | SQLite experiment DB: hypothesis, model, params, seed, validation method, metric, score, runtime, memory, resource use, findings, decision; separate `best_solution` table; lineage, Pareto frontier, comparison reports |
| `competition_init.py` | CLI: `python -m warroom.competition_init <name> --path <dir>` creates isolated workspaces (9 required files + src/data/experiments/tests/submissions/reports + git init + .gitignore + .env.example) |
| `resource_monitor.py` | Free-tier budgets, pre-execution cost estimates with go/no-go, exhaustion protocol (fail-stop + report) |
| `validation.py` | Submission format validation, prediction sanity, reproducibility, environment pinning, fail-closed git secret checks, rule-compliance audit; pre-submission audit includes a runtime secret scan |
| `leakage.py` | Executable leakage checks with quantified statistics: single-feature AUC, target correlation screening, adversarial train/test shift, group overlap, composite audit |
| `secrets_scan.py` | Runtime credential scanner (CLI: `python -m warroom.secrets_scan <dir>`); detects real key shapes and dangerous filenames; previews are redacted; fails toward detection |
| `utils.py` | Git/environment/data hashing for reproducibility |

Workspaces are fully isolated per competition — datasets, experiment DBs, and
results are never shared between competitions.

## Tests (182 passing, zero warnings)

`python3 -m pytest tests/ -q`

| File | Covers |
|------|--------|
| `test_agents.py` | Agent discovery (both platforms), modes, Ultra model selection, permission topology, required content sections |
| `test_agents_skills.py` | Config validity, agent/skill counts, shared instruction sections, package imports |
| `test_skills.py` | Skill discovery, frontmatter validity, kebab-case IDs, cross-platform parity |
| `test_experiment_tracker.py` | SQLite CRUD, best-solution promotion, lineage, comparison reports |
| `test_competition_init.py` | Workspace generation, isolation, file sets |
| `test_resource_policy.py` | Free-tier exhaustion hard-stop + report, pre-execution go/no-go estimates, commander-approval threshold, rule-compliance audit |
| `test_leakage.py` | Adversarial: planted target leaks, distribution shift, and group overlap are all caught; clean data passes |
| `test_secrets_scan.py` | Runtime scanner catches real key shapes, redacts previews, allows placeholders/.example files |
| `test_submission_validation.py` | Format mismatch/NaN/Inf rejection, prediction sanity, env pinning, reproducibility |
| `test_secret_protection.py` | .gitignore coverage, staged-secret detection (fail-closed), tracked-file scans, hardcoded-credential scans |

Two validator bugs were found and fixed during testing: staged
`credentials.json`/`kaggle.json` were not flagged by filename, and YAML keys
(`dependencies:`) were counted as unpinned packages. Git-hygiene checks now
fail closed when git is unavailable.

An independent red-team review (`reports/RED_TEAM_REVIEW_WARROOM_V1.md`)
challenged all claims; its actionable findings were closed with
`tests/test_resource_policy.py`, `warroom/leakage.py` + `tests/test_leakage.py`,
and `warroom/secrets_scan.py` + `tests/test_secrets_scan.py`.

## Resource & integrity policy (enforced)

- NVIDIA free API only — never purchase credits, never switch to paid endpoints.
- Estimate before execute (`ResourceMonitor.estimate_experiment_cost`); expenses
  above threshold require commander approval.
- If free access is exhausted: stop API-dependent execution and report.
- No test-label access, no unauthorised external data, no submission
  manipulation. All results reproducible (seed + code/data/env hashes) and
  honestly reported.
- Secrets never committed: `.kaggle/`, `.env*`, key files are git-ignored
  (verified by test against the real repo state).

## Starting a competition

```bash
PYTHONPATH=/mnt/c/Projects/Kaggle python3 -m warroom.competition_init <name> \
  --path ./competitions --metric <metric>
cd competitions/<name>_<timestamp>
cp .env.example .env   # add keys locally, never commit
# then, in OpenCode: the competition-commander is the default primary agent
```

## Known limitations

- **Commander single point of failure (red-team finding):** the pipeline
  centres on `competition-commander` as primary. Mitigation: OpenCode's
  built-in `build`/`plan` primary agents always remain selectable
  (`opencode run --agent build`), and any specialist's work products live in
  workspace files, so a failed session loses context but not results.
- `request` per-agent overlays (temperature etc.) are parsed but not yet sent
  by the V2 session runner (documented OpenCode limitation) — unused here.
- Concurrent sessions editing the same agent files can race; the intended
  state is: Ultra models, commander primary, documented config fields only.
  `WARROOM_README.md` and `tests/` define that state so drift is detectable.
