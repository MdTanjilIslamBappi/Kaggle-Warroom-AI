---
name: Competition Rule Audit
description: Parse official Kaggle competition rules into a compliance checklist covering external data, submission limits, code requirements and team rules; mandatory before any competition work begins
---

# Skill: Competition Rule Audit

## Purpose
Thoroughly parse and document all competition rules to ensure zero violations.

## When to Use
- Immediately after competition selection (before any work begins)
- When rules are updated mid-competition
- Pre-submission final verification

## Methodology

### 1. Rule Extraction
- Download official rules PDF/page
- Extract: eligibility, data usage, external data, submission limits, team rules, code requirements, prize conditions
- Note all "MUST", "MUST NOT", "SHALL", "SHALL NOT", "PROHIBITED"

### 2. Categorisation
| Category | Key Questions |
|----------|---------------|
| Data | External data allowed? Pre-trained models? Test set access? |
| Submissions | Daily limit? Format? Private/public split? |
| Team | Max size? Merger rules? Account sharing? |
| Code | Open source requirement? Notebook runtime? GPU/CPU? |
| Prizes | Tax implications? Delivery method? Conditions? |

### 3. Interpretation Documentation
For each ambiguous rule:
- Literal text
- Our interpretation
- Risk level (Low/Medium/High)
- Mitigation strategy
- Commander approval required for High risk

### 4. Compliance Checklist
Create living checklist in DECISION_LOG.md:
- [ ] No external data beyond allowance
- [ ] No test label access
- [ ] Submission limits respected
- [ ] Team composition compliant
- [ ] Code requirements met
- [ ] Pre-trained model licenses verified

### 5. Output
- RULE_AUDIT.md in competition workspace
- Signed compliance declaration by Commander
- Updates on any rule changes

## Integration
- Mandatory first step in competition initialisation
- Validation Auditor reviews before mid-competition and pre-submission
- Red Team challenges interpretations