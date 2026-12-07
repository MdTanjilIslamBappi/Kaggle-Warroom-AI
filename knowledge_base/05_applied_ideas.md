# 05 Applied ideas for our competitions

What the course material suggests for the live work.
- Every item is a **hypothesis**.
- Nothing here is registered, and nothing is approved.
- Each item follows the normal path: a mechanism note, a pre-registered rule, then the owner's go for any kernel push or submission.
- Status as of 2026-11-14.
- **12-02 additions:** GGA (A1-A7), Santa (S3-S4), NTL (N1-N2) and process (X4-X6) ideas from the agents-course re-read are in `kaggle_learn_5day_agents_2026-12-02.md` section "Mapped to our work"; Game-AI ideas (G1-G5, S1-S2) in `kaggle_learn_game_ai_rl_2026-12-02.md`.

## Gemma 4 Developer Agent

**Context, from register rows GEMMA-20261114-002/003:**
- **31B is not short of time:** 3.5 minutes per task on average.
- **It resolves 6 of 8 gradable public tasks.** Two of its `requests` "failures" were gold-equivalent patches, which points to a grading problem in our sandbox.
- **Local rates run about 4× the board rate.**

So the bottleneck is how well the agent does on *hidden* tasks, which are harder than the public ones.

**G1. Verify loop built from ADK workflow agents** (from `02`, the loop-pattern section).
- **The idea:** today's bundle is a single `LlmAgent`. The harness supports `SequentialAgent` and `LoopAgent` in YAML, with `output_key` passing state. A minimal version:
  - `SequentialAgent[solver, verifier]`. The `verifier` is a fresh-context agent (`include_contents: none`) that reads `{problem_description}` and the diff, runs one targeted reproduction, and writes a verdict to state.
  - Or, put differently, `LoopAgent[critic, fixer]` with a small `max_iterations`.
- **This is the course's critic/refiner pattern.** It is also the structural form of the reproduce-then-verify mechanism the council memo ranked first.
- **Open questions for the mechanism note:**
  1. Do sub-agents share the tool-call budget (28) and the 8-minute limit? The budget gate is per task, so probably yes, and the split then matters.
  2. Can a loop exit early without a custom tool? Probably only at `max_iterations` or through a transfer.
  3. All sub-agents must use the same base model.
- **First step:** CPU only. Read the harness README sections on budget and multi-agent, and write the note.

**G2. Inside-out failure taxonomy from traces** (from `03`). CPU only, so cheap.
- **What it does:** classify every saved trace (the 12 probe traces now, and the past E4B eval55/eval33 traces) into the Agent Quality failure layers:
  - planning loop;
  - wrong file or tool;
  - misread tool result / error state ignored;
  - inefficiency;
  - plus our own classes: edits to tests, empty patch, budget end.
- **Example:** `requests_6757` called `submit_patch` 15 times on an empty patch. That is the whitepaper's "did not recognise an error state" case.
- **Add trajectory metrics where gold exists:** recall of gold-file reads, step of the first edit to a gold file.
- **Value:** it tells us which mechanism to build, and it costs no GPU.

**G3. Fix the grading of the `requests` tasks first.**
- The two gold-equivalent `requests` patches were graded as failures, and our `requests` sandbox was never gold-checked.
- Before any paired local evaluation, run the gold patch for every public task in the sandbox and keep only the tasks where gold passes and an empty patch fails. The 2026-11 reference check did this for rich and fastapi (`reports/results/g3_eval55_reference_check.csv`).
- This is the "evaluation data you can trust" step from the Benchmarks and ADK eval material.

**G4. Pairwise comparison instead of absolute scores.**
- The course's advice to judge A against B on the same cases matches our paired McNemar design.
- **Keep:** compare candidates on the same tasks and count discordant pairs; do not compare single board reads.

**G5. Tool and prompt hygiene** (from `02`, the tools section). Low priority, because earlier prompt ports did not move the board.
- The whitepaper says to describe the objective rather than dictate workflows. Our g31b001 prompt is a strict workflow.
- A trial would need a mechanism reason beyond style.

## Name that LLM

**N1. Leakage audit of every sparse member.**
- The intro NLP course fits its vectoriser on all data before the split.
- Check that every TF-IDF and n-gram member of the 0.684 incumbent and of our own stack is fit inside folds, or on train only for test-time scoring. A leak inflates OOF scores, which fits the history of OOF gains that did not transfer.
- CPU, read-only.

**N2. OOF matrix for the incumbent** (from `01`, the stacking section).
- The R2 integration of the gated likelihood features (S2) needs out-of-fold probabilities from the incumbent's members; today only our 8B member has them.
- This is the course's first-level OOF step. It is a prerequisite for R2, not optional.

**N3. Threshold and prior tuning per class** (from `01`, the metrics section).
- Balanced accuracy rewards per-class recall.
- Per-class bias offsets fit on OOF data (the incumbent's `--sinkhorn` / `adapt` heads do a version of this) are the standard lever.
- The R1 analysis showed target-class gains cancelled by losses on the other 15 classes, so a gate (S2) works better than a global refit.

**N5. Speed up GLM scoring without changing its output** (from `04`, the inference-acceleration notes).
- **Why it matters:** gated GLM scoring adds about 4.3 hours to the incumbent's notebook. NTL rerun timing NTL-20261114-004 decides whether that fits in 9 hours.
- **Cheap levers that leave the scores unchanged**, to check in our scoring code before trading quality:
  - sort passages by length and batch them in length buckets (less padding);
  - use Flash Attention / SDPA kernels;
  - run the two scorers on the two T4s in parallel instead of in series;
  - reuse the KV cache of the shared prompt template across passages, if one exists.
- Scoring is prefill-only, so speculative decoding does not apply.
- Quantisation is a last resort: it changes the scores, so it would need a re-check of the R1 gate.
- **First step:** time one batch per lever on CPU and GPU logs that already exist, before any kernel push.

**N4. Learn from past winners.**
- Look up *LLM – Detect AI Generated Text* (2023–24) and similar authorship and source-attribution competitions in the winning-solutions index. Their top write-ups covered token-level likelihood features, tokenizer artefacts and test-time pseudo-labelling.
- Read-only research, likely to give mechanisms we have not tried.

## Quantum (parked until after 2026-12-02)
- The course material does not apply directly.
- Keep only the general rule: reproduce an eligible clean baseline first (round12), and change one thing at a time.

## Cross-cutting
- **X1. Trace everything:** for every kernel we run, save per-step logs, timings and tool calls, as the probe already does.
- **X2. Record every prompt or config attempt with its settings** (the whitepaper's "document prompt attempts" rule); the register already does this for submissions.
- **X3. Kaggle Benchmarks SDK** gives a ready task/run/assertion harness if we ever need LLM-judged evaluation on Kaggle. It must not be used to make training data.

## 2026-12-04 21:15 GMT+6: Kaggle Learn rules applied to ConnectX CX-016 (amendment CX-20261204-016B)
- Leakage (Intermediate ML): folds grouped by agent AND position. On the step-0 data, 19 of 29 errors sat in positions that also appear in the training folds; only 10 errors stay clean. The 7-feature AUC holds (0.895, 90% CI 0.85-0.95) but the evidence is thin, so ranks 21-120 data decides.
- Explainability: permutation importance plus a by-agent bootstrap CI. The parity threat features lower AUC by 0.026 (CI upper bound -0.000), so keep BASE7. Lesson: group permutation importance can be > 0 for a group that still hurts the model; the paired-gain CI is the deciding rule.
- Script: kaggle/connectx/src/cx006/err_model_v2.py.
