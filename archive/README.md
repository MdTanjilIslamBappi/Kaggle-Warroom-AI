# Archive: inactive projects and superseded documents

**Archived:** 2026-12-11 (housekeeping commit on branch `claude/elegant-carson-jw8i4y`)
**Rule:** Nothing here is current. Agents must not load these files unless a task explicitly asks for history (see `OPENCODE_GLM53_FLASH_INSTRUCTIONS.md` §3.1).
**Current sources of truth:** `AGENTS.md`, `ACTION_PLAN_2026-12-11.md`, the newest `MASTER_STATUS_*.md`, `OPENCODE_GLM53_FLASH_INSTRUCTIONS.md`.

## Layout

| Path | Contents | Why archived |
|---|---|---|
| `plans-and-reviews/` | ChatGPT, GLM-5.3 and Nemotron reviews; Top-1/Topper playbooks; operating system (11-03); review packet (11-13); project review (11-18); `MASTER_STATUS_2026-12-06`; `WARROOM_FOCUS_PLAN` (12-08); `IMPLEMENTATION_PLAN` (complete); `audit_2026-11-03/`; `STATUS_2026-11-12` | Superseded by `ACTION_PLAN_2026-12-11.md`. They contradict each other and would confuse agents. |
| `projects/gemma4-paper-graphfaultbench/` | Gemma 4 Paper Track (GraphFaultBench) release proposal, previously `kaggle_oct_release_proposal/` | Competition closed: submitted, final picks 2026-12-02 |
| `projects/connectx/` | ConnectX master strategy | No active work or evidence |
| `projects/kaggle-mcp-deepseek-bridge/` | DeepSeek bridge MCP experiment, previously `kaggle-mcp/` | Hard-coded workstation paths, not portable, not part of any submission. Backup copies (`server.py.*`, `*.backup-*`) were removed; they remain in git history. |
| `projects/kaggle-claude-probes/` | GPU/model probe scripts (2026-09-25), previously `kaggle-claude/` | One-off probes, no recorded results |
| `logs/jobs.tsv` | Parameter-sweep job log (`--cap/--T/--rb/--deep`), previously at the root | Orphaned log of unclear origin. Kept for reference. |

## Removed from the tree (still recoverable from git history)

| Item | Reason |
|---|---|
| `improved.jsonl` | Empty file |
| `disk_compact_instructions.txt` | Personal WSL maintenance note, not project content |
| `setup_cloud_ubuntu_us_access.sh` | Personal host-access script naming a private tailnet host. It does not belong in a shared repo. |
| All tracked `__pycache__/*.pyc` | Build artefacts, already covered by `.gitignore` |
| Gitlink `kaggle_oct` → `7fe6ca3319e133c3b9232ba64032eec713920df2` | Closed Paper Track repo. There was no `.gitmodules`, so it could not be cloned anyway. |
| Gitlink `kaggle_oct_public` → `a8161e338b162aa4a509310b26e39f8f23164f7d` | Same |

## How to restore

```bash
# Move an archived item back to the root
git mv archive/projects/connectx/KAGGLE_CONNECTX_MASTER_STRATEGY_AND_CLAUDE_INSTRUCTIONS.md .

# Recover a deleted file from the commit before the housekeeping
git log --oneline -- setup_cloud_ubuntu_us_access.sh
git checkout <commit>^ -- setup_cloud_ubuntu_us_access.sh
```
