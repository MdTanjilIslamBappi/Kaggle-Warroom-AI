---
name: Competition Discovery
description: Evaluate and select Kaggle competitions by scoring domain match, difficulty, innovation potential, resource cost and risk; use when choosing which competition to enter next
---

# Skill: Competition Discovery

## Purpose
Systematically discover, evaluate, and select Kaggle competitions matching our capabilities and strategic objectives.

## When to Use
- Starting a new competition cycle
- Evaluating competition portfolio
- Deciding which competitions to enter

## Methodology

### 1. Competition Sourcing
- Monitor Kaggle Competitions page (active, upcoming, research)
- Track Kaggle announcements, newsletters, Twitter/X
- Follow Papers With Code competition tracker
- Monitor domain-specific forums (CV, NLP, tabular, RL, quantum)

### 2. Evaluation Criteria (Score 1-5 each)
| Criterion | Weight | Description |
|-----------|--------|-------------|
| Domain Match | 0.25 | Aligns with team expertise (tabular, CV, NLP, RL, quantum) |
| Prize Value | 0.15 | Total prize pool and distribution |
| Difficulty | 0.15 | Match to our capability level |
| Data Quality | 0.15 | Clean, well-documented, sufficient size |
| Rule Clarity | 0.10 | Clear, fair, no ambiguous restrictions |
| Timeline | 0.10 | Fits our availability |
| Innovation Potential | 0.10 | Opportunity for novel approaches |

### 3. Decision Matrix
- Total score ≥ 3.5: Enter
- Total score 2.5-3.5: Enter with specialist support
- Total score < 2.5: Decline

### 4. Output
Create COMPETITION_BRIEF.md with:
- Competition name, URL, deadline
- Evaluation scores with justification
- Team capacity commitment
- Resource estimates
- Risk assessment

## Integration
- Called by Competition Commander at competition start
- Feeds into competition initialisation utility
- Results logged in DECISION_LOG.md