---
name: Final Competition Audit
description: Run the complete pre-submission integrity audit: rules, format, leakage, reproducibility, environment pinning, git hygiene and resource report; mandatory before submitting
---

# Skill: Final Competition Audit

## Purpose
Comprehensive end-to-end audit before competition closure to ensure integrity, reproducibility, and compliance.

## When to Use
- Final submission preparation (Commander + Validation Auditor)
- Competition closure (all agents)
- Post-competition retrospective

## Methodology

### 1. Audit Checklist

#### Competition Integrity
- [ ] Rule Audit complete, no violations (RULE_AUDIT.md)
- [ ] No external data beyond allowance (DATA_AUDIT.md trail)
- [ ] No test label access (Submission Validation logs)
- [ ] Submission limits respected (Kaggle API logs)
- [ ] Team composition compliant (declared members only)
- [ ] Code requirements met (notebook runtime, reproducibility)

#### Data Integrity
- [ ] DATA_AUDIT.md complete for all datasets
- [ ] Leakage Detection passed on all features (LEAKAGE_REPORT.md)
- [ ] Temporal/group integrity in all CV splits
- [ ] Preprocessing fit only on training data
- [ ] Feature store version locked for submission

#### Model Integrity
- [ ] Baseline established and documented (BASELINE_REPORT.md)
- [ ] All experiments logged in Experiment Tracker
- [ ] Best solution promoted with full lineage
- [ ] Validation hierarchy passed (VALIDATION_REPORT.md)
- [ ] Calibration verified (ECE < 0.01)
- [ ] Uncertainty quantification validated

#### Reproducibility
- [ ] Environment pinned (Dockerfile / environment.yml)
- [ ] Inference script runs end-to-end on raw test data
- [ ] All random seeds fixed and documented
- [ ] Model artifacts loadable and produce identical predictions
- [ ] Feature generation reproducible from raw data
- [ ] Data versions hashed and recorded

#### Resource Compliance
- [ ] NVIDIA API free tier only (RESOURCE_REPORT.md)
- [ ] No paid endpoints used
- [ ] No external compute costs without approval
- [ ] Kaggle GPU usage within limits
- [ ] API credentials protected (not in code/git)

#### Documentation Completeness
- [ ] COMPETITION_BRIEF.md: Competition overview, strategy
- [ ] RESEARCH_LOG.md: All research, literature, failed attempts
- [ ] DATA_AUDIT.md: Forensic analysis, leakage risks
- [ ] ARCHITECTURE.md: Final model architecture, ensemble
- [ ] EXPERIMENT_LOG.md: Key experiments narrative
- [ ] DECISION_LOG.md: All decisions with rationale
- [ ] VALIDATION_REPORT.md: Statistical validation results
- [ ] RESOURCE_REPORT.md: Resource consumption, costs
- [ ] TODO.md: Completed/pending items
- [ ] SUBMISSION_VALIDATION.md: Pre-submission audit

### 2. Cross-Agent Verification
Each specialist signs off their domain:
- Research Scientist: Research soundness, novelty claims
- Data Intelligence: Data integrity, leakage prevention
- ML Architect: Model correctness, architecture documentation
- Quantum Researcher: Quantum claims validated (or N/A)
- Algorithm Engineer: Algorithm correctness, performance
- Data Engineer: Pipeline reproducibility, leakage-free
- Experiment Manager: Experiment tracking complete, best solution identified
- Validation Auditor: Statistical rigour, independent reproduction
- Red Team Reviewer: No critical vulnerabilities unaddressed

### 3. Final Submission Package
```
final_submission/
├── submission.csv
├── FINAL_AUDIT_REPORT.md           # This audit summary
├── reproducibility/
│   ├── Dockerfile
│   ├── environment.yml
│   ├── inference.py
│   └── verify_reproduction.sh      # Runs full pipeline
├── model_artifacts/                # All models, weights
├── feature_pipeline/               # Feature generation code
├── validation_artifacts/           # CV predictions, OOF
└── documentation/                  # All _LOG.md, _REPORT.md files
```

### 4. Audit Report: FINAL_AUDIT_REPORT.md
```
# Final Competition Audit Report

## Competition: <name>
## Date: <ISO 8601>
## Team: <members>

## Audit Results
| Domain | Status | Sign-off |
|--------|--------|----------|
| Competition Integrity | PASS/FAIL | Commander |
| Data Integrity | PASS/FAIL | Data Intelligence |
| Model Integrity | PASS/FAIL | ML Architect |
| Reproducibility | PASS/FAIL | Experiment Manager |
| Resource Compliance | PASS/FAIL | Commander |
| Documentation | PASS/FAIL | All |

## Critical Findings
- [ ] None / [List any]

## Submission Metadata
- Experiment ID: <best_experiment_id>
- Feature Version: <version>
- Data Hashes: <train_hash>, <test_hash>
- Code Hash: <git_commit>
- Environment Hash: <conda_hash>
- Validation Scores: CV=<x>, Holdout=<y>, Multi-seed=<z±w>

## Commander Approval: _________________ Date: ________
## Validation Auditor Approval: _________________ Date: ________
```

### 5. Post-Competition Retrospective
- What worked: Top 3 successes
- What failed: Top 3 failures with root causes
- Lessons learned: For next competition
- Tool/skill improvements: Specific proposals
- Knowledge base updates: New patterns discovered

## Integration
- Commander initiates, all specialists participate
- Validation Auditor leads technical verification
- Red Team final stress test
- Complete before final submission
- Archive entire workspace for portfolio