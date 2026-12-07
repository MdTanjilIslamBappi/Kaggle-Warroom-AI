# Master Status — NTL, Santa, Quantum, GGA (2026-12-07)

**Role:** Competition Strategist, AI/ML Engineer, HPC Developer, Reviewer
**Methodology:** Validate everything, assume nothing, explicit gates for all submissions
**Supersedes:** `MASTER_STATUS_2026-12-06.md`
**Session spend:** 0 GPU-hours of new kernel time (one 8B stage-1 kernel is queued, not yet billed).

---

## 0. Decisions taken this session

| Decision | Owner input | Effect |
|---|---|---|
| NTL prize strategy | **Licence-clean only** | Pursue stronger licence-clean readers (Qwen3-8B, embeddings, encoders); no GLM "unknown-licence" GGUF assets; keep Sinkhorn, **drop hard panel assignment** |
| Panel-assignment trick | Owner "audit and validate" | Rejected as a prize lever after board + third-party evidence; documented in `reports/NTL-076_board_reality_check.md` |
| Santa | standing rule | Daily licence-clean merges only; custom search stays closed (3 zero-gain passes) |
| Quantum | standing gates | v10 at bar 1 stands; no new submission without all Q11 gates + owner go |

---

## 1. Name That LLM (NTL) — licence-clean pivot

### 1.1 The decisive finding: panel assignment is a mirage

`train.csv` is a **controlled panel**: 150 prompts × 18 models (149×18 + 1×17 = 2,699), every model
exactly once per prompt. Text-only reconstruction of those panels is near-perfect (ARI 0.984,
purity 0.986). Consequently assignment looks spectacular **on train**:

| head | plain argmax | + Hungarian (true panels) | + Hungarian (reconstructed) |
|---|---:|---:|---:|
| plain | 0.5516 | 0.7446 | — |
| centred | 0.6476 | 0.7524 | — |
| log-blend | 0.6352 | 0.7722 | **0.7593** |

**It does not transfer.** Hard LB evidence:

| ref | pipeline | LB |
|---|---|---:|
| 59450037 | own-code LoRA ensemble, `NTL_ASSIGN=1` | **0.520** |
| 57910423 | 5-fold centred + cluster assignment (prior) | 0.520 |
| 57953018 / plain 4B | no assignment | **0.527** |
| 59209049 | public 0.730 copy (licence-unsafe) | 0.729 |

Three independent teams report the same: nested CV **0.6865 → board 0.559–0.560** with plain heads,
and assignment *losing* **0.009–0.017** every time. Cause: the hidden test has **few passages per
prompt**, so there are no clean 18-panels to assign. The +0.19 OOF gain is a CV-design artifact.

### 1.2 Deployable substitutes tested — both fail

| idea | mechanism | result |
|---|---|---|
| Global content-subspace removal | project out top-k between-prompt directions from train+val, no test groups | raw 0.2233 → k=8 0.2241, k=32 0.2241, k=96 0.2200; true centring 0.2801 → **KILL** |
| Marginal balancing (Sinkhorn / prior^a) | correct predicted marginals toward the known uniform class prior | best blend 0.5731 → **0.5768** (+0.0037) → **KEEP (cheap, safe)** |

### 1.3 Best honest, licence-clean per-text ensemble

All members are group-free, so this OOF is honest:

```
lora_plain          0.5516      ngramG2   0.4664     ngramG   0.4634
emb_roberta_base    0.3567      tfidf     0.3297     deberta2 0.2808   style 0.2605

greedy: lora_plain + ngramG = 0.5731   (+Sinkhorn 0.5768)
```

That is consistent with the third-party board plain scores (~0.56). **Our real deployable per-text
level is ~0.57 OOF / ~0.52–0.55 LB**, versus a prize line of ~0.708.

### 1.4 The gap is reader strength, and the documented 0.73 fix is licence-unsafe

The public 0.73 recipe gets most of its margin from **GLM-5.3 / GLM-5.3-Flash causal-likelihood
features** (llama.cpp + 25 IQ3_XXS GGUF segments) plus 5 LoRA backbones, Qwen3-Embedding-8B, a 27B
adapter and encoders. Its own README marks it **"LB copy, not a prize candidate"**; the GGUF segment
datasets are licence **"unknown"** and one mirror set was withdrawn. Not used.

### 1.5 8B licence-clean reader — relaunched after two silent bugs were fixed

Prior evidence (NTL-072 log) that an 8B **can** run on a single T4 if truncated:
`Qwen3-8B-Base`, first **24/36** layers, manual LoRA r16, peak **12.49 GiB**, fold-0 plain
**0.5722** vs 4B **0.5333 (+0.039)**. The `NvidiaRtxPro6000` request silently fell back to a T4 in
every probe, so T4 truncation is the real route.

Two latent bugs found and fixed **before** spending GPU:

1. **Load OOM** — `from_pretrained(...).to(cuda)` reads all 36 layers (16 GB) and OOMs a 14.56 GiB
   T4 *before* truncation. Fixed by truncating the **config** (`num_hidden_layers`, slice
   `layer_types`) before loading, so only the kept layers' weights are read.
2. **Checkpoint key collision** — the saver wrote `lora.{name}.A/B` with no layer index, so every
   layer overwrote one key and `s1.pt` held only the last layer's LoRA (broadcast to all layers on
   load), silently crippling stage-2. Fixed to `lora.{i}.{name}.A/B`.

**Kernel status**

| kernel | purpose | status |
|---|---|---|
| `tanjil360/ntl076-gpu-8b-s1` | 8B-24L stage-1 on 40k pool, `s1_budget 25800`, fallback 24→20→16 layers | **QUEUED** (T4) |
| `tanjil360/ntl076-gpu-8b-folds` | 5-fold stage-2 from `s1.pt`, OOF + test, in-kernel char-ngram blend, Sinkhorn, `submission.parquet` | built + compiled, **not pushed** (waits on stage-1) |

**Acceptance gate:** 8B plain 5-fold OOF **> 0.58** (beats 4B 0.5516 by > 0.03). If it fails, the
licence-clean ceiling is ~0.60 and **NTL is not prize-viable**; reallocate budget to Santa/Quantum/GGA.
No submission without owner go.

### 1.6 Open NTL items

- Submission **59472723** (5-fold 4B blend + assignment) is `COMPLETE` with a **blank public score**
  ~40 h after submit — stuck in Kaggle's scoring rerun queue, not a code failure. Treat as unmeasured.
- `ntl076-gpu-8b-s1` must be log-verified (`loaded truncated fp16 base`, `saved stage 1`,
  `s1.pt True`, no OOM) before the folds kernel is pushed.
- Remaining licence-clean ideas: Qwen3-Embedding frozen features on the 40k pool; DeBERTa-v3-large /
  ModernBERT fine-tunes. Each must add ≥ +0.01 to the plain blend to earn more GPU.

---

## 2. Santa 2026 — deep local optimum, merges only

| Item | Value |
|---|---|
| Current submitted best | **125,065** (ref 59484024, `s013_pub13_union.csv`, 2026-12-07) |
| Prior | 125,068 (s012) → 125,072 (s011) |
| Board leader | ~122.6k |
| Gap | ≈ 2,480 instructions (~2.0 %) |
| Submissions/day | 100 |
| Deadline | Entry Jan 21, Final Jan 28, 2027 |

- s013 = s012 + eldlabl0 + farshidamira sources; 2 puzzles improved; `validate` + `referee` +
  `elf_verify` all pass (48 registers, positive ints, strict subtraction, exact division).
- Extended CP-SAT over 50 priority puzzles: **total gain 0** across the batch.
- 14/14 custom search methods remain KILLED; LLM operators (SANTA-022/023) returned 0 shorter from
  3 models.
- **Policy:** daily licence-clean pool merges only (cheap, certain, 1–7 instructions/merge). No new
  heavy search without a fundamentally new method. Submit only with owner go.

---

## 3. Quantum / VQCC — v10 stands at bar 1

| Item | Value |
|---|---|
| Eligible best | **v10, GM 32.00282** (ref 59352423) — meets bar 1 |
| Independent check | Rithvik 37q invsqrt (`d2148a7c`) verified by the official verifier |
| Q11 requirement | all 11 gates + official 3-salt verification + generator/provenance eligibility |
| Open threads | B1 36q invsqrt pre-reg (`VQCC-20261206-001`); B2 chem copy-drop pre-reg (`…002`) |

No new submission this session. Any further attempt must clear all Q11 gates and owner go.

---

## 4. Generalist Gaming Agent (GGA)

| Item | Value |
|---|---|
| Best | **0.353** (ref 59210036) |
| Leader | 0.588 |
| Known caveat | local hold-out does **not** predict the board |

Not touched this session; no submission. Any new run needs a board-predictive validation story
before spending quota.

---

## 5. Resources

| Resource | Used | Remaining | Total | Refresh |
|---|---:|---:|---:|---|
| GPU | 5.71 h | **39.29 h** | 45.00 h | 2026-12-12 |
| TPU | 0.08 h | 19.92 h | 20.00 h | 2026-12-12 |

Capacity (queue slots), not quota, is the binding constraint. "Maximum batch GPU session count of 2"
gates new pushes while the 8B stage-1 kernel holds a slot.

---

## 6. Submission ledger (latest)

| ref | comp | pipeline | score | note |
|---|---|---|---:|---|
| 59484024 | Santa | s013 pub13 union 125065 | 125065 | confirmed |
| 59472723 | NTL | 4B blend + Hungarian assignment | — | COMPLETE, unscored |
| 59450037 | NTL | own 5-fold + assignment | 0.520 | assignment negative |
| 59209049 | NTL | public 0.730 copy | 0.729 | **not prize-eligible** |
| 59352423 | Quantum | v10 | GM 32.00282 | meets bar 1 |
| 59210036 | GGA | best agent | 0.353 | leader 0.588 |

---

## 7. Next actions (ordered)

1. **NTL:** wait for `ntl076-gpu-8b-s1`; verify log against the gate; only then push the folds kernel.
   If 8B OOF ≤ 0.58, stop NTL GPU spend and record the ceiling.
2. **NTL:** keep Sinkhorn in the inference path; **no hard assignment** in any future submission.
3. **NTL:** record submission 59472723 when (if) its score appears.
4. **Santa:** next daily licence-clean merge only if the public frontier moves; submit with go.
5. **Quantum:** leave v10 at bar 1; B1/B2 only if a genuinely viable design appears.
6. **GGA:** deprioritised until a board-predictive validation exists.

---

## 8. Files created / updated this session

| File | Purpose |
|---|---|
| `kaggle/name-that-llm/reports/NTL-076_board_reality_check.md` | Full board-reality audit, substitute probes, licence-clean ensemble, 8B relaunch |
| `kaggle/reports/EXPERIMENT_REGISTER.csv` | Appended NTL-20261207 rows (board reality, nuisance projection, Sinkhorn, 8B fixes/launch, unscored submission note) |
| `/tmp/opencode/ntl8b_s1/ntl076-gpu-8b-s1.py` + metadata | 8B-24L stage-1 kernel (queued) |
| `/tmp/opencode/ntl8b_folds/ntl076-gpu-8b-folds.py` + metadata | 8B 5-fold + submission kernel (ready) |
| `/tmp/opencode/ntl_nuisance_fast.py`, `ntl_ensemble_sinkhorn.py` | CPU probes behind the KILL/KEEP decisions |
