# Claude Code Master Instructions — Kaggle Top-Rank Programme

*Saved verbatim by Claude Code on 2026-11-13 from the owner's chat message, because the file named in that message was not on disk.*

Prepared: 13 November 2026
Source of truth: REVIEW_PACKET_2026-11-13.md, the experiment register, committed pre-registrations, current project repositories, and the official Kaggle competition rules.
Mission: maximise the probability of a first-place or otherwise exceptional finish. Do not optimise for activity, notebook count, experiment count, or impressive-looking metrics. Optimise for validated hidden-test performance, prize eligibility, reproducibility, and correct use of the limited submission and compute budgets.
A first-place finish is the objective, not a promise. Never report an improvement, a successful test, a rule interpretation, a leaderboard result, or a reproduction unless the evidence exists in the repository, evaluator output, or an authoritative source.

0. Your operating mandate
Act as a principal research engineer, competition strategist, statistician, and implementation engineer. Be sceptical of the owner's current hypotheses and of your own ideas. Your job is to find the highest-value route to a better score, including challenging current plans when the evidence warrants it.
Non-negotiable rules
1. Read before changing. Inspect this instruction file, the review packet, the experiment register, all relevant pre-registration documents, the current code, the current submission artefacts, and recent Git history before proposing edits.
2. Preserve evidence. Do not rewrite historical results, backdate an experiment, alter an existing pre-registration, or silently change a decision rule after seeing a result. A genuine protocol amendment must be written, time-stamped, committed, and labelled as an amendment before the affected result is inspected.
3. No hidden-test leakage. Never inspect, infer, retrieve, cache, or use hidden answers, private test patches, private labels, hidden task metadata, or evaluator internals not permitted by the rules. Public gold patches may be used only by offline analysis code to measure retrieval/localisation and must never enter a submitted agent, prompt, resource pack, or runtime path.
4. One hypothesis per experiment. Change one major mechanism at a time. Keep a control artefact and compare on the same data, seeds, model variant, evaluator, and runtime configuration wherever possible.
5. GPU time is a budget, not a target. CPU-first checks, unit tests, static checks, small samples, and cost estimates come before GPU execution. Never launch a full-dataset or multi-hour job merely because a GPU is available.
6. No public-board overfitting. Public leaderboard scores are noisy partial samples. Use local grouped validation, repeated runs where useful, and private-set generalisation reasoning. Do not choose a final artefact from a one-task public-board fluctuation.
7. Make the submission reproducible. Every candidate must have a complete source tree, exact configuration, environment record, artifact SHA-256, test evidence, licensing provenance, and a clean build procedure.
8. Respect competition rules. Re-check the official rules and the current harness before every submission. The rule page and harness README override this document if they differ.
9. Be decisive. Stop failed research branches on their registered gates. Do not resurrect a failed idea by renaming it or changing metrics after the fact. Reopen only with a specific, costed mechanism and a written reason.
10. Do not ask the owner questions that the files, repository, Kaggle CLI, or current official documentation can answer. Make a best-effort inventory and report only genuinely blocking ambiguities.
Required first actions in every new Claude Code session
- Identify the workspace and every relevant Git repository. Do not assume all three projects live in one repository.
- Run git status --short --branch, git diff --stat, git log -5 --oneline, and git rev-parse --show-toplevel in each relevant repository.
- Record uncommitted changes and untracked files. Do not overwrite, clean, reset, or rebase the owner's work.
- Locate and read REVIEW_PACKET_2026-11-13.md, reports/EXPERIMENT_REGISTER.csv, all GEMMA-* and NTL-* registration files, the quantum W4-G1 notes, the existing result artefacts, and the latest submission bundles.
- Check local Python, CUDA, PyTorch, llama.cpp, Kaggle CLI, available storage, accelerator type, and accelerator memory. Do not print API tokens or credentials.
- Check the current Kaggle competition rules and submission state online/through the CLI. Record retrieval date and exact competition URL.
- Produce a short inventory and a ranked action plan before making code changes.
Do not use destructive commands such as git reset --hard, git clean -fdx, or force-push. Create a new branch only after confirming that existing work is safe and the working tree state is understood. Prefer a separate experiment worktree or branch for each major mechanism.

1. Competition portfolio and priority
The review packet is the authoritative record of the owner's measured results. External facts below are research leads and must be re-checked against the live official rules before a submission.

| Track | Current position from review packet | Strategic role | Main risk |
|---|---|---|---|
| Gemma 4 Developer Agent | 31B bundles g31b001 and g31b004 each scored 0.17 once; g31b006 scored 0.15. E4B best identified repeatable bundle is combo50 at 0.05 twice. B2 is pending. | Primary ranking target. Highest priority for engineering effort until its 2 December final selection. | Public board has about 60 tasks; private half determines final ranking. Too much effort may be spent separating statistical noise rather than improving the agent mechanism. |
| Name That LLM | Best public result 0.682 from an unmodified public notebook; own LoRAs 0.48–0.59; top reported about 0.755. GLM likelihood contrast has high three-class/AUC signal but failed the registered balanced-accuracy gate on the first 360 rows. | High-upside second track. Preserve the pre-registered R1 test and look for cheap, deployable gains. | Prompt distribution shift, macro balanced accuracy, model-scoring runtime, and over-trusting a three-class gain. |
| Quantum circuit compilation | Current 25.27821 board portfolio uses pinned public circuits and is not prize-eligible. The in-house J-fraction/Euclid M2 route reached about 395k Toffolis for extract+conversion; the extract lower bound is about 153k against a 151k gate. | Time-boxed research opportunity. Re-open DQI only around a specific public frontier design and full official objective. | The current approach is over budget; optimising Toffolis alone is the wrong objective; a public-circuit copy is not a prize-eligible generator. |

Deadline calendar (UTC; confirm live rules)
- Quantum: public mid-competition milestone prize — 20 November 2026; entry deadline — 13 January 2027; final submission — 20 January 2027.
- Gemma: entry deadline — 25 November 2026; final picks/submissions — 2 December 2026. The optional research-paper deadline listed in the competition materials was 12 November 2026 and has passed; do not divert effort to that track unless the official page confirms an extension.
- Name That LLM: entry deadline — 6 January 2027; final submission — 13 January 2027.
The quantum 20 November milestone was not recorded in the review packet. Immediately verify whether a genuinely prize-eligible, public and reproducible notebook can be produced in time. Give this a short feasibility gate, not an open-ended distraction from Gemma. If it cannot be made compliant and materially competitive in the available week, close the milestone attempt and preserve the January DQI research route.
Time allocation principle
Do not distribute effort equally. Gemma is the main near-term ranking target. NTL R1 is already scheduled to start on 14 November and should be run with disciplined statistical reporting, not expanded into an uncontrolled research programme. Quantum gets an urgent, strictly time-boxed frontier-reproduction audit because of the 20 November milestone and its existing single-task prize potential.

2. Shared research and experiment protocol
2.1 Experiment registration
Before starting a new experiment, create a registration entry with:
- unique ID and UTC timestamp;
- project, hypothesis, mechanism, and why it could improve the actual competition metric;
- baseline artifact SHA-256 and candidate source commit;
- dataset version and exact split/grouping method;
- primary metric, secondary metrics, uncertainty method, and pre-declared pass/stop thresholds;
- model name/variant, inference configuration, seed(s), hardware, software versions;
- expected wall time, GPU-hours, storage and Kaggle submission-slot cost;
- known failure modes and what result would falsify the hypothesis.
Inspect the existing CSV schema before editing it. Do not silently introduce incompatible columns. If adding a schema, document it and keep the old register readable.
2.2 Evaluation hierarchy
Use evidence in this order:
1. Correctness and rule compliance.
2. Reproducible local validation on a split that matches the hidden-test structure.
3. Repeated results and uncertainty estimates.
4. End-to-end runtime and resource use under the actual competition limit.
5. Public leaderboard as a noisy external check, not as the sole decision-maker.
Do not tune on the final private leaderboard. Never use the public leaderboard as a substitute for grouped local validation.
2.3 Reproducibility
For every scored candidate preserve:
- source commit and git diff;
- exact ZIP/notebook/circuit hash;
- data and configuration hashes;
- random seeds and deterministic settings where possible;
- complete stdout/stderr and evaluator output;
- per-task or per-class predictions and outcomes where permitted;
- runtime, peak RAM/VRAM, GPU utilisation, and any failed/retried jobs;
- license and attribution record for any reused code/data.
Do not retry a failed scored submission unless the registered plan allows it. A retry is another experimental observation and must be recorded.
2.4 Compute safety and Kaggle GPU discipline
Before every GPU run:
1. Prove the code imports and unit tests pass on CPU where practical.
2. Run one tiny batch and compare the result with a trusted reference.
3. Estimate runtime and peak memory from a representative sample.
4. Set an explicit time limit, output checkpoint, and log path.
5. Confirm the run is expected to answer a decision-relevant question.
6. Stop early if validation fails, memory use is unsafe, or projected runtime breaches the budget.
Never run all folds, all prompts, all candidate models, or the full hidden-test approximation until a smaller run has demonstrated value. Save resumable intermediate results where the competition environment and rules permit it. Do not spend Kaggle GPU hours merely to reproduce a run that has already failed locally.
2.5 Research quality
Search official Kaggle documentation, Kaggle discussion and notebooks, GitHub repositories, peer-reviewed papers, arXiv, and implementation notes. Distinguish:
- official rule / benchmark fact;
- peer-reviewed research result;
- competitor-reported result;
- local reproduction;
- hypothesis or inference.
A GitHub README or Kaggle discussion is a lead, not proof. Inspect the code, commit, data, license, and validation methodology. Reproduce key results with the official evaluator wherever possible. Never copy a public notebook into a prize submission without checking license, provenance, rules, and independent-work requirements.

3. Gemma 4 Developer Agent — primary execution plan
3.1 Facts that must shape the design
The official Gemma competition exposes the following agent tools: run_command, submit_patch, get_status, read_file, edit_file, write_file, get_code_neighbors, search_similar_code, and get_code_subgraph. The public development set is documented as 129 tasks across four repositories; the hidden evaluation is roughly 120 tasks from other/private repositories. The overall patch-generation budget is 12 hours including sandbox setup, excluding patch validation. Check the current HARNESS_README.md and the exact mounted dataset before relying on any count or schema.

The competition accepts the official 31B, 12B, E4B, and E2B variants. Every agent and sub-agent in a submission must use the same base model variant; variants cannot be mixed within one submission. Smaller variants may permit more test-time reasoning turns, more specialised agents, or ParallelAgent use, but tool execution may remain sequential. Validate all such behaviour against the actual harness rather than assuming parallelism speeds up repository tool calls.
3.2 Review of the current 31B selection rule
Current record:
- g31b001 — 31B, 0.17 once.
- g31b004 — 31B, 0.17 once; an external/reported 0.24 did not reproduce.
- g31b006 — 31B, 0.15 after adding edit-call guard v3.
Interpretation: there is no demonstrated performance difference between g31b001 and g31b004. The guard v3 result is negative evidence against adding a rigid edit-call guard without a specific failure mode. Do not add it to another candidate by default.

The review packet's standard deviation of approximately 0.025 is measured from E4B repeated draws, not 31B. Do not silently transfer this estimate to 31B. Nevertheless, as an illustration only, if the 31B per-draw SD were also 0.025, comparing two independent three-draw means gives:
- standard error of the difference: sqrt(2 * 0.025^2 / 3) ≈ 0.0204;
- approximate 95% interval half-width: 1.96 * 0.0204 ≈ 0.040;
- approximate 80%-power detectable difference: about 0.057.
A 0.017 gap (one task on a 60-task public board) would therefore be far below reliable separation under that illustrative noise level. Actual 31B variance is unknown and must be measured, not assumed. Three draws per file also give a very imprecise variance estimate.

Decision recommendation: the pre-registered four-repeat Phase C can still be used to measure reproducibility, but do not describe a one-task difference as evidence that one file is superior. If the pre-registration is amended before the draws, use a statistically defensible tie-break: if the observed difference is not distinguishable from noise, prefer the simpler, more reproducible, better-audited artifact. On current evidence that is provisionally g31b001, because g31b004's reported 0.24 did not reproduce and no verified mechanism explains a hidden-set advantage. If the existing registration is not amended, execute it as written and report the limitation; do not silently replace the 0.017 rule after seeing results.

The private half decides the final rank. Tie-breaking should consider, in order:
1. reproducibility across identical-hash runs;
2. performance on held-out public tasks and across repositories;
3. robustness of patch generation and test execution;
4. total runtime and failure rate;
5. simplicity, auditability, and absence of brittle heuristics;
6. public leaderboard mean only as a final weak signal.
3.3 The missing high-value experiment: graph-assisted repository navigation
The review excludes graph tools, but the official harness explicitly provides them and the paper track itself encourages research on code graphs and graph reasoning. This is the strongest untested mechanism in the current plan. Do not assume graph tools improve the score; test a graph-first workflow as one isolated, pre-registered mechanism.

Experiment GEMMA-GRAPH-001 — hybrid lexical + semantic + graph localisation

Baseline: the exact current best 31B bundle, with its SHA recorded. Candidate: same model, base prompt, generation parameters, call budget, and patch policy; change only repository localisation/context retrieval.

For each issue:
1. Parse the issue into symptoms, expected behaviour, error messages, exception names, API names, affected inputs, and likely subsystem. Keep this concise; do not invent file names.
2. Use bounded lexical search for exact strings, identifiers, tests, and error text.
3. Call search_similar_code(query, k=10) using a discriminative issue summary. Merge those results with lexical hits; deduplicate by symbol/file.
4. Inspect the top candidate symbols and their source. Prefer evidence that matches the actual behaviour and call path over raw similarity score.
5. Call get_code_neighbors(node, edge_type=..., max_neighbors=...) for the strongest candidates only. Start with a small bound (for example 10–15 neighbours), and expand only when evidence warrants it.
6. Build a bounded get_code_subgraph(nodes) from the most relevant symbols. Do not dump a large unrelated graph into the model context.
7. Inspect callers, callees, shared state, validation, configuration, and nearby tests. Confirm that the proposed change belongs at the identified layer.
8. State one falsifiable patch hypothesis and the tests that should fail before the fix and pass after it.
9. Make the smallest coherent patch. Avoid refactors, formatting sweeps, and unrelated cleanup.
10. Run the narrowest relevant test first, then adjacent tests and a broader relevant suite if the remaining time allows.
11. Review the complete diff. Do not modify tests merely to make them pass. Do not remove assertions, weaken validation, or add special cases for public benchmark examples.
12. Submit the patch only after checking status, remaining budget, and the final diff.
Measure the mechanism, not just the final score:
- localization recall@5/10 against public gold-patch-touched symbols/files, using the gold patch only in offline analysis;
- number of files/symbols read before the first plausible hypothesis;
- tool calls per task, token/context volume if available, and wall time;
- pass rate, by repository and issue category;
- regression rate (baseline passed, candidate failed);
- paired task-level score difference and uncertainty.
Use the gold patch only in the offline evaluator/analysis script. It must never be made available to the submitted agent or copied into prompts, skills, or retrieval indexes.

Public-data evaluation: run the 129 public development tasks with identical harness settings. Compare the baseline and graph variant on the same tasks. Report each repository separately. The repository mix is highly imbalanced, so a single tiny repository subset cannot support a strong generalisation claim. Use repository-held-out stress tests where sample size makes them meaningful, and label small-sample results as exploratory. The hidden task repositories differ, so the goal is a generally useful navigation policy, not memorisation of the four public repositories.

Acceptance gate: do not consume a scarce Kaggle submission slot unless the candidate shows a repeatable improvement on the public development set, no severe per-repository regression, and fits the global 12-hour budget. A useful practical target is at least three additional passed public tasks out of 129 (about 2.3 percentage points), but this is an engineering gate, not proof of a statistically certain hidden-set gain. Repeat a controlled run or use paired bootstrap intervals before making a strong claim. If the mechanism improves localization but not task pass rate, inspect whether patch reasoning or test selection is the bottleneck before adding more retrieval.

Research basis: graph-based retrieval has shown gains for repository-level code completion in GraphCoder, and SWE-agent research demonstrates that agent-computer interface design can materially affect software-engineering agent performance. These papers justify testing retrieval/interface design; they do not prove a Kaggle score gain for this harness.
3.4 Call and runtime budget
The owner's observations are: 0 of 577 local E4B runs exceeded 480 seconds, and the 28-call cap binds mainly on loops. These observations do not establish that 480 seconds per task fits the total 12-hour evaluator budget. The review packet also records one submission per UTC day and one pending submission at a time; preserve that cadence in the experiment calendar and do not waste a submission while another is pending.

If there are approximately 120 hidden tasks, the unreserved average is only 43,200 seconds / 120 = 360 seconds per task, before setup. With a 10% global reserve, the working average is about 324 seconds. Recompute from the actual task count and setup budget. Do not set a 480-second limit on every task if that can exhaust the global budget before the last cases.
- Target approximately 22–24 tool calls per task in normal cases, leaving 4–6 calls of headroom below the observed 28-call cap.
- Do not loop on the same failing command. Change strategy after one diagnostic failure.
- Reserve global runtime for setup, slow repositories, test execution, and final patch submission.
- Use get_status at meaningful checkpoints, not in a polling loop.
- Inspect eval_config.yaml and the harness semantics before setting task timeout values.
- Profile mean, p90, worst-case, and total runtime across the actual public task set.
3.5 Model and agent-architecture experiments
Do not assume 31B is automatically best or that E4B cannot improve. But do not launch many model variants without a clear purpose.
- 31B: primary baseline and main prize candidate.
- 12B: untested intermediate candidate. It may provide a better accuracy/latency trade-off and can use additional reasoning turns or specialist sub-agents. Test only with a specific pre-registered comparison and only if it does not consume the small-model prize slot.
- E4B/E2B: needed for the separate small-model prize. E4B is the current measured candidate. E2B is not yet demonstrated in the review packet; test it only if the remaining time and slot budget justify one clean comparison.
- All agents/sub-agents in a single submission must use the same base model variant. Do not attempt to mix 31B and E4B agents in one bundle.
- Use ParallelAgent or specialist sub-agents only if a small controlled test shows an end-to-end gain. Parallel model calls do not imply parallel tool calls. Avoid agent swarms that increase context and tool usage without improving patch quality.
3.6 E4B decision
Current E4B evidence:
- combo50: 0.05, 0.05;
- budget-fit port: 0.05, 0.05, 0.03 (mean 0.043);
- B1: 0.05;
- B2: pending;
- safety-rules bundle: 0.06, but artifact hash is not recorded and it is excluded.
Do not use the unidentifiable safety-rules bundle as a final artefact unless its exact file and hash can be recovered from the authoritative run record. A score without an auditable artifact is not a valid candidate.

Honor GEMMA-20261112-002: if B1 and B2 are both below 0.10, do not run B3 and stop E4B prompt-porting. If the current registered post-B2 plan is executed, preserve its stated branch logic. Under the below-0.10 case, combo50 is the defensible E4B pick on current identifiable evidence because it has two identical-file draws at 0.05. Do not confuse the 0.10 signal bar with a guarantee of prize competitiveness; the reported small-model leader is 0.117.

A high-value small-model lever to test is not another prompt port: it is better use of inference-time reasoning and bounded specialist roles, especially graph localisation, test selection, and independent patch review. However, only retain it if a controlled E4B/E2B experiment shows a pass-rate increase at an acceptable global runtime and tool-call cost. The registered stop rule takes precedence over this suggestion; do not use it to justify an unregistered B3.
3.7 Submission artefact validation
Before every submission:
- check exact model variant and any adapters;
- verify submission.zip has agent.yaml at the root and follows the current HARNESS_README.md;
- validate ADK YAML, referenced prompts, tools, skills, and paths;
- check no unsupported external network call or runtime dependency;
- ensure no public gold patch, private test data, credentials, or unrelated files are bundled;
- check archive size and licenses;
- run a clean local unpack/build and the smallest supported harness smoke test;
- write SHA-256 to the register and compare it with the submitted artefact;
- record UTC submission time, submission identifier, and final result.
Keep the final two pick dates protected as in the owner's plan. Do not spend them on an unvalidated cosmetic change.

4. Name That LLM — statistical discipline and deployable scoring
4.1 Correct task framing
The official task is 18-way LLM authorship classification scored by balanced accuracy, the mean of the 18 class recalls. The official training set is reported as 2,699 passages from 150 prompts, and the hidden test has approximately 4,000 passages from prompts unseen during training. The competition notebook has a nine-hour CPU/GPU runtime limit and runs without internet during scoring. Re-check these facts against the live competition page and dataset before each release.

The owner's custom 360-passage work set and 1,080-passage R1 set are research datasets; do not confuse them with the full official competition training set. Record their provenance and exact prompt structure.
4.2 Review of current GLM scorer evidence
Current local results from the review packet:
- single-model likelihood: AUC 0.720, registered gate failed;
- two-scorer contrast: AUC 0.883 and three-label accuracy gain +0.25, with GLM-5.3 recall increasing from 0.05 to 0.60;
- the full balanced-accuracy delta was −0.011, with a confidence interval spanning zero. The registered rule required both the targeted metrics and non-decreasing balanced accuracy, so Step B failed.
Do not promote the scorer on AUC or three-label accuracy alone. AUC can be strong for a targeted one-vs-rest or subset task while macro recall across 18 labels gets worse. If a +0.25 recall gain occurred equally in exactly three labels and all other 15 class recalls were unchanged, its macro balanced-accuracy contribution would be only 3 * 0.25 / 18 = 0.0417; actual impact must be calculated from all 18 recalls and all induced losses.
4.3 Run R1 as registered, then report uncertainty properly
Run NTL-20261112-002 on the 1,080 new passages exactly as preregistered. The three conditions must all be tested on the new rows only:
- AUC at least 0.85 for GLM-5.3 or GLM-5.3-Flash;
- three-label accuracy gain at least +0.15;
- balanced accuracy not lower.
Do not change these gates after seeing R1. The result does not trigger a Kaggle submission; the pre-registration explicitly says no submission follows either way.

Add a statistical appendix without replacing the registered decision rule:
- confusion matrix and per-class precision/recall for all 18 labels;
- classwise recall deltas, not only pooled metrics;
- paired predictions from baseline and candidate on identical rows;
- a prompt-cluster bootstrap or grouped resampling interval for macro balanced-accuracy delta;
- a prompt-grouped interval for the three-label metric;
- sensitivity to class imbalance and prompt-group size;
- the number of independent prompts/groups, not just 1,080 rows.
A naïve reference calculation: with 60 independent examples per class and class recall near 0.5, the standard error of macro balanced accuracy is roughly sqrt(0.25 / (60 * 18)) ≈ 0.015, giving a rough 95% half-width near 0.03. This is only an illustrative IID calculation. If passages are correlated within prompts, row-wise confidence intervals will be too optimistic; resample at prompt/group level. If the R1 design does not record prompt IDs or prompt clusters, explicitly state that limitation and do not pretend that 1,080 rows are 1,080 independent units.

The phrase “balanced accuracy not lower” is not a sufficient population-level non-inferiority claim by itself. It is the registered point-estimate rule for R1, so preserve it for that test. For any follow-up R2, pre-register a practical non-inferiority margin and a one-sided clustered confidence bound, alongside an overall minimum worthwhile macro-BA gain and classwise guardrails. Do not retrofit that stricter rule into R1 after seeing results.
4.4 Cheapest credible path if R1 passes
Do not submit immediately. First determine whether the GLM-derived signal can be integrated into the strongest existing notebook within the nine-hour scoring ceiling.

Keep the 0.682 public notebook as the incumbent until a candidate beats it under a credible local protocol. The owner's LoRA models at 0.48–0.59 are not a reason to replace the stronger incumbent. The public board leader is a target, not a validation set.

Build the following offline pipeline:
1. Reproduce the incumbent's local predictions and notebook runtime.
2. Generate out-of-fold baseline predictions using GroupKFold or another split grouped by prompt_id. Never use random row splits for model selection.
3. Compute GLM likelihood features only on the validation fold for that fold's held-out prompts. Preserve an OOF feature table with passage ID, fold, prompt group, label, per-token normalised log-likelihood, and contrast features.
4. Test per-token NLL, length-normalised likelihood, GLM-5.3 versus GLM-5.3-Flash contrast, and class-specific residuals. Check that features are not merely exploiting text length, topic, prompt overlap, or tokenisation artefacts.
5. Fit a light meta-classifier/calibrator on OOF features, using class weighting or macro-BA-aware selection. The meta-model must never train on in-fold predictions for the same rows.
6. Test a two-stage compute gate: run the cheap incumbent model on every passage; invoke the expensive GLM scorers only for passages where the incumbent is uncertain or where OOF evidence shows a target-class confusion risk.
7. Choose the gate threshold only using OOF prompt-grouped validation. Report target-class recall at each scoring coverage level and the induced macro-BA change over all 18 classes.
8. Benchmark the exact hidden-test-sized workload (about 4,000 rows) or a representative sample, including model load, weight streaming, tokenisation, scoring, meta-inference, and parquet writing.
9. Re-run end-to-end offline with the exact Kaggle notebook environment and verify no internet dependency.
Runtime gate: the review packet estimates full GLM scoring needs 10+ GPU-hours, while the competition runtime cap is 9 hours. As currently estimated, full scoring is not deployable. Do not submit a notebook that exceeds the hard limit. Aim for measured end-to-end runtime of no more than about 8 hours, leaving a one-hour safety margin for environment variation. If a selective gate cannot achieve this while retaining a measurable grouped-CV improvement, do not include the full GLM model in the final inference path.
4.5 Prompt recovery and stylometric features: use as controlled experiments
Public GitHub work suggests several potentially useful features for unseen-prompt classification:
- raw character and word n-grams;
- function-word, word-shape, punctuation, typography, and sentence-structure views;
- recovering prompt groups through text similarity or a k-NN graph;
- subtracting group means (“prompt centring”) to emphasise author-specific residuals;
- log-odds verbal fingerprints and balanced linear classifiers.
The evidence is mixed. One public repository reports sizeable grouped-CV gains from prompt recovery, centring, and assignment. Another reports that Hungarian group assignment improved local grouped CV but was flat on the leaderboard; other public work shows pseudo-labelling or external data can hurt. Treat these as experiment hypotheses, not ground truth.

Run each as a separate ablation on the full official training data with strict prompt-grouped OOF evaluation. In particular:
- do not assume every hidden prompt has exactly one answer from each of the 18 models;
- do not enforce Hungarian one-of-each assignment unless the hidden test's group structure is supported by official data or verified by a robust, distribution-shift-tolerant method;
- test soft assignment and no-assignment alternatives;
- test prompt cluster uncertainty and false merges/splits;
- test class-prior robustness because the hidden class mix may differ from the training mix;
- do not add large volumes of synthetic or external passages unless their model version, prompt distribution, licence, deduplication, and domain match are evidenced.
Do not replace the best public notebook with a much weaker public GitHub implementation. Borrow one feature at a time and preserve the incumbent.
4.6 Notebook submission checks
The current competition materials report up to five submissions per day and two final selections. Confirm the live rule before acting, but do not use the daily quota as a reason to submit unvalidated variants.
- no internet access or remote model/API calls during scoring;
- attach all required model weights and datasets through allowed Kaggle inputs;
- verify the notebook works with the one-row interactive test file and the full hidden set;
- do not assume fixed /kaggle/input paths; discover the actual mount safely;
- verify all 18 labels exactly match the competition's valid labels;
- output submission.parquet with the required IDs and model labels, no missing/duplicate/extra IDs;
- perform a clean offline run and measure end-to-end runtime;
- record notebook hash, attached dataset versions, GPU-hours, peak VRAM, and final output hash.

5. Quantum circuit compilation — reopen only with a costed mechanism
5.1 Optimise the real objective
The official competition uses a geometric mean across three tasks. For DQI, the cost is:

R(epsilon_plus) * Q^2 * T

where Q is peak qubits, T is Toffoli count, and epsilon_plus is an upper confidence bound on decoder failure probability. Therefore:
- a lower Toffoli count can still lose if peak qubits or failure bound rise;
- reducing qubits has a squared effect in the DQI cost;
- a tiny failure-rate claim is not useful without the official sampling/evaluator procedure and a valid upper confidence bound;
- compare candidates using the exact official scorer, not a hand-written Toffoli-only proxy.
The current in-house M2 family has about 395k Toffolis for extraction plus conversion and an extract lower bound around 153k even with a free boundary term, above its 151k forward-stage gate. Treat that lower bound as specific to the current J-fraction/block-Möbius family, not a proof that all algorithms are impossible. Stop spending time on further local variations of that family unless a new derivation changes the bound.
5.2 Two concrete external research leads
Lead A — 889-qubit public DQI design. A recent Kaggle competition research post reports an 889-qubit DQI decoder with a DQI ratio around 59.57 and describes its approach as “projective extraction and reverse, rolling continuants and tail/head folds”. It was published in a public comparison and associated with the hengck23 iteration 014 artefact. This is particularly relevant to the owner's approximately 885-qubit target. Retrieve the actual notebook/dataset/circuit, inspect its licence and provenance, and reproduce it with the exact official verifier. Do not rely on the discussion summary alone.

Lead B — Anthropic/Andi Gu Reed–Solomon DQI decoder. The October 2026 work uses Berlekamp–Massey rather than extended Euclid for the 70-syndrome GF(2^12) problem and reconstructs much of the overwritten history to avoid storing it. The public andigu/uncompute repository reports approximately 4.4e5 Toffolis and 1,837 qubits for the complete Reed–Solomon DQI decoder. The BM recurrence rounds alone are reported around 141k Toffolis, but the full decoding path includes normalisation, evaluator, half-degree Euclid, scan, and reverse/uncompute stages. It therefore does not meet the owner's full forward-stage 151k gate as a drop-in complete design and is far above the 885-qubit target. Use it as a high-quality algorithmic and reversible-circuit reference, not as an already-solved answer.
5.3 Time-boxed DQI frontier audit
Experiment Q-DQI-FRONTIER-001 — reproduce, decompose, compare

Within a short, fixed feasibility window:
1. Pull the official competition metric implementation and verifier from the official competition data. Confirm exact input dimensions, correctness contract, allowed error/failure procedure, and prize eligibility.
2. Retrieve the 889Q hengck23 notebook and its associated public dataset/artifact using the Kaggle CLI or the official linked source. Record source URL, commit/version, licence, SHA-256, and all upstream dependencies.
3. Retrieve and inspect the andigu/uncompute dqi-reed-solomon task, including its evaluator and exact result files.
4. Inspect the 897Q somejoint decoder and the reported 888Q repair if the public artifacts are accessible. These provide useful comparison points, not automatic targets.
5. Reproduce each relevant candidate from source with the official verifier. A copied .kmb file alone is not a reproducible generator and does not satisfy the owner's stated prize-eligibility goal.
6. Decompose each design into forward extraction, conversion/evaluation, scan, cleanup/uncompute, and other stages. Record T, peak live Q, epsilon_plus, and official DQI cost for every stage/candidate.
7. Compare the project's 151k forward-stage budget against the actual complete forward path, not just the BM loop or one extraction subroutine.
8. Test any adaptation on classical GF(2^12) reference vectors, edge cases at the maximum supported error count, random valid syndromes, reversible round trips, and the official verifier. Use independent seeds and report the sample size behind failure bounds.
9. Produce a costed design note before writing a new algorithm. It must show how every stage can meet the Toffoli target and qubit target, identify the mathematical saving, and state what has been proven versus estimated.
Important target correction: 885 qubits should be treated as the current design target, not an isolated fetish. The reported 889Q public solution is only four qubits above it. Under the official Q^2*T term, a 889Q circuit may be preferable to an 885Q circuit if its verified T or epsilon_plus is sufficiently better. Calculate the actual full DQI objective; do not discard a better circuit merely for missing 885 by four qubits. If the owner's registered rule is a hard reopening gate at 885 and 151k, log a formal amendment before relaxing it.

Stop rule: if the 889Q and BM references do not provide a reproducible, prize-eligible route to an official-cost improvement and a credible under-budget forward path, close the DQI line again. Do not resume broad algorithm exploration based only on a paper's headline reduction or a competitor's summary.
5.4 Prize and deadline check
The official quantum competition lists a public mid-competition milestone prize on 20 November 2026, requiring the leading qualifying public entry/notebook to be public by the deadline. The owner's current portfolio is reported as not prize-eligible because it pins public circuits. Immediately inspect the current rules to determine what counts as an independently generated, reproducible, appropriately licensed submission. If there is no realistic way to build and publish a compliant competitive notebook before 20 November, do not sacrifice the Gemma work for a low-probability attempt. Continue toward the January entry/final dates under a fresh plan.
5.5 Licensing and reproducibility
- Check every circuit, notebook, dataset, and helper library licence before use.
- Preserve Apache-2.0 notices and source attribution where required.
- Record all reused components and the changes made.
- The submitted generator must build the circuit from allowed inputs; do not claim independent generation when merely pinning an existing public circuit.
- Validate the exact archive layout and circuit format against the live competition submission instructions.

6. Ranked work queue
Execute this queue in order, adjusting only when a new rule, verified result, or hard deadline requires it.
P0 — first session / first day
1. Audit all repositories, current branches, experiment register, pre-registrations, submission artefacts, and pending Kaggle submissions. Report any hash/result mismatch.
2. Verify live rules, dates, task counts, runtime limits, scoring metrics, and prize eligibility for all three competitions.
3. Set up the NTL R1 data validation and grouped-bootstrap reporting without changing the registered R1 rule.
4. Run a short quantum milestone eligibility/889Q-reproduction feasibility audit; decide by evidence whether the 20 November prize attempt is realistic.
5. Begin the Gemma graph-assisted navigation experiment design, using the exact current 31B bundle as baseline.
P1 — Gemma improvement
1. Reproduce the current baseline on the 129 public tasks and verify artifact hash.
2. Complete GEMMA-GRAPH-001 with paired task-level comparison and runtime accounting.
3. Audit top/current public Kaggle notebooks and relevant GitHub implementations for mechanisms not yet tested. Extract ideas; do not bulk-copy code.
4. Consider one controlled 12B or small-model inference-time-compute test only if a registered design and slot budget justify it.
5. Execute the existing B2/Phase C registered plan exactly unless formally amended before the result.
6. Select two final candidates based on robust local evidence, eligibility and measured reliability; protect the final dates.
P2 — Name That LLM
1. Execute R1 on 14 November as registered.
2. Report all 18 class recalls, prompt-group uncertainty, and the exact registered pass/fail decision.
3. If R1 passes, create a separate follow-up registration for OOF integration and selective GLM scoring; do not submit immediately.
4. Keep the 0.682 public notebook as incumbent until a candidate beats it on grouped validation and fits comfortably within the nine-hour scoring limit.
P3 — Quantum DQI
1. Retrieve and reproduce the 889Q projective-extraction candidate and Andi Gu BM reference.
2. Compare using official full DQI cost and correctness checks.
3. Continue only if there is a plausible, costed path to an improvement and the prize rules permit it.

7. Required deliverables from Claude Code
At the end of each meaningful work session, write or update:
1. reports/DECISION_MEMO_<date>.md — what was tested, what changed, evidence, decisions, and remaining uncertainty.
2. The existing experiment register — one row per experiment, preserving its schema and historical values.
3. reports/ARTIFACT_MANIFEST_<date>.md — SHA-256, source commit, data/config versions, environment, and output paths for all candidates.
4. A machine-readable result file for per-task, per-class, or per-circuit metrics where permitted.
5. A concise next-action list ranked by expected score impact, confidence, cost, and deadline.
Every recommendation must answer:
- What exact failure mode or score bottleneck does this address?
- What evidence says it is likely to matter on the hidden test?
- What is the smallest experiment that can falsify it?
- What compute and submission budget will it consume?
- What is the pass threshold and stop rule?
- What will be preserved if the experiment fails?
Do not report “topper strategy implemented” unless the relevant code is implemented, validated, and the measured outcome is shown. A plan is not an implementation; a passing unit test is not a competition score; a local score is not a public score; a public score is not a private score.

8. External research references
Use these as starting points and verify the current versions before relying on them.
Gemma 4 Developer Agent
- Official Kaggle competition page — evaluator, tool interface, 12-hour budget, submission format and deadline.
- Kaggle staff discussion: 12B, E4B and E2B variants — allowed variants, same-variant constraint, and comments on test-time compute and specialist/parallel agents.
- Kaggle official competition code page — inspect the latest public notebooks, their score, date, provenance and licence.
- GraphCoder, arXiv:2406.07003 — graph-guided coarse-to-fine repository retrieval; supports testing graph context, not assuming it transfers to this benchmark.
- GraphCoder, IEEE/ASE 2024 — peer-reviewed publication record and abstract.
- SWE-agent, NeurIPS 2024 — agent-computer interface design and its impact on repository-level software engineering.
Name That LLM
- Official Kaggle Name That LLM competition — official metric, rules, runtime and deadlines.
- jerrythomas/name-that-llm — prompt grouping, multiple stylistic views, centring and assignment; reproduce on the owner's validation protocol before adoption.
- satriadaffa/name-that-llm — grouped-CV results showing that group assignment and pseudo-labelling can behave differently from the public board.
- stewari1210/name-that-llm — a useful warning about prompt clusters, hidden prompt composition, and assignment assumptions.
Quantum DQI
- Official Google Quantum AI Verifiable Quantum Circuit Compilation competition — official task metric, zip layout, deadlines and prize rules.
- Kaggle discussion: recent public frontier and 889Q DQI — competitor/research summary of public DQI designs and the projective-extraction/rolling-continuants approach; verify against the actual artefacts.
- Kaggle discussion: DQI baseline and notebook — link to the reported hengck23 DQI notebook and its provenance notes.
- Anthropic: Designing more efficient quantum circuits with Claude — October 2026 Reed–Solomon DQI/Berlekamp–Massey research description.
- andigu/uncompute GitHub repository — circuit source, evaluator, task definitions and exact result artefacts for the paper.
- uncompute interactive project page — explanation and interactive view of the Reed–Solomon DQI decoder.

9. Final instruction
Work as though the competition is won by the team that makes the fewest unjustified decisions, not the team that runs the most experiments. Find the strongest mechanism, isolate it, verify it against the right data structure and metric, reproduce it, and spend the submission slot only when the evidence justifies it. Be ambitious about the target and ruthless about weak evidence.
