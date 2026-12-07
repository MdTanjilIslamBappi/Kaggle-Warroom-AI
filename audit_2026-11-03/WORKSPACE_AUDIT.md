# WORKSPACE_AUDIT (read-only audit, 2026-11-03)

Scope: Phase 1 of the master directive. Nothing existing was modified, deleted, renamed or reorganised; only this `audit_2026-11-03/` folder was created. Labels used: **[V]** verified today by reading files, Git or the Kaggle CLI; **[H]** historical claim taken from a project log and not re-verified; **[?]** unknown.

The directive covers three projects. The workspace also holds a fourth (Paper Track, `kaggle_oct`), which the owner states is already submitted; it is audited only for hygiene.

## 1. Workspace structure [V]

| Folder | What it is | Git | Notes |
|---|---|---|---|
| `kaggle/` | NTL (`name-that-llm/`) + Gemma agent (`gemma-4-developer-agent/`) + shared `reports/`, `docs/`, `archive/` | yes (last commit 2026-10-24) | `.venv`, `.venv_emb` inside |
| `kaggle_google/` | Google Verifiable Quantum Circuit Compilation | yes (last commit 2026-10-24) | 8.7 GB `artifacts/`, ~1 GB `data/` |
| `kaggle_oct/` | Paper Track (GraphFaultBench), has `CLAUDE.md` | yes (2026-10-23) | owner says submitted |
| `kaggle_oct_public/`, `kaggle_oct_release_proposal/` | staging copies of the Paper Track repo | `_public` yes (2026-10-22) | not touched |
| `kaggle-claude/`, `kaggle-mcp/` | 2026-09 tooling probes (GPU probes; DeepSeek bridge MCP) | no | `kaggle-mcp` has hard-coded `/home/buraqbee/` paths |
| `chatgpt_review.md`, `disk_compact_instructions.txt` | loose files in the workspace root | n/a | `chatgpt_review.md` written 2026-11-03 |

Competition slugs: `name-that-llm`, `gemma-4-developer-agent`, `google-verifiable-quantum-circuit-compilation`.

## 2. Instruction and status documents found

- `CLAUDE.md`: **only** `kaggle_oct/CLAUDE.md` (Paper Track). None exist for `kaggle/`, `kaggle_google/` or the NTL/Gemma projects. [V] This means there are no standing project rules in the three active projects other than what is in READMEs and the logs.
- NTL: `kaggle/name-that-llm/README.md`; shared `kaggle/reports/LAB_NOTEBOOK.md` (append-only, ~94 KB) and `kaggle/reports/EXPERIMENT_REGISTER.csv` (EXP-001..EXP-041; EXP-042/043 appear only in the lab notebook). [V]
- Gemma agent: `kaggle/gemma-4-developer-agent/README.md`, `kaggle/docs/*` (EXP033 protocol, guard analysis, launch runbook, research decision log). [V]
- Quantum: `kaggle_google/` has PLAN.md, brief.md, current-state.md, decision-log.md (D1-D36), experiment-ledger.csv, final-report.md, final-recommendation.md (interim), experiment-backlog.md, research-map.md, competitive-gap.md, licence-audit.md, submission-checklist.md, plus review files (Deepseek41.md, GLM53.md, @chatgpt.md). [V]

## 3. Git state [V]

All three active repos sit on a Windows drive (`/mnt/c`) where `core.filemode=true` makes almost every file appear modified (479 files in `kaggle_google`, 253 in `kaggle_oct`, 291 in `kaggle`). With `-c core.filemode=false` the real changes are:

- `kaggle/` (last commit 2026-10-24 `343a26d`): **modified** `gemma-4-developer-agent/README.md`, `reports/EXPERIMENT_REGISTER.csv`, `reports/LAB_NOTEBOOK.md`. **Untracked** (never committed): `gemma-4-developer-agent/agent/e4b_budgetfit_v1/`, `agent/guard_v8/`, `name-that-llm/notebooks/ntl_infer_5fold_plain/`, `notebooks/ntl_pub667_copy/`, `src/exp030_seed_noise.py`, `exp038_cluster_sim.py`, `exp039_centred_robustness.py`, `exp043_two_per_prompt.py`, `reports/exp043_two_per_prompt.json`, `artifacts/ngramD_fold*.npz`, `reports/results/g3_eval55_paired*.{md,csv}`.
  **Consequence:** every NTL/Gemma experiment since 2026-10-24 (EXP-034..043, including the two live submissions) has no Git commit. The register records "unknown (reconstructed)" for several git revisions. This breaks the directive's rule that every experiment cites a commit or exact source version.
- `kaggle_google/` (last commit 2026-10-24 `a87b51a`, E14): untracked `artifacts/E12/`, `E13/`, `E14/`, `@chatgpt.md`, `google-gemini.md`, and (from one status listing, boundary not separately confirmed) `submission/final/`, `submission/working/`, `graphfaultbench_release_staging/`. [V for the list, [?] for which repo owns the last three]. The E12-E14 circuit artifacts that produced the 3.269 score are not committed.
- `kaggle_oct/`: no real uncommitted changes beyond file-mode noise. [V]

## 4. Current best-known submission per competition

| Competition | Best-known (and evidence) |
|---|---|
| NTL | Public LB **0.592** (unmodified public fork `nishantdahal/two-stage-lora-on-the-public-pool`, ref 57465017). [H: score from the 2026-10-21 log; not re-read today] Pending: ref 57955024 (copy of public 0.667 notebook). |
| Gemma agent | Public LB **0.06** (ref 57501108). [H: from README; not re-read today; the 0.05/0.03 submissions are older] Pending: ref 57953904 (EXP-041). |
| Quantum | Public score **3.26938** (ref 57590926, v5 = dqi c13r1). [V: read from Kaggle CLI today] |

## 5. Pending experiments and submissions [V today]

- NTL ref 57955024: PENDING (submitted 2026-11-03 17:05 UTC; hidden-test rerun ~8 h).
- Gemma ref 57953904 (EXP-041): PENDING (submitted ~16:00 UTC; ~12 h cap on the run).
- Quantum: no pending submission.
- A session cron job (2b126d8f) polls NTL and Gemma every ~2 h; it dies when this session ends. [V]
- NTL submissions left today: 3. Gemma: 1/day with 1 pending.

## 6. Record gaps, contradictions and undocumented assumptions

1. **EXP-033 contradiction** [V]. The register row says "PREPARED not launched". The lab notebook says the baseline arm launched 2026-10-24 09:34 UTC, and both arms' outputs and a paired report exist (`reports/results/g3_eval55_paired.md`): baseline 9/51 = 0.176, guard 7/51 = 0.137, McNemar p = 0.6875, extra empty patches +6 for the guard arm, decision "INCONCLUSIVE". The register was never updated. The owner and I had also discussed it as not worth running; that was stale.
2. **EXP-036 is "unrecoverable"** (register row says "missing"). [V] Not to be reconstructed.
3. EXP-034, 035, 037 were reconstructed after the fact; their git revisions are "unknown". [V]
4. **Local vs public offset unexplained** [V/?]: the E4B baseline solved 9/51 locally (0.176) but scored 0.05-0.06 on the public board. The task sets and budgets differ (local: 51 tasks, 8-minute-class settings; public: ~58 tasks), but the size of the offset is unexplained. [?]
5. EXP-043 (new, 2026-11-03) is in the lab notebook and a JSON file but not yet in the register. [V]
6. Quantum: E4's optimiser run has no saved driver script (E4 is reproducible only from stored optimiser output) [H from D34]. E6-E14 have had no independent review [H, `final-report.md`]. Reviews exist only for v1/v2.
7. Quantum E9 conclusions come from a proxy (cost model matches c11L exactly [H]); `brot` 10 has not been built.
8. NTL licences: pool dataset licence review not done [H/V: README TODO, `POOL_LICENSES.md` exists but its conclusion was not re-read today]. The pending 0.667 copy uses ~16 datasets, 8 kernel outputs and 8 model sources whose licences were not individually checked. [V: metadata]
9. NTL "2 passages per prompt" is documented as an inferred hypothesis in some places, and treated as a gate in others (the brief says group-aware changes will be judged at m=2). Per the directive it should be a hypothesis only. [V]
10. Memory/notes risk: `MEMORY.md` entries (ntl-direction, gemma-agent-state) say EXP-033 is not worth running; stale relative to item 1. [V]

## 7. Large files, duplicates and GPU dependencies [V]

- `kaggle_google/artifacts` 8.7 GB, `kaggle_google/data` 995 MB; `kaggle/archive` 2.6 GB (includes `london_backup_2026-10-22`); `kaggle/name-that-llm/data` 276 MB (includes the competition zip, which must not be redistributed); `kaggle/name-that-llm/artifacts` 129 MB. Disk: 248 GB free of 477 GB. No space emergency.
- Likely duplication: `kaggle_oct`, `kaggle_oct_public`, `kaggle_oct_release_proposal` (three copies of one repo); two virtual envs inside `kaggle/`. Not cleaned (rule: no deletion).
- Unnecessary GPU dependence: the NTL pending run needs ~8 h of T4 time (9 h limit); a failing run wastes quota. The Gemma agent runs on Kaggle's L4x4 (2x quota burn). [H]

## 8. Reproducibility check (what could and could not be verified today)

| Project | Verified | Not verified |
|---|---|---|
| NTL | Source files exist for EXP-040 and EXP-043; EXP-043 re-ran today on saved features and matched the logged table. | EXP-020..039 end-to-end rebuild; the pool (`data/pool*.parquet`) rebuild from `src/pool.py` and the 14 raw datasets (raw data is not in the repo); Kaggle kernels' code beyond local copies. |
| Gemma | Zip validator passes for EXP-041's package; paired report file exists. | The 31B/12B behaviour; whether local task sets map to the public ~58 tasks. |
| Quantum | Score for v5 read from Kaggle. | Any circuit build or verifier run (none executed today, by design); E12-E14 not in Git. |

## 9. Items needing owner decision (none acted on)

Commit the uncommitted work (a local Git commit, not an external action); update the register for EXP-033/042/043; Kaggle quota remaining is unknown [?]; Paper Track card identity unresolved (outside the three projects).

## 10. Update after task A (2026-11-03, owner chose A)
- Register: EXP-033a (amendment), EXP-042, EXP-043 appended; no existing row edited. EXP-040/041 rows still have fewer than 9 fields (left as is).
- Local Git commits, not pushed: `kaggle` 2bbe359 (+ a follow-up commit recording hashes); `kaggle_google` b66895f. Risk R1 and R2 in RESOURCE_RISK_REGISTER are now mitigated for the covered files. Still open: `kaggle_google/artifacts/E14/rebuild2/zip2.zip` untracked by choice; circuit `.kmb`/`.npz` files stay gitignored (hashes only in logs); file-mode noise (R13) unchanged.
- Memory notes about EXP-033 are still stale (R14); not changed in this task.
