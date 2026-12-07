# Master Status — NTL, Quantum, Santa (2026-12-06)

> **Superseded by `MASTER_STATUS_2026-12-07.md`** (NTL licence-clean pivot, panel-assignment rejection, 8B relaunch, Santa s013). Kept for history.

**Role:** Competition Strategist, AI/ML Engineer, HPC Developer, Reviewer
**Methodology:** Validate everything, assume nothing, explicit gates for all submissions

---

## 1. Name That LLM (NTL) — BLOCKED on Kaggle Slots

### Current State
| Item | Status | Evidence |
|------|--------|----------|
| Submission 59450037 | PENDING, no score (since 16:29 UTC Dec 6) | Kaggle API (last successful poll) |
| ntl-infer-5fold | COMPLETE | Kaggle CLI |
| ntl-infer-ensemble | QUEUED GPU | Kaggle CLI |
| ntl-infer-5fold-v2 | QUEUED GPU | Kaggle CLI |
| ntl076-tpu-8b-s1 | QUEUED TPU (10+ hour historical wait) | Kaggle CLI |
| ntl076-tpu-8b-folds | BLOCKED (max 1 TPU session) | Cannot push |
| GPU quota | 5.30h / 24.70h remaining (reset Dec 12) | Kaggle CLI |
| TPU quota | 0.08h / 19.92h remaining (reset Dec 12) | Kaggle CLI |

### Leaderboard Context
| Rank | Team | Score |
|------|------|-------|
| 1 | UC Berkeley | 0.827 |
| 10 | Team Green Button | 0.802 |
| Prize line | ~0.708+ | |

**Current best own-code LB:** 0.592 | **Gap to prize line:** ~0.12 BA

### NTL Submission Gates (Reviewer Validated)

| Gate | Criterion | Threshold | Status |
|------|-----------|-----------|--------|
| N1 | All predictions in permitted 18-class label set | ✅ | Verified |
| N2 | Prediction count matches test rows (3) | ✅ | Verified |
| N3 | Output named submission.parquet | ✅ | Kernel writes it |
| N4 | Offline (no internet during scoring) | ✅ | enable_internet: false |
| N5 | Runtime within 9-hour limit | ✅ | ~72s for 3 rows |
| N6 | Owner go for submission | ⏳ | Required per standing rules §4 |
| N7 | Score beats own-code best (0.592) | Target >0.592 | PENDING |
| N8 | Score beats incumbent copy (0.684) | Target >0.684 | Stretch |

### Next Actions (all need Kaggle slots)
1. Wait for submission 59450037 score
2. Wait for ntl-infer-ensemble QUEUED GPU → download → submit if better
3. Wait for ntl-infer-5fold-v2 QUEUED GPU → download → submit if better
4. Wait for ntl076-tpu-8b-s1 QUEUED TPU → COMPLETE → push folds kernel
5. Download 8B OOF → add to ensemble → submit → iterate toward 0.708+

### Local Artifacts Ready
- `/tmp/opencode/ensemble_config.json` (centred + ngramG2C0.2, BA 0.6602)
- `/tmp/opencode/ntl_infer_8b_kernel/run_infer_8b.py` (8B TPU inference, ready to push)
- `/mnt/c/Projects/Kaggle/kaggle/name-that-llm/src/combine_ensemble.py` (final ensemble script)

---

## 2. Quantum (VQCC) — PREPARED WITH REVIEWER GATES

### Current State
| Metric | Value |
|--------|-------|
| Best eligible GM | 28.716 (ref 59209466, submitted Dec 1) |
| Best non-eligible LB copy | 33.62340 (ref 59307284, submitted Dec 3) |
| Board #1 | 35.26648 (Entangled Team) |
| Gap to #1 | x1.0489 on GM |

### Q11 Prize Plan — Track A (Eligibility) Status

| Track | Step | Status | Result |
|-------|------|--------|--------|
| A0 | Lineage audit | COMPLETE | No jday96314 lineage in eligible components |
| A1 | invsqrt census | GATE FAIL | 37q is closest public build; need own redesign below 36q |
| A1P | Rithvik 37q rebuild | GATE PASS | Ratio 34.07, built, NOT submitted |
| A2 | chemistry loader builder | KILLED | Hash mismatch (numpy/scipy pins) |
| A2P | Rithvik chem rebuild | KILLED | Same hash mismatch |
| A3 | dqi | CLOSED | syed's eligible dqi kept (jday lineage in frontier) |

### V9 Eligible Zip — CANDIDATE READY (NOT SUBMITTED)
| Component | Ratio | Source | Gate Status |
|-----------|-------|--------|-------------|
| invsqrt | 34.070 | Rithvik 37q (d2148a7c) | GATE PASS (VQCC-20261204-002) |
| dqi | 72.615 | syed paired-plain (fc2564c6) | GATE PASS (VQCC-20261201-006) |
| chem | 11.375 | syed 15 loaders | GATE PASS (VQCC-20261201-007) |
| **Eligible GM** | **30.417** | V9 zip | **CANDIDATE READY, needs owner go** |

### Reviewer Gates Created
- `/mnt/c/Projects/Kaggle/kaggle/kaggle_google/reports/Q11_SUBMISSION_GATES_2026-12-06.md` — Full gate package
- `/mnt/c/Projects/Kaggle/kaggle/kaggle_google/reports/Q11_A0_LINEAGE_AUDIT_2026-12-06.md` — A0 audit report

### Pre-Registrations Created
- `VQCC-20261206-001-B1-INVSQRT-S0_PREREG.md` — B1 step 0: static design model Q<=35 at C<=1720
- `VQCC-20261206-002-B2-CHEM-COPYDROP-S0_PREREG.md` — B2 step 0: copy drop C45->44 (BLOCKED: NPZ missing)

### Lever Values (per Q11)
| Lever | Unit | GM Points |
|-------|------|-----------|
| invsqrt qubit | 37->35 | +0.634 |
| chemistry table copy | C 45->44 | +0.071 |
| dqi qubit | 900->899 | +0.025 |

### Success Bars (Q11)
- Eligible GM >= 32 by 12-20 (current: 30.42, gap: +1.58)
- Eligible GM >= 33.7 by 01-10 (current: 30.42, gap: +3.28)
- Beat board #1 35.27 (current: 30.42, gap: +4.85)

### Next Actions
1. **Owner go to submit V9** (eligible GM 30.42, all gates PASS)
2. **Owner go to download syed3000 sources** (needed for A1 invsqrt census)
3. **Run B1 step 0** (static design model, CPU, ~2 days, no owner go needed)
4. **Run B2 step 0** (BLOCKED: NPZ file missing, must regenerate)

---

## 3. Santa 2026 — ALL SEARCH METHODS EXHAUSTED

### Current State
| Item | Value |
|------|-------|
| Best score | 125,228 (ref 59313817, submitted Dec 1) |
| Board #1 | 122,651 (Smart Santa) |
| Gap to #1 | 2,577 instructions (2.1%) |
| Submissions/day | 100 |
| Deadline | Entry Jan 21, Final Jan 28, 2027 |

### All 14 Custom Search Methods — KILLED (0 instructions saved)

| Experiment | Method | Compute | Result |
|------------|--------|---------|--------|
| SANTA-003 | Value-set annealer | 8 core-h | 0 saved |
| SANTA-005 | MILP union of public pool | 1.8 core-h | 0 saved |
| SANTA-006 | Value-DAG LNS | 15.1 core-h | 0 saved |
| SANTA-007 | From-scratch constructive | 2.8 core-h | +47-54% longer |
| SANTA-008 | Window re-synthesis (WRS) | 8.05 core-h | 0 saved |
| SANTA-011 | JAX Hcub probe | CPU | 0/5 windows at/below dsize |
| SANTA-015 | Shared-value search | 4 core-h | 0 saved |
| SANTA-017 | ML ranker (Phase A/B) | 6 core-h | Phase A PASS, Phase B KILLED |
| SANTA-018 | DAgger + finish rule | 8 core-h | Gate B' KILLED (0/48) |
| SANTA-019 | Committee rankers | CPU | A0/A1 KILLED |
| SANTA-021 | R1 fresh-basin polish | 10 core-h | KILLED (median 1.418x) |
| SANTA-022 R1/R2 | LLM operators | $0.16 credit | 0 saved each round |
| SANTA-023 | LLM concrete evidence | $0.17 credit | **0 shorter from 3 models** |

### Kaggle AI Credit Usage
SANTA-022 and SANTA-023 used Kaggle Benchmarks AI credit (~$0.25 total). Owner go was given. All returned 0 improvements.

### Recommendation
Santa is at a deep local optimum. Continue daily licence-clean merges (cheap, certain, small gains ~1-7 instructions per merge). Do not invest significant compute in custom search without a fundamentally new method.

---

## 4. Cross-Project Summary

| Project | Status | Next Key Action | Owner Go Needed? |
|---------|--------|-----------------|-----------------|
| NTL | Blocked on Kaggle | Wait for submission score + kernel completion | Yes (for submission) |
| Quantum | Prepared with gates | Submit V9 (GM 30.42), then B1/B2 work | Yes (for submission + syed download) |
| Santa | Exhausted | Daily licence-clean merge only | Yes (per submission) |

### Immediate Priorities
1. **Quantum:** Submit V9 eligible zip (GM 30.42) — owner go needed, all reviewer gates PASS
2. **NTL:** Wait for Kaggle slots — nothing local can speed this up
3. **Quantum B1:** Run static design model (CPU, ~2 days) — no owner go needed
4. **Santa:** Daily merge if public frontier improves — owner go per submission

---

## 5. Files Created This Session

| File | Purpose |
|------|---------|
| `kaggle/kaggle_google/reports/Q11_A0_LINEAGE_AUDIT_2026-12-06.md` | Quantum A0 lineage audit |
| `kaggle/kaggle_google/reports/Q11_SUBMISSION_GATES_2026-12-06.md` | Quantum reviewer gates |
| `kaggle/kaggle_google/reports/VQCC-20261206-001-B1-INVSQRT-S0_PREREG.md` | B1 step 0 pre-registration |
| `kaggle/kaggle_google/reports/VQCC-20261206-002-B2-CHEM-COPYDROP-S0_PREREG.md` | B2 step 0 pre-registration |
| `kaggle/name-that-llm/reports/NTL_NEXT_ACTIONS_2026-12-06.md` | NTL next actions package |
| `kaggle/santa-2026/reports/SANTA_STATUS_2026-12-06.md` | Santa status summary |
