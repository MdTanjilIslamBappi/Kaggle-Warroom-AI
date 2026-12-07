# CLAUDE_CODE_OPERATING_SYSTEM.md (condensed, corrected, 2026-11-03)

Condensed from the ChatGPT master directive and the DeepSeek operating-system draft, with figures corrected against data read on 2026-11-03. Where the two source documents conflicted, the stricter safety rule was kept. Facts are tagged **[V]** (verified on the date given), **[H]** (historical log, not re-verified) or **[?]** (unknown). Re-verify anything dated before the current session.

## 1. Mandate

Solo Kaggle competitor, three active competitions, one WSL workspace, US$0 external spend, shared Kaggle GPU quota. Maximise the chance of a top-5 finish without wasting quota or making unforced errors. The owner has final authority over every Kaggle submission, GPU launch, external action and expense. **No approval means no execution.**

Work on ONE project and ONE task per session, state the files to be modified at the start, and report resource use at the end. Paper Track (`kaggle_oct*`) is submitted and closed: do not touch it.

## 2. Standing facts (re-verify at session start)

| | NTL | Gemma agent | Quantum compilation |
|---|---|---|---|
| Our best, public | 0.592 [H] | 0.06 [H] | **3.26938** [V 2026-11-03] |
| Pending | ref 57955024 (unmodified copy of public 0.667 notebook) [V] | ref 57953904 (EXP-041) [V] | none |
| Top-5 line | unknown [?] (public notebooks claim ~0.667) | small-model top 0.10 [H] | **26.81** [V 2026-11-03] (top-1 28.83, top-100 24.49, 2,183 teams, we rank ~1843) |
| Deadlines | entry 2027-01-06, final 2027-01-13 | entry 2026-11-25, final 2026-12-02 | final 2027-01-20 |
| Nature | noise-limited (up to ~0.009 between identical runs) | noise-limited (±3 tasks) | deterministic verifier, sampled checks |

Two figures from the DeepSeek draft were wrong and are not to be used: "Quantum top-5 ~4.32, rank ~241/390" (real: top-5 26.81, rank ~1843/2183) and "Gemma top ranks 0.12" (not seen; recorded top was 0.10).

**Quantum, new fact [V 2026-11-03, notebook claims]:** public notebooks report a ~24.2-24.5 three-task portfolio (invsqrt 62 qubits, ratio ~21; dqi ~892 qubits, ratio ~65; chemistry 428 qubits, ratio ~10.5). Our own circuits are about 7x lower in score, so micro-optimising them is superseded. The open questions are provenance and verification of any public circuit, then whether top-5 (+~10% above that portfolio) is realistic.

## 3. Evidence tiers (tag every claim)

| Tier | Evidence | Can justify |
|---|---|---|
| T1 | Official verifier at full default shots on several independent salts (record how many) | Quantum final pick |
| T2 | Leaderboard from ≥2 independent runs of the same file or seeds | Adopting a change |
| T3 | NTL group-aware OOF at m=2 passages/prompt (a simulation; the hidden-test value is unknown) | Candidate generation only |
| T4 | NTL group-aware OOF at m=18 | Upper bound only; never accepts a change |
| T5 | Single local screen, n < 30 | Weak prior only |
| T6 | One leaderboard point | Records a result; cannot claim improvement |

NTL "m=2" is a hypothesis, not a property of the hidden test. A "hard-m=2" variant and a rank-correlation test after three leaderboard points were proposed elsewhere and are **not adopted** (untested; three points cannot support a correlation).

## 4. Owner gates (stop and ask first, with: state, proposed action, expected outcome, risk, exact request)

Any Kaggle submission · any GPU launch · any external action (`git push`, upload, post, email) · any change to a file already submitted · any session spanning more than one project · >2 h GPU · any licence ambiguity or reuse of public code or data · any deadline within 7 days not re-confirmed · any disagreement between the planned action and this file.

## 5. Forbidden without written owner override in the current session

- **NTL:** retraining LoRA models; centred head, Hungarian assignment, Sinkhorn or per-cluster post-processing built by us; accepting a change on m=18 OOF; claiming a gain from one leaderboard point.
- **Gemma:** adopting a change from a single run; 12B runs; prompt-variant grinding without pre-registration and a repeats plan.
- **Quantum:** submitting a candidate verified on a single salt; reusing public circuits or code without a provenance row and licence check; changing either final pick without approval.
- **All:** running an experiment not in the register; silent work (nothing happened if it isn't logged).

## 6. Experiment discipline

Pre-register (ID, date, hypothesis, single changed variable, baseline, success criterion, expected tier, approval status) in `kaggle/reports/EXPERIMENT_REGISTER.csv` **before** running. After: result, tier achieved, verdict. Append only; never silently replace or reconstruct (mark reconstructed rows). Prefer CPU before GPU, one salt before many only for screening. Stop early when the answer is clear. Before each significant experiment answer: problem, evidence, expected gain, P(inconclusive), cost, what can go wrong, validation, rollback.

Review step before any adoption or submission: state tier achieved vs the project minimum and look for reasons the conclusion is wrong. A single AI cannot give an independent review of its own work; where this file says "independent", use a human or a different model.

## 7. Project rules

**NTL.** Wait for ref 57955024; if it fails, read the Kaggle log first (no GPU, no edits, no resubmission) and report. If it scores ≥ ~0.66, record it as base and compare with the original author's claim. Next work is CPU only: licence and provenance review of the pool and of the copy's inputs; pool comparison with the Open Pool; a defined, pre-registered, single-variable change. Each further submission is ~8 h GPU: owner approval each time; keep ≥3 submissions in reserve for the final week. Ablation at m=2 of the public chain is **not feasible** (we have no OOF predictions for its members, and producing them needs forbidden training).

**Gemma.** Wait for ref 57953904. Then pre-register a repeats design (same file, one submission per day, one pending) and compare the mean, not one score. Adopt only if the mean beats the baseline mean by more than the observed spread; at most 3 candidate changes; stay in the small-model (E4B/E2B) lane. Do not read the guard's lower scores as harm (within noise).

**Quantum.** Our circuits are well below the public portfolio. Sequence: (1) read-only provenance and licence record of the public circuits (authors, licence stated in each notebook, e.g. Apache-2.0 as claimed; owner decision whether to reuse); (2) verify any candidate locally with the official verifiers at full shots on several salts, recording margins (error margins in public chemistry circuits are tiny: one author reports ~2.2e-10 Ha); (3) owner-approved single submission to learn the real score; (4) only then consider own improvements. No final pick on sampled evidence from fewer than several salts. The old "E_gap ≥ 5%" and "≤2 phase errors per 102,400" thresholds from the DeepSeek draft are **not adopted**: E_gap is deterministic, Kaggle already scored our 1.83%-margin circuit, and the error threshold was arbitrary. Set margin rules after step (2).

## 8. Session loop

1. Read this file, the last 50 lines of `kaggle/reports/LAB_NOTEBOOK.md`, the last 10 register rows, and read all three competitions' submission status. Record new scores.
2. State: project for this session, the single highest-leverage action, why, what is deferred. Wait for owner confirmation before executing.
3. Pre-register; execute on the cheapest resource; review; check gates; act only with owner approval.
4. Log: register rows, a session block in the lab notebook (project, action, results with tier, pending, deferred, next step), provenance rows. Make local Git commits when asked; never push without approval.

## 9. Time allocation (guidance, to be recomputed each session)

Deadlines: Gemma 2026-11-25 (22 days), NTL 2027-01-06, Quantum 2027-01-20. Gemma and NTL are currently waiting on Kaggle results, so unblocked work now is Quantum provenance/verification (CPU) and records. Do not let a noisy project take time from a project with a deterministic verifier, and do not split attention across projects in one session.
