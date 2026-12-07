---
name: Scientific Research
description: Conduct structured literature surveys (arXiv, Papers With Code, forums), grade evidence, find gaps in SOTA and generate theoretically justified novel approaches; use when starting research for a competition domain
---

# Skill: Scientific Research

## Purpose
Conduct original, rigorous literature review and theoretical analysis for competition problems.

## When to Use
- Start of every competition (Research Scientist)
- When exploring novel approaches
- Before implementing any non-standard technique
- When validating theoretical claims

## Methodology

### 1. Literature Survey Protocol
- **Sources:** arXiv (cs.LG, stat.ML, physics.*), Papers With Code, ACL/ICML/NeurIPS/ICLR proceedings, Kaggle discussion forums, competition winner writeups
- **Search Strategy:** Problem keywords + method keywords + year filters (last 3 years priority)
- **Tracking:** Zotero/Obsidian with tags: problem, method, dataset, result, code availability

### 2. Paper Analysis Framework
For each relevant paper:
```
Paper ID: [arXiv ID or DOI]
Problem: [Exact problem formulation]
Method: [Architecture/algorithm/technique]
Key Innovation: [What is novel]
Theoretical Basis: [Theorems, assumptions, proofs]
Empirical Results: [Datasets, metrics, baselines, statistical significance]
Code: [Available? Link? License?]
Reproducibility: [Can we reproduce? Effort estimate]
Applicability: [Direct transfer / adaptation needed / inspiration only]
Risks: [Leakage, compute, licensing, maintenance]
```

### 3. Gap Analysis
- What does SOTA not address for our problem?
- What assumptions are violated in our setting?
- What compute/constraint differences exist?

### 4. Novel Approach Generation
- Combine: Method A + Method B with theoretical justification
- Extend: Method A to handle constraint C
- Adapt: Method from domain X to domain Y with mapping proof
- Invent: New formulation with mathematical derivation

### 5. Validation Before Implementation
- Mathematical soundness check
- Computational complexity analysis
- Baseline comparison requirement
- Failure mode analysis

### 6. Output
- RESEARCH_LOG.md entries with paper analyses
- Approach recommendations with evidence grades (A: proven, B: strong empirical, C: heuristic)
- Theoretical justifications for novel ideas
- Failed approach logs with lessons

## Integration
- Research Scientist primary user
- Commander reviews recommendations
- ML Architect implements approved approaches
- Validation Auditor verifies theoretical claims