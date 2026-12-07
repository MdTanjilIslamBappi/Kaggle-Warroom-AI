# RESOURCE_RISK_REGISTER (2026-11-03)

Likelihood/impact are my judgement (L/M/H), not measurements. [V] verified today, [H] historical, [?] unknown.

| ID | Risk | Project | Evidence | L | I | Mitigation / owner action |
|---|---|---|---|---|---|---|
| R1 | **Experiments since 2026-10-24 have no Git commit**; register has "unknown (reconstructed)" revisions | NTL, Gemma | [V] untracked/modified list in WORKSPACE_AUDIT | H | H | Commit locally (needs OK); add commit ids to the register going forward |
| R2 | Register contradicts the logs (EXP-033 "not launched" vs completed, INCONCLUSIVE) | Gemma | [V] | H | M | Correct by append/amend per directive; do not silently replace |
| R3 | NTL pending run (~8 h on T4, 9 h cap) times out or fails; wastes weekly quota | NTL | [H] notebook says 8.3 h ATLAS budget; unknown quota [?] | M | H | Check the Kaggle log when it ends; do not start other GPU jobs meanwhile |
| R4 | Pending NTL score may not reproduce 0.667 (noise up to 0.009 per public notebooks; our account/inputs may differ) | NTL | [H] | M | M | Treat as a measurement, not a given; do not stack changes on it until repeated or explained |
| R5 | **Licence/provenance risk** in the NTL copy: ~16 datasets, 8 kernel outputs, 8 models, plus our own pool; prizes require open-source release | NTL | [V] metadata; [H] README TODO | M | H | Licence review (CPU), before any prize-relevant final pick |
| R6 | 2-per-prompt validation treated as established when it is a hypothesis (3 LB points; forum claim r = 0.91 unverified) | NTL | [V] EXP-043, brief | M | M | Label as hypothesis; test only with additional LB points |
| R7 | Gemma noise (±3 tasks) dwarfs local screens; 1 slot/day limits learning | Gemma | [H] | H | M | Pre-register repeats; avoid reading single scores as effects |
| R8 | Local/board offset unexplained (0.18 local vs 0.06 board) | Gemma | [V] local; [H] board | M | M | Investigate task-set and budget differences before trusting local screens |
| R9 | **Quantum top-5 appears out of reach** (needs ≈ 550x product gain; field moved: 2,183 teams, top-5 26.81) | Quantum | [V] leaderboard CSV today | H | H | Decide the realistic objective before spending hours (Q2) |
| R10 | Quantum v5 (best score) has not had independent review; E12-E14 untracked in Git; thin margins (E_gap 1.83%) | Quantum | [H]/[V] | M | H | Q1 review; commit artifacts; keep v1-v4 zips |
| R11 | Sampled verification vs hidden salts; Kaggle v4 came in ~0.008 below local preflight range | Quantum | [H] | M | M | Worst-salt margins; use multiple independent salts |
| R12 | E4 optimiser run has no saved driver script | Quantum | [H] D34 | L | M | Save a driver script before any dfthcsos change |
| R13 | File-mode noise on `/mnt/c` hides real changes in `git status` | all | [V] | H | L | Use `-c core.filemode=false` or set it per repo (owner decision) |
| R14 | Memory/notes stale (e.g. EXP-033) can mislead later sessions | all | [V] | M | M | Update memory after owner confirms register fixes |
| R15 | Large duplicated/unneeded data (8.7 GB artifacts, 2.6 GB archive, 3 copies of the Paper Track repo, 2 venvs) | all | [V] sizes | L | L | Not urgent (248 GB free); no deletion without owner approval |
| R16 | Session cron job (score polling) is session-only and silently disappears when the session ends | NTL, Gemma | [V] tool note | M | L | Re-check manually; do not rely on it |
| R17 | Kaggle GPU quota unknown; Gemma uses 2x burn on L4x4 | NTL, Gemma | [?] | ? | H | Owner to check quota before any launch |
| R18 | Competition-data redistribution (NTL competition zip in `data/`) and public release plans | NTL, Paper Track | [H] | L | H | No upload/publication without review |
| R19 | `kaggle-mcp` hard-coded paths and backup scripts from another machine; not part of any submission | tooling | [V] | L | L | Ignore for now |

## Resource accounting (to date)

- **External spend:** US$0 per project logs. [H]
- **GPU:** NTL pending run (Kaggle-side, ~8 h); Gemma EXP-041 (Kaggle-side, up to 12 h). Quota remaining [?]. Nothing was launched on a GPU by me today other than the NTL commit run (~10 min) approved by the owner.
- **Submissions today:** NTL 2 (EXP-040 earlier today, 57955024) → 3 left [V]; Gemma 1 (57953904).
