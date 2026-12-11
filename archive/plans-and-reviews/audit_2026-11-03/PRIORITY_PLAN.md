# PRIORITY_PLAN (proposal for owner decision; nothing launched)

Basis: WORKSPACE_AUDIT.md and PROJECT_STATUS.md. The directive says work on ONE project and ONE task at a time and that deadlines order priority. No GPU launch, submission or external action happens without explicit owner approval.

## 0. Ordering by deadline

1. **Gemma agent**: entry 2026-11-25 (22 days). Nearest deadline, but currently waiting on EXP-041 (one slot per day).
2. **NTL**: 2027-01-06/13. Waiting on ref 57955024.
3. **Quantum**: 2027-01-20. Nothing pending; actionable now on CPU.

Because Gemma and NTL are both waiting on Kaggle results, the only unblocked, zero-quota work today is housekeeping (records) and Quantum (CPU). That is the argument for what follows.

## 1. Housekeeping first (zero quota, protects provenance) - recommended as task A

Single task: bring the records in line with reality so later experiments can cite a commit.
- Update `EXPERIMENT_REGISTER.csv`: EXP-033 → COMPLETE/INCONCLUSIVE with the paired figures; add EXP-042 and EXP-043 rows.
- Make a local Git commit of the untracked/modified NTL and Gemma work (local, no push). Quantum: commit untracked E12-E14 artifacts.
- Files I would modify: `kaggle/reports/EXPERIMENT_REGISTER.csv` and (append) `LAB_NOTEBOOK.md`, plus Git history in `kaggle/` and `kaggle_google/`. Needs owner OK for commits.

## 2. Quantum - the one with a goal problem to decide before spending hours

**Evidence [V, today]:** top-5 is 26.81 and our score is 3.269; reaching top-5 needs the product of the three task ratios to rise by (26.81/3.269)^3 ≈ **550x**. The three levers I scoped earlier (invsqrt ≈ 2.6x, dqi ≈ 1.6x, dfthcsos ≈ 1.3x vs public-notebook levels) multiply to ≈ 5.4x, i.e. a score near 5.7 at best. Rank would remain in the low thousands (top-100 is 24.49).

Hypothesis (not established): the top teams use a fundamentally different approach on at least one task. A one-hour read-only task could test this: read the top public notebooks/discussion to see what changes by ~100x. Until that is answered, extra micro-optimisation (dfthcsos 1.1x, dqi 1.5x) will not change rank materially.

**Recommended order within Quantum (directive Phase 6):**
1. *Task Q1 (CPU, read-only): independent review of E6-E14*, prioritising the v5 circuit that is the current best (c13r1) and the thin margins (dfthcsos E_gap 1.83%). Reason: the directive puts correctness before optimisation, and v5 has never been reviewed.
2. *Task Q2 (CPU, read-only): find out what the top-5 does.* Public discussion, notebooks, papers. Decide whether a top-5 is a realistic goal.
3. Only then an optimisation task. If Q2 shows a big lever, work on it; otherwise the best remaining marginal gain is invsqrt (exhaustive verification, ≈ +26% score if its cost halves), dqi second, dfthcsos last (≈ +3%).

## 3. Gemma agent - wait, then a defined repeat design

- **Now:** wait for EXP-041. No new experiment before it scores.
- **After it scores:** pre-register a repeat design (same file, 2-3 submissions, one per day) and compare the average with 0.05-0.06. Decision gate must state expected improvement, probability of an inconclusive result (high: noise ±3 tasks), cost (one slot/day).
- Not planned: more prompt-guard variants (EXP-033 gave no support).

## 4. NTL - wait, then a validation protocol

- **Now:** wait for ref 57955024. If it fails, diagnose from the Kaggle log (no GPU).
- **After it scores:** record the score and difference from the author's claim. If ≈ 0.66+, base on it. Any further change needs a pre-registered, single-variable experiment and a validation method that is a hypothesis check (the m = 2 simulation is one candidate, flagged as unproven).
- **Licence and provenance review of the pool and the 0.667 notebook's inputs** (CPU, read-only) is an unstarted task that fits the waiting time.

## 5. Decision-gate template for the first proposed task (Q1: review E6-E14)

1. Problem: v5 (3.269) rests on sampled verification and has had no independent review. 
2. Evidence: no review since v2; E13 was once blocked for a correctness gap; E_gap margin 1.83%. 
3. Expected improvement: none to the score; reduces the risk of a wrong final pick. 
4. P(inconclusive): moderate - sampled evidence cannot prove correctness. 
5. Cost: CPU only; ~2-4 h reading plus 3-5 verifier runs. Run time is unknown for v5's dqi circuit; the shipped dfthcsos reference verified in ~36 s, and I have no timing for dqi in this audit. 
6. What can go wrong: finding a defect that invalidates v3-v5 scores; or no defect found, which proves little. 
7. Validation: re-run the official verifier on fresh salts, rebuild twice for byte-identical output (done once for c13r1 per the log), check hard thresholds. 
8. Rollback: v1-v4 zips are preserved; sample submission untouched.

## 6. Awaiting selection

Please choose ONE project and ONE task: A (housekeeping), Q1 (review E6-E14), Q2 (study the top-5), N-lic (NTL licence review), or wait.

---
## Correction appended 2026-11-03 (after task Q2, read-only study of public quantum notebooks)

Section 2 above said the Quantum top-5 "appears out of reach" and hypothesised that top teams use a fundamentally different approach. Q2 shows that framing was wrong in one respect: **there is a public path to about 24.4**, and the top-5 line (26.81) is only ~10% above it in score.

Evidence [V = read today from notebooks as untrusted authors' claims; the leaderboard numbers are from the Kaggle CLI]:
- Public notebooks list per-task circuits at: invsqrt 62 qubits ratio ~21.0 (ours 4.9); dqi 891-892 qubits ratio ~65 (ours ~6.5, derived); chemistry/dfthcsos 428 qubits ratio ~10.3-10.7 (ours 1.09). Authors report local geomean 23.9-24.47 and LB 24.17643 (yoyobar v18) and a "24.43 LB" portfolio (alexchilton v81, circuits from syed3000, Apache-2.0 per the notebook).
- Leaderboard today [V]: top-1 28.83, top-5 26.81, top-10 26.35, top-100 24.49; we are 3.269. So ~2,000 teams sit between us and the public-portfolio level.
- Our earlier "third-party level" notes (invsqrt ~165k, dqi ~2.3e12, dfthcsos ~2.35e9, dated 2026-10-23) are obsolete: the public field improved by roughly 3-10x per task in about 10 days.

Consequences: (1) the micro-levers scoped earlier (dfthcsos brot 10, dqi Psi scan, invsqrt rebuild) are superseded; the own circuits are ~7x below the public portfolio. (2) The plan question becomes provenance and verification, not new optimisation: whether and how to reuse public circuits (owner decision; licences and provenance first), verified with the official verifiers on multiple salts. (3) Reaching top-5 would then need ~+10% over the public portfolio, which is a different and harder question; no probability is claimed.
Status: nothing downloaded beyond five notebook sources (scratchpad, not executed), nothing submitted.
