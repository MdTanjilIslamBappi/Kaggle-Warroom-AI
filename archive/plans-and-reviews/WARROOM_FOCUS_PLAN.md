# WARROOM FOCUS PLAN: NTL + GGA + QUANTUM

**Date:** 2026-12-08  
**Chief Research Director:** competition-commander  
**Scope:** Coordinated multi-agent execution on three active competitions

---

## COMPETITION SNAPSHOTS

| Competition | Type | Deadline | Prize | Current | Target | Status |
|-------------|------|----------|-------|---------|--------|--------|
| **NTL (Name That LLM)** | Code | 2027-01-13 | $50k (10×$5k) | 0.592 (fork) / 0.520 (own) | 0.708+ (prize) | **ACTIVE** - 8B reader launched, licence-clean pivot |
| **GGA (Generalist Gaming Agent)** | Code | 2027-03-01 | $50k (5 prizes) | 0.353 (rank 223) | 0.65+ | **ACTIVE** - Milestones through Feb 2027 |
| **QUANTUM ADVANTAGE** | Research | N/A | Portfolio | Assessment phase | Validated GO/NO-GO | **STANDBY** - Available for both above |

---

## RESOURCE ALLOCATION (Weekly Caps)

| Resource | Weekly Cap | NTL Allocation | GGA Allocation | Quantum Allocation |
|----------|------------|----------------|----------------|-------------------|
| Kaggle GPU (30h) | 30h | 15h (50%) | 10h (33%) | 5h (17%) |
| Kaggle TPU (20h) | 20h | 0h | 10h (50%) | 10h (50%) |
| NVIDIA API | Free | 30% | 30% | 40% |
| Local GPU | Unlimited | Primary (8B training) | Secondary | Quantum sim |
| AI Credits ($10) | $10 | $3 | $3 | $4 |

---

## NTL — LICENCE-CLEAN 8B READER (PRIORITY 1)

### Current Gate (from MASTER_STATUS_2026-12-07)
> **Gate: 8B plain 5-fold OOF > 0.58; if fail, licence-clean NTL is not prize-viable.**

### Active Workstream
- **Kernel:** `ntl076-gpu-8b-s1` (Qwen3-8B-Base, first 24/36 layers, pool stage-1) — RUNNING
- **Next:** `ntl076-gpu-8b-folds` (stage-2, 5-fold) — BUILT, UNPUSHED
- **Fixed Bugs:** (1) Truncate config before `from_pretrained` (OOM prevention), (2) Layer-indexed LoRA checkpoint keys

### TASK_LEDGER Entries (NTL Workspace)
| Task ID | Title | Assignee | Status | Dependencies |
|---------|-------|----------|--------|--------------|
| NTL-T001 | 8B Stage-1 pretraining completion & checkpoint validation | Algorithm Director | IN_PROGRESS | — |
| NTL-T002 | 8B Stage-2 5-fold training (plain head only) | ML Engineering Director | PENDING | NTL-T001 |
| NTL-T003 | 5-fold OOF evaluation: plain bacc vs 0.58 gate | Validation Director | PENDING | NTL-T002 |
| NTL-T004 | If gate PASS: licence-clean ensemble (plain + ngramG + Sinkhorn) | ML Engineering Director | PENDING | NTL-T003 |
| NTL-T005 | Submission packaging & validation (no assignment tricks) | Systems Engineering Director | PENDING | NTL-T004 |

### Agent Assignments
- **Chief Research Director:** Resource approval, gate decisions, submission authorization
- **Algorithm Director:** 8B LoRA implementation (manual, no peft), bug fixes, kernel execution
- **ML Engineering Director:** Architecture (24 layers, DEPTHS=[2,4,6,8,12,16,20,24]), ensemble design
- **Validation Director:** 5-fold OOF protocol, paired bootstrap CI, gate enforcement (>0.58)
- **Systems Engineering Director:** Pipeline (offline notebook, ≤9h, internet off), submission.parquet validation
- **Adversarial Review Director:** Stress-test plain head (seed sensitivity, per-class recall, `glm-5.3` weak spot)

---

## GGA — GENERALIST GAMING AGENT (PRIORITY 2)

### Milestones (from README 2026-12-07)
| Milestone | Target | Date | Status |
|-----------|--------|------|--------|
| 0.42 | 0.388 base + GGA-015 tactics | 2026-12-10 | **IMMINENT** |
| 0.50 | Per-genre controllers | 2026-12-31 | PLANNED |
| 0.60 | Integration + hold-out eval | 2027-01-31 | PLANNED |
| 0.65+ | Freeze | 2027-02-20 | PLANNED |

### TASK_LEDGER Entries (GGA Workspace)
| Task ID | Title | Assignee | Status | Dependencies |
|---------|-------|----------|--------|--------------|
| GGA-T001 | Kaggle GPU eval kernel (Qwen3.8 + dfranzen stack) | Systems Engineering Director | PENDING | — |
| GGA-T002 | Start-screen solver (reflex layer) | Algorithm Director | PENDING | — |
| GGA-T003 | Input-family probe (keys/click/drag by screen change) | Algorithm Director | PENDING | GGA-T002 |
| GGA-T004 | HUD score reader → coach signal | ML Engineering Director | PENDING | GGA-T003 |
| GGA-T005 | Per-genre controllers (5 genres) | Algorithm Director | PENDING | GGA-T004 |
| GGA-T006 | Game-over restart + best-run tracking | Systems Engineering Director | PENDING | GGA-T005 |
| GGA-T007 | Integration test on 16 hold-out games | Validation Director | PENDING | GGA-T006 |

### Agent Assignments
- **Chief Research Director:** Milestone tracking, GPU quota checks, submission authorization
- **Algorithm Director:** Reflex/heuristic layers, input-family classification, per-genre controllers
- **ML Engineering Director:** HUD score reading (CV/OCR), coach/actor architecture, decision model
- **Systems Engineering Director:** Kaggle eval kernel, agent.py packaging, GPU runtime (≤9h), headless testing
- **Validation Director:** Hold-out evaluation protocol (16 private games), run-to-run variance tracking
- **Adversarial Review Director:** Stress-test on sample games (public board inflation check)

---

## QUANTUM ADVANTAGE ASSESSMENT (PRIORITY 3 - SUPPORTING)

### NTL Quantum Opportunities
| Problem | Quantum Formulation | Assessment Status |
|---------|---------------------|-------------------|
| 18-class classification | Quantum kernel / VQC | NOT ASSESSED |
| Prompt-group clustering | QUBO / QAOA | NOT ASSESSED |
| Ensemble weight optimisation | QAOA / VQE | NOT ASSESSED |

### GGA Quantum Opportunities
| Problem | Quantum Formulation | Assessment Status |
|---------|---------------------|-------------------|
| Action selection (11 tools) | Variational quantum classifier | NOT ASSESSED |
| Per-genre controller optimisation | QAOA (discrete action space) | NOT ASSESSED |

### TASK_LEDGER Entries (Quantum Workspace)
| Task ID | Title | Assignee | Status | Dependencies |
|---------|-------|----------|--------|--------------|
| QNT-T001 | NTL: Map 18-class classification to VQC + classical baseline | Quantum Assessment Specialist | PENDING | NTL-T003 (8B gate) |
| QNT-T002 | NTL: QUBO formulation for prompt-group clustering | Quantum Assessment Specialist | PENDING | NTL-T003 |
| QNT-T003 | GGA: Map action selection to VQC + classical baseline | Quantum Assessment Specialist | PENDING | GGA-T004 |
| QNT-T004 | Honest negative assessments where no advantage | Quantum Assessment Specialist | PENDING | QNT-T001/003 |

### Agent Assignments
- **Quantum Assessment Specialist:** Problem mapping, classical baseline FIRST, GO/NO-GO with evidence
- **Algorithm Director:** Implements quantum circuits ONLY after GO decision + commander approval
- **Validation Director:** Classical simulation validation, resource accounting vs classical baseline
- **Chief Research Director:** Resource approval for quantum work (only if classical pipeline at gate)

---

## COORDINATION PROTOCOL

### Daily Standup (Each Competition Workspace)
**Time:** Start of session  
**Format:** Each agent updates RESEARCH_LOG.md with standard template:
```
## Task Report: [TASK_ID]
**Task Assigned:** [description]
**Research Performed:** [what was done]
**Sources Consulted:** [papers, kernels, docs]
**Hypothesis Developed:** [testable statement]
**Evidence Collected:** [metrics, logs, derivations]
**Implementation Completed:** [code paths, configs]
**Benchmark Results:** [metrics with uncertainty]
**Limitations:** [assumptions, scope, weaknesses]
**Confidence Level:** [High/Medium/Low]
**Recommended Next Action:** [specific, actionable]
```

### Weekly Resource Review
**Chief Research Director** reviews:
- Kaggle GPU hours used vs allocated
- NVIDIA API tokens consumed
- TPU hours (GGA)
- Gate status (NTL 8B >0.58, GGA 0.42 milestone)

### Cross-Examination Gates (Mission 4)
| Gate | Proposal | Investigator | Red-Team | Validation | Decision |
|------|----------|--------------|----------|------------|----------|
| NTL 8B Architecture | Algorithm Director | ML Engineering Director | Adversarial Review | Validation Director | Chief Research Director |
| NTL Ensemble Design | ML Engineering Director | Algorithm Director | Adversarial Review | Validation Director | Chief Research Director |
| GGA Eval Kernel | Systems Engineering Director | Validation Director | Adversarial Review | ML Engineering Director | Chief Research Director |
| GGA Per-Genre Controllers | Algorithm Director | ML Engineering Director | Adversarial Review | Validation Director | Chief Research Director |
| Quantum GO/NO-GO | Quantum Assessment | Algorithm Director | Adversarial Review | Validation Director | Chief Research Director |

---

## DELIVERABLES BY DEADLINE

### NTL — By 2026-12-15 (8B Gate)
- [ ] `ntl076-gpu-8b-s1` COMPLETE (stage-1 checkpoint saved, no TRUNCATED)
- [ ] `ntl076-gpu-8b-folds` launched (5-fold stage-2, plain head)
- [ ] 5-fold OOF bacc computed with paired bootstrap CI
- [ ] Gate decision: PASS (>0.58) / FAIL (≤0.58)

### NTL — By 2027-01-06 (Submission Deadline)
- [ ] Licence-clean ensemble packaged (plain + ngramG + Sinkhorn)
- [ ] Offline notebook validated (≤9h, internet off)
- [ ] Submission authorized by Chief Research Director

### GGA — By 2026-12-10 (Milestone 1: 0.42)
- [ ] Kaggle eval kernel running (Qwen3.8 + dfranzen stack)
- [ ] Start-screen solver functional
- [ ] Score ≥ 0.42 on public board (16 games incl. samples)

### GGA — By 2026-12-31 (Milestone 2: 0.50)
- [ ] Input-family probe complete
- [ ] HUD score reader → coach
- [ ] At least 3 per-genre controllers functional

### Quantum — By 2026-12-31
- [ ] NTL classification → VQC assessment complete
- [ ] GGA action selection → VQC assessment complete
- [ ] Honest GO/NO-GO reports with classical baselines

---

## ESCALATION PATHS

| Issue | Escalation To | Response Time |
|-------|---------------|---------------|
| Resource overrun (>10% budget) | Chief Research Director | Immediate |
| Gate failure (NTL 8B ≤0.58) | Chief Research Director | Same session |
| Critical vulnerability (red-team) | Chief Research Director | Immediate |
| Kernel failure (Kaggle) | Algorithm Director → Chief Research Director | Before relaunch |
| Submission authorisation | Chief Research Director | Explicit go/no-go |

---

## FILES TO CREATE IN EACH WORKSPACE

### NTL Workspace (`competitions/name-that-llm/`)
```
TASK_LEDGER.json (pre-populated with NTL-T001..T005)
RESEARCH_LOG.md (daily standups)
DECISION_LOG.md (gate decisions, resource approvals)
RULE_AUDIT.md (code competition rules, 9h limit, internet off)
DATA_AUDIT.md (train/test schema, 18 classes, prompt groups)
ARCHITECTURE.md (8B: 24 layers, DEPTHS, LoRA r16/alpha32)
EXPERIMENT_LOG.md (kernel runs, seeds, OOF bacc)
VALIDATION_REPORT.md (5-fold protocol, bootstrap CI)
RESOURCE_REPORT.md (GPU hours, API tokens, local compute)
RED_TEAM_REVIEW.md (seed sensitivity, per-class, glm-5.3 weak spot)
```

### GGA Workspace (`competitions/generalist-gaming-agent/`)
```
TASK_LEDGER.json (pre-populated with GGA-T001..T007)
RESEARCH_LOG.md (daily standups)
DECISION_LOG.md (milestone decisions, GPU approvals)
RULE_AUDIT.md (9h limit, RTX Pro 6000, 5 subs/day)
DATA_AUDIT.md (4 sample games, 28 hold-out, observation/action space)
ARCHITECTURE.md (reflex layer, input-family, HUD reader, coach, per-genre controllers)
EXPERIMENT_LOG.md (local harness runs, kernel evals, hold-out scores)
VALIDATION_REPORT.md (16 private games protocol, variance tracking)
RESOURCE_REPORT.md (GPU hours, TPU hours, local CPU)
RED_TEAM_REVIEW.md (public board inflation, sample game overfitting)
```

---

## AUTHORIZATION MATRIX

| Action | Required Approval |
|--------|-------------------|
| Launch Kaggle GPU kernel (>4h) | Chief Research Director |
| Launch Kaggle TPU kernel | Chief Research Director |
| Push new dataset to Kaggle | Chief Research Director |
| Submit to competition | Chief Research Director (explicit go/no-go) |
| Spend AI credits ($10 cap) | Chief Research Director |
| Quantum hardware/cloud | Chief Research Director (only if GO) |
| Modify TASK_LEDGER dependencies | Chief Research Director |
| Override gate (NTL 0.58, GGA 0.42) | Chief Research Director |

---

**Chief Research Director Authorization:** _________________  
**Date:** 2026-12-08  
**Next Review:** 2026-12-15 (NTL 8B Gate)