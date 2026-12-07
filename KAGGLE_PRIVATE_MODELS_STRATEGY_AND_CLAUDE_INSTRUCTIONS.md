# Kaggle Private Models Strategy & Claude Code Execution Instructions

**Projects:** Generalist Gaming Agent and Santa 2026 – The Elf Calculator  
**Prepared:** 2 December 2026  
**Purpose:** Use Kaggle Models and private Kaggle Datasets as a versioned research and inference asset layer, with Claude Code as the engineering orchestrator.  
**Financial constraint:** $0 API expenditure. No paid API calls, no billing activation, no paid-model fallback.

---

## 0. Executive decision

Do not treat Kaggle Private Models as a shortcut to first place. Treat them as a controlled, versioned asset store for models that we have inspected, adapted, trained and tested.

The two competitions need different model strategies:

1. **Generalist Gaming Agent:** highest model opportunity. Build a fast visual decision policy using a pretrained visual encoder, a task-specific action head, temporal information and compact cross-game memory. Use the private Kaggle Model registry to version our trained encoder/policy artefacts. The final evaluated agent must run offline, on one GPU, with no external inference service.
2. **Santa 2026:** primarily an exact symbolic search and optimisation problem. The most valuable private asset is likely a **private Kaggle Dataset** containing a verified per-puzzle programme portfolio, search traces and experiment results. A small learned ranker/value model may improve search ordering and algorithm selection, but must never replace the exact arithmetic solver or validator.

**Key distinction:** Kaggle Models store weights and inference assets. Kaggle Datasets store candidate solutions, trajectories, labels, experiment logs and other data. Do not force every artefact into the Models product.

The objective is not to maximise model size or the number of model assets. The objective is to improve the actual competition metric on reliable validation runs.

## 1. Verified platform and competition facts

### Kaggle Models

Kaggle Models is integrated with Kaggle Notebooks and Competitions. Models can be attached from the Notebook editor's Input panel. Kaggle documents `kagglehub.model_upload()` for uploading a model variation/version and `kagglehub.model_download()` for downloading a model. Kagglehub also documents that Kaggle notebook resources are attached and exposed in the notebook Input panel; private resources may require authentication. Private model versions can be imported by the owner or a user with collaborator access.

Useful official documentation:
- https://www.kaggle.com/docs/models
- https://www.kaggle.com/docs/notebooks
- https://github.com/Kaggle/kagglehub

### Generalist Gaming Agent

The official benchmark description says one agent plays 32 hidden real-time games across more than 10 genres, with four public practice games available. It receives screen images and a short game description/control instructions, acts through a fixed keyboard/mouse action set, and retains memory across games. Each game runs for 10 minutes; the benchmark score is the mean of the per-game scores. The competition requires one notebook that plays all 32 games offline on a single GPU. The official FAQ says decision models return a probability for each action rather than generating text.

Official references:
- https://generalistgaming.org/faq/
- https://generalistgaming.org/benchmark/
- https://generalistgaming.org/competition/
- https://www.kaggle.com/competitions/generalist-gaming-agent

Do not assume that a particular pretrained model, external gameplay corpus, online inference API, online package installation or online model download is permitted. Read the current full Kaggle Rules and starter notebook and record the exact applicable conditions before training or submitting. The public FAQ establishes the offline/single-GPU constraint but is not a substitute for the full competition rules.

### Santa 2026 – The Elf Calculator

The problem is to produce every target in each of 1,000 arithmetic puzzles using legal `+`, `-`, `*`, and exact `/` instructions, subject to register/value constraints. The score is the total number of instructions; lower is better. Every submitted programme must be valid. There is no public/private leaderboard split according to the published competition brief. The brief also describes conditions for external data, models and tools; confirm wording on the official Kaggle Rules page before depending on any external or privately sourced asset.

Official competition page:
- https://www.kaggle.com/competitions/santa-2026
- https://www.kaggle.com/competitions/santa-2026/rules

Supplementary contest brief (not a substitute for official rules):
- https://aicontest.info/contest/santa-2026/

A public community implementation reports maintaining programme pools in a private Kaggle Dataset and replay-validating them before merging. This is a useful architectural pattern, not proof that its code or data may be copied without checking provenance and licensing:
- https://github.com/yasumorishima/kaggle-competitions

---

## 2. What “private model” should mean in this project

Maintain three separate asset classes:

| Asset type | Purpose | Recommended Kaggle location |
|---|---|---|
| Pretrained or fine-tuned model weights | Visual encoder, policy head, small learned search ranker | Kaggle Models, private |
| Training/evaluation data | Gameplay frames/trajectories, labels, solver states, solution candidates, logs | Kaggle Datasets, private |
| Code and reproducible experiments | Solvers, training pipeline, validators, inference wrapper, reports | Git repository and versioned Kaggle Notebooks |

Private means access-controlled, not magically secret. Do not put credentials, API tokens, personal data, proprietary third-party data or material whose licence prohibits this use into model artefacts. A private model also does not automatically become accessible to a competition notebook or evaluator: prove access with the same account and the actual notebook execution path.

### Required model registry manifest

Every model version must include a `model_manifest.json` containing:

- `project`: `generalist_gaming_agent` or `santa_2026`
- `model_name`, `model_version`, Kaggle model handle and pinned version
- architecture and framework/version
- parameter count, file size, precision/quantisation and expected GPU memory
- input schema, output schema and preprocessing contract
- training data IDs/versions and data provenance
- pretrained checkpoint source, licence and attribution
- training code Git commit/hash and seed
- validation split definition and metrics
- inference latency and peak VRAM from the target Kaggle environment
- SHA-256 hashes for model files
- rules-compliance decision and reviewer/date
- known limitations and rollback version

Never consume a floating `latest` version in the final inference notebook. Pin the model version and verify hashes.

---

## 3. Generalist Gaming Agent: model plan

### 3.1 Strategy

Build a compact policy model, not a chat agent. The benchmark's action interface is a probability distribution over the allowed actions. A large generative model answering in natural language at every step is likely to add latency and operational complexity without matching the required interface.

Proposed architecture:

```text
Current frame ─┐
               ├─ Visual encoder ─┬─ current visual embedding ─┐
Previous frame ┘                  └─ motion/difference features ├─ temporal fusion
                                                                 │
Game description + controls ── compact text/feature encoder ─────┤
                                                                 │
Cross-game memory / recurrent state ─────────────────────────────┤
                                                                 ▼
                                                  compact policy/action head
                                                                 ▼
                                             logits for exact permitted action set
                                                                 ▼
                                                   probability distribution
```

The exact observation format, frame count, action vocabulary, action ordering and inference-call contract must come from the official starter harness. Do not hard-code assumptions based only on marketing diagrams or example action counts.

### 3.2 Kaggle model candidates to benchmark

Start with small, fast candidates. Do not load every encoder into the final notebook.

| Candidate | Potential role | Why test it | Main risk |
|---|---|---|---|
| MobileNetV3 small/large | Lightweight visual baseline | Fast feature extraction; useful latency/accuracy baseline | May miss fine spatial/game-state details |
| DINOv2 | Strong general-purpose visual representation | Self-supervised visual features may transfer to unfamiliar visual layouts | Base-sized ViT can be expensive; natural-image pretraining may not transfer directly to game UI/pixel art |
| SigLIP | Optional language-image representation | Could help align game descriptions with visual objects | Larger/slower; may be unnecessary when action policy only needs compact features |

Kaggle model references to inspect (verify exact variation, framework, licence, size and current accessibility before attaching):
- Meta DINOv2: https://www.kaggle.com/models/metaresearch/dinov2
- Keras DINOv2: https://www.kaggle.com/models/keras/dinov2
- Google MobileNet V3: https://www.kaggle.com/models/google/mobilenet-v3
- Keras MobileNetV3: https://www.kaggle.com/models/keras/mobilenetv3
- Keras SigLIP: https://www.kaggle.com/models/keras/siglip

Recommended sequence:
1. Train/evaluate a small randomly initialised CNN or MobileNetV3 policy baseline.
2. Test a frozen DINOv2 feature extractor with a trained policy head.
3. Fine-tune only if it beats the frozen encoder and fits the inference budget.
4. Evaluate temporal fusion and recurrent memory.
5. Test SigLIP only if it solves a specific observed failure, such as aligning unusual game descriptions with screen elements.
6. Keep only the best model and, at most, one fallback if the notebook resource limits permit.

Do not choose a model because it has more parameters, more Kaggle upvotes or an impressive model card. Choose it using held-out game performance and end-to-end inference measurements.

### 3.3 Training data and learning strategy

Build an auditable training corpus from sources that the official rules permit:

- The four official public practice games.
- Our own agent interaction traces generated against those games.
- Human or scripted demonstrations where allowed.
- Procedurally generated mini-games and synthetic visual/action environments, clearly labelled as synthetic.
- Additional public game environments only after confirming competition rules, data licences and no hidden-test contamination concerns.

Capture, at minimum:
- game identifier and source/provenance
- timestamp/step index
- current and previous frame (or the exact number of frames the harness provides)
- game description and controls
- action chosen and action-set index
- action duration/hold state if relevant to the harness
- visible score/progress cues, if present in the image
- episode outcome and evaluator score, where available in development
- policy version, random seed and environment version

Do not include privileged internal game state in policy inputs if the competition only permits screen-based input. Internal state may be used for development-time evaluation labels only if the rules permit and the submitted policy cannot access it.

Train and compare:
- Behaviour cloning from verified competent demonstrations.
- Self-supervised visual representation learning on permitted frames.
- Temporal prediction (predict the next frame embedding or motion direction).
- Action-effect learning (predict visual changes after an action).
- Reward/progress-aware action ranking where permissible labels exist.
- Small recurrent memory or explicit structured memory for within-game adaptation and cross-game transfer.

Four practice games alone are not sufficient evidence of generalisation across 10+ genres. Build synthetic/proxy training where allowed, use strict held-out environments, and avoid overfitting the four visible games.

### 3.4 Policy and memory design

The policy should consume:
- visual feature(s) from current and previous frame(s)
- a compact encoding of the natural-language game description and controls
- action history and action outcomes
- a small recurrent state or structured memory summary

The policy must emit a correctly normalised probability distribution over the exact action set expected by the harness. Assert shape, finite values, non-negativity and sum-to-one. Include a safe fallback distribution for runtime errors.

Memory should preserve reusable mechanics, not blindly copy game-specific action sequences. Candidate memory fields:
- inferred control mapping and movement response
- whether an action appears continuous or one-shot
- visual indicators of progress, danger, lives or reset state
- observed action-effect summaries
- strategy tried, duration and outcome
- estimated movement speed/turn rate/cooldown where inferable from frames
- confidence and last update time

Keep game-specific memory isolated from reusable cross-game skills. Prevent memory corruption between games. The model must not access hidden game data or score internals unavailable to the policy.

### 3.5 Evaluation matrix

Run comparable experiments on fixed seeds and held-out levels/environments where possible:

| Experiment | Comparison | Acceptance criterion |
|---|---|---|
| E0 | Starter/reference policy | Reproduce baseline first |
| E1 | MobileNetV3 vs small custom CNN | Better mean score or latency/score trade-off |
| E2 | Frozen DINOv2 vs MobileNetV3 | Better held-out performance within resource budget |
| E3 | Single frame vs temporal features | Improvement across more than one practice game |
| E4 | No memory vs recurrent/structured memory | Better transfer and fewer repeated failed strategies |
| E5 | Behaviour cloning vs action-effect/self-supervised additions | Reliable held-out improvement |
| E6 | Full candidate vs ablations | Identify which components actually contribute |
| E7 | Final notebook with internet disabled | Full end-to-end reproducibility |

Report:
- score per game and macro average
- mean, median and worst-game score
- confidence intervals or multi-seed spread where feasible
- inference latency distribution (median, p95, maximum)
- peak GPU memory and model file size
- runtime failures, NaNs, invalid action outputs and resets
- score by game family/visual style if available

Do not use the public leaderboard as the only validation signal. The hidden 28-game set is the real generalisation challenge.

### 3.6 Final notebook requirements

- One Kaggle notebook, one GPU, offline inference.
- Attach exact private/public Kaggle Model versions using the Notebook Input panel.
- Do not call Gemini, Claude, a hosted inference API, Hugging Face Hub, KaggleHub download endpoints or any other remote service during final evaluation.
- Do not attempt to install missing packages or download model weights at inference time.
- Load only from attached `/kaggle/input/...` artefacts or files included in the notebook output, with paths discovered and validated at runtime.
- Set offline flags for libraries that may otherwise attempt remote downloads, such as `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` when applicable, and use `local_files_only=True` where supported.
- Test from a clean notebook session with Internet disabled and only the explicitly attached inputs.
- Verify that private-model permissions work under the account and execution mode used for the submission. If private assets cannot be accessed by the actual submission run, use an allowed accessible model artifact or package the derived weights through a competition-permitted route.

---

## 4. Santa 2026: model and data plan

### 4.1 Do not make a language model the arithmetic solver

This is an exact programme optimisation task. An LLM can suggest algorithms or review code during research, but a deterministic solver and referee must establish correctness.

The main optimisation pipeline should remain symbolic:
- exact arithmetic and value-limit handling
- addition-chain and multiplication-chain search
- factoring and target decomposition
- shared-intermediate discovery across targets
- register lifetime/allocation optimisation
- candidate combination and programme scheduling
- beam search, branch-and-bound, CP-SAT or Large Neighbourhood Search where benchmarked
- portfolio selection: choose the shortest independently valid candidate for each puzzle

### 4.2 Most valuable private asset: verified solution portfolio

Create a private Kaggle Dataset for:
- best known valid programme for each puzzle
- all retained candidate programmes (not just the single best)
- source/provenance and licence information for each candidate
- independent validator output
- instruction count, runtime and algorithm family
- source code commit, generation seed and parameter configuration
- puzzle features and search metadata
- per-puzzle improvement history

Use a schema such as:

```json
{
  "puzzle_id": "scored_0001",
  "candidate_id": "solverA_seed17_0003",
  "program": [["+", 0, 1, 2]],
  "instruction_count": 1,
  "valid": true,
  "validator_version": "referee-1.2.0",
  "algorithm": "beam_search_v3",
  "source_commit": "<git-sha>",
  "seed": 17,
  "provenance": "own-generated",
  "licence": "not-applicable-own-work"
}
```

Store the archive as versioned Parquet/JSONL/CSV files in a private Kaggle Dataset. Never accept an external/public candidate without validating it against the exact official puzzle data and recording its source and licence. Keep the best candidate separate from the candidate pool so the pool can grow without risking a regression.

### 4.3 Small learned model: search policy/ranker

A learned model may be worthwhile as a search assistant, not as the correctness authority.

Possible roles:
1. **Puzzle-family classifier:** predict which solver/search configuration is likely to work best from puzzle structure.
2. **Candidate ranker:** rank legal candidate arithmetic operations or partial programmes by estimated path to all targets.
3. **Value estimator:** estimate remaining instruction cost from a search state to help beam search or branch-and-bound prioritise states.
4. **Parameter selector:** choose beam width, branching strategy, factoring strategy or search timeout based on puzzle features.

Generate training data from our own exact solvers and search traces:
- puzzle-level features (starting values, targets, target count, magnitude ratios, common factors, multiplicative relationships, value limit)
- partial state features (available values, remaining targets, register use, target distances, reusable factors/products)
- candidate action features (new values, factor coverage, target coverage, register/liveness cost)
- labels from solver outcomes (best final instruction count, improvement over current incumbent, or pairwise better/worse candidate)

Start with simple, small models:
- LightGBM/XGBoost or another permitted GBDT if available and licence-compliant
- small MLP or ranking model
- only consider a graph neural network if a simpler model demonstrably fails to capture relationships

Use family-aware or generation-seed-aware validation splits to prevent near-duplicate synthetic puzzles leaking across train and validation. Evaluate the ranker by downstream solver score and solve-time, not merely classification accuracy.

### 4.4 Private Kaggle Model assets for Santa

Only upload a learned ranker/value model if it materially improves the exact solver. Keep the solver code and solution archive separately versioned.

Suggested private Model artefact:
- `santa-search-ranker` (model page)
- variation `puzzle-state-ranker` (framework matching the trained model)
- variation `solver-configuration-selector` only if it proves useful

The final submitted CSV is still generated by the deterministic solver/portfolio merger. A neural model must never be allowed to emit unchecked instructions directly into the submission.

### 4.5 Santa validation gates

Every programme must pass two independent validators where practical:
- register semantics and source/destination range
- defined source-register checks
- legal operator check
- subtraction positivity
- exact division
- positive-integer invariant
- value-limit compliance for every intermediate result
- all targets produced
- instruction count and CSV schema
- exact 1,000 puzzle IDs, exactly once each

For every candidate, replay using an independent referee. Recompute the full score from the generated CSV. Reject any invalid candidate. Use the learned ranker only to choose search order; never to bypass validation.

---

## 5. Model lifecycle and Kaggle implementation

### 5.1 Development flow

1. Research model cards, licences, exact model variation, framework, size, source and permitted use.
2. Attach candidate public model(s) to a Kaggle development notebook through **Add Input**.
3. Benchmark them using the actual competition harness or a faithful local harness.
4. Train/fine-tune the best approach on permitted data.
5. Export a clean inference artefact (weights, config, tokenizer/preprocessor if needed, label/action map and manifest).
6. Upload a new version to the private Kaggle Model using `kagglehub.model_upload()` or the Kaggle UI.
7. Attach the exact version to the competition submission notebook through Add Input.
8. Verify local file paths, hashes, dependencies, model load and offline execution.
9. Pin the version in a final manifest and notebook.

Example upload pattern for a development notebook (replace placeholders only after creating the model page and variation):

```python
import kagglehub

model_handle = "<KAGGLE_USERNAME>/<MODEL_SLUG>/<FRAMEWORK>/<VARIATION_SLUG>"
local_model_dir = "/kaggle/working/exported_model"

# Upload a new version/variation to the Kaggle Model.
# Never print credentials or use a token embedded in source code.
kagglehub.model_upload(
    model_handle,
    local_model_dir,
    version_notes="validated model; see model_manifest.json",
)
```

This upload operation belongs in a development/training workflow, not in the final offline competition inference path.

### 5.2 Access and offline preflight

Kaggle documents that notebook resources are attached and visible in the Input panel. For private models, verify owner/collaborator access and the exact notebook execution context. Do not assume that private access automatically propagates to every team member, fork or evaluator.

In a preflight notebook:
- list all files under `/kaggle/input` recursively
- identify the expected model folder by manifest, not by a guessed path
- check required files and SHA-256 hashes
- load the model with remote downloads disabled
- run one inference example
- run a short end-to-end harness test with Internet disabled
- save a log that proves the model was loaded from an attached local input

Do not use an API download call in the final Generalist inference notebook. The official benchmark requires offline operation.

### 5.3 Versioning policy

- Every accepted model version is immutable.
- Pin a numeric Kaggle version in the submission manifest.
- Never update a version in place or depend on `latest`.
- Keep the previous best version for rollback.
- Record model hashes, training data version, code commit and evaluation report.
- Do not upload checkpoints, raw caches, API credentials, logs containing secrets or unnecessary training files.
- Keep a small final inference artefact; training checkpoints can stay in a separate private development asset.

---

## 6. Claude Code multi-agent work organisation

Claude Code is the orchestrator and implementation lead. Specialist agents must produce measurable deliverables and must not overwrite each other's work.

| Agent | Assignment | Mandatory output |
|---|---|---|
| Competition compliance auditor | Read current full rules, starter notebooks and data terms for both competitions | Rule matrix, allowed/prohibited inputs and sign-off blockers |
| Kaggle model researcher | Search Kaggle Models and inspect candidate model cards/variations | Model catalogue with licence, size, framework, source and value hypothesis |
| Artifact engineer | Create manifests, private model versions and private dataset schemas | Versioned artefact registry and offline load test |
| Gaming vision researcher | Benchmark MobileNetV3, DINOv2 and any justified alternative | Reproducible encoder comparison |
| Gaming policy researcher | Train action head, temporal fusion and memory experiments | Policy checkpoints and per-game metrics |
| Gaming evaluator/red team | Test unseen practice splits, failure recovery, latency and runtime safety | Failure analysis and adversarial test report |
| Santa symbolic solver | Improve exact search, programme combination and register scheduling | Valid candidate programme portfolio |
| Santa ML researcher | Train and test candidate ranker/value model | Ablation report demonstrating downstream score impact |
| Santa validator | Independently replay all programmes and audit submission schema | Signed validation summary and exact score |
| Integration/release engineer | Build the final notebook(s) and pin artefacts | Reproducible offline submission candidate |

All agents must write results to a common experiment ledger. No model or algorithm is accepted merely because an agent claims it is better.

---

## 7. Mandatory experiment ledger

Store one row per experiment with:

- experiment ID and UTC timestamp
- competition and task
- Git commit and notebook version
- Kaggle Model handle/version and checksum (if used)
- dataset version and data provenance
- random seed and hyperparameters
- train/validation/test split definition
- baseline and candidate metrics
- runtime, latency, memory and model size
- rules review status
- failure notes
- accepted/rejected decision and reviewer

For Generalist, record score by practice game, mean, variance, latency and VRAM. For Santa, record the exact total score and per-puzzle instruction counts, validity and runtime.

---

## 8. Zero-cost API and execution policy

This extends the existing FREE-ONLY policy:

- Maximum Gemini/OpenAI/other API spend: **$0.00**.
- No paid APIs, paid model endpoints, credits, auto-upgrades, billing activation or paid fallbacks.
- Gemini may be used only when an explicitly free model and free quota are available, and only during development/research where the competition rules permit it.
- When free quota is exhausted or pricing/free status is uncertain, stop API calls. Continue with Claude Code/local compute and existing artefacts.
- No external API calls in the final Generalist inference notebook.
- No API credentials in Git, notebooks, model weights, logs or output artefacts.
- Do not use a second key or project to evade provider quota limits.
- Kaggle compute usage must be logged; do not launch unbounded experiments or use a GPU merely to run CPU-suitable Santa search.

---

## 9. Phased execution roadmap

### Phase 0 — Compliance and environment audit

- Inspect both current Kaggle competition Rules pages and starter notebooks.
- Confirm model/pretrained-weight rules, allowed external data, licence obligations, offline requirements, notebook runtime limits, GPU/CPU availability, submission format and deadline.
- Inspect the user's existing Kaggle Model/Dataset assets and available versions; do not publish or change visibility without approval.
- Inventory local hardware and Kaggle quota. Avoid assuming prior compute quotas remain available.

**Exit gate:** A written rules matrix and environment report. No training or model upload until blockers are identified.

### Phase 1 — Model and data reconnaissance

- Catalogue Kaggle models listed above and any better candidates surfaced in the competition Models tab.
- Benchmark model loading, file sizes, inference latency and licence status.
- Inspect public Generalist notebooks and the official starter harness.
- Inspect leading Santa approaches and build an internally verified baseline candidate pool.

**Exit gate:** A short list of models worth testing and a reproducible baseline for each competition.

### Phase 2 — Generalist baseline and model training

- Build a no-frills policy baseline first.
- Run MobileNetV3 and DINOv2 feature experiments.
- Add temporal fusion, game-description features and memory one at a time.
- Create permitted trajectory/label datasets and train the policy.
- Run held-out tests and collect latency/memory measurements.

**Exit gate:** At least one reproducible improvement against baseline on held-out practice tasks, with no invalid action outputs.

### Phase 3 — Santa solver and learned search guidance

- Strengthen deterministic search and candidate portfolio first.
- Store every verified candidate and provenance record in a private dataset.
- Generate search-state training data from our own solvers.
- Train a small candidate ranker and evaluate solver score/time with and without it.

**Exit gate:** Ranker improves the exact solver's total candidate score or solve-time without causing validity regressions. Otherwise reject it.

### Phase 4 — Private model packaging and notebook integration

- Upload only useful trained assets as new private Kaggle Model versions.
- Pin version numbers and hashes.
- Attach exact versions to final competition notebook(s).
- Run the final notebook with Internet disabled and only intended input artefacts.

**Exit gate:** Complete clean-room run with all weights loaded locally, no remote calls, and reproducible metrics.

### Phase 5 — Release and leaderboard discipline

- Submit only after full validation.
- Change one major variable per experiment.
- Track public score but do not overfit to it.
- Preserve the best-known submission and its artefacts.
- Do not make last-minute unvalidated changes.

---

## 10. Complete instruction for Claude Code

Paste the following instruction into Claude Code after placing this document in the project workspace.

```text
You are the lead ML research engineer and Kaggle execution orchestrator for two independent competitions:
1. Generalist Gaming Agent
2. Santa 2026 – The Elf Calculator

Read this entire file before taking action. Also read the existing FREE-ONLY master plan and reconcile the two documents. This file adds the Kaggle Models/private Datasets workstream; it does not cancel any previous validation or zero-cost requirements.

PRIMARY OBJECTIVE
Build the strongest reproducible, rules-compliant solutions possible. Do not promise first place. Maximise measured competition performance through validated experiments, not model size, agent count or unverified claims.

NON-NEGOTIABLES
- Total external API spend must remain exactly $0.00.
- Never enable billing, consume credits, choose a paid API model, use a paid fallback or evade quotas with extra keys/projects.
- Do not expose Kaggle/Gemini/other secrets in code, terminal output, logs, notebook output or Git.
- No network/API inference in the final Generalist notebook. It must run offline on one GPU.
- Read the current official Rules and starter notebook before deciding which pretrained weights, training data, external models or private assets may be used.
- Do not assume Kaggle private model permissions automatically work in the competition notebook. Prove access and offline loading.
- Keep Kaggle Models (weights) separate from Kaggle Datasets (training data, trajectories, programme pools and logs).
- Do not publish a private Model or Dataset, change visibility, grant collaborators, or overwrite an existing artefact without my explicit approval.
- Do not submit a competition entry without my explicit approval.
- Never accept LLM-generated code, arithmetic programmes or policy outputs without deterministic tests.

FIRST TASK: AUDIT ONLY
1. Inspect the current workspace and identify the existing two competition projects, previous master plans, starter notebooks, code, notebooks and local results.
2. Inspect the Kaggle Models and Datasets assets I already own or can access, without printing credentials or changing permissions.
3. Inspect Kaggle notebook and compute constraints and determine whether the account can attach private model versions to a competition notebook.
4. Read the full, current official rules for both competitions and produce an exact rule matrix.
5. Search Kaggle Models for MobileNetV3, DINOv2, SigLIP and other relevant small visual encoders. Record the exact handle, framework, variation/version, licence, file size, model size, input requirements and whether the notebook can use the model offline.
6. Inspect the Generalist public practice environment and starter harness. Record exact observation tensors, frame count/order, game-description representation, action list/order, state persistence interface, timing contract and allowed file layout. Do not infer these from marketing examples.
7. Inspect Santa's puzzle data, current baseline and leading public algorithms. Build or run an exact independent validator before integrating any candidate programme pool.
8. Return a report with verified facts, assumptions, blockers, baseline results and proposed experiments. Do not upload models, modify visibility, train expensive models or submit at this stage.

AFTER AUDIT APPROVAL: GENERALIST WORKSTREAM
A. Establish a working baseline and reproduce its results.
B. Benchmark a lightweight CNN/MobileNetV3 baseline against DINOv2 feature extraction. Consider SigLIP only if a measured gap warrants it.
C. Build an action policy that consumes the exact official harness inputs and emits a valid probability distribution over the exact action set.
D. Test temporal features, game-description/control encoding, action-effect prediction and compact cross-game memory independently.
E. Train only on data the official rules permit. Keep any privileged evaluator state out of policy inputs. Do not use hidden game data or infer hidden identities.
F. Use leave-one-game/environment-out validation and multiple seeds where feasible. Report per-game metrics, not just the average.
G. Profile end-to-end inference latency, p95 latency, peak GPU memory, model size and failure rate.
H. Package the chosen policy weights, preprocessing, action map, config and manifest as a pinned private Kaggle Model version only after it demonstrates value.
I. Attach the exact version to the final notebook. Disable internet and verify all model files load locally from attached `/kaggle/input` artefacts. No model downloads, hosted APIs or package installation at inference time.
J. Preserve a rollback version and prove a clean-room offline run.

AFTER AUDIT APPROVAL: SANTA WORKSTREAM
A. Prioritise exact symbolic search and a verified per-puzzle candidate portfolio.
B. Store the programme pool and traces in a private, versioned Kaggle Dataset; do not call this a Kaggle Model.
C. Record source/provenance/licence for all imported public candidates.
D. Build deterministic solvers and independent replay validators first.
E. Generate machine-learning training data from our own verified search traces.
F. Test a small learned puzzle-family selector, operation ranker or search-state value estimator. Compare the solver with and without the model using identical puzzles, seeds and time budgets.
G. Reject any model that does not improve exact total instruction count, solve-time or both without reducing validity.
H. The model must only guide search ordering/algorithm choice. It must never bypass arithmetic checks or emit unchecked programmes directly into the final CSV.
I. Independently validate every puzzle, all 1,000 IDs, register constraints, value limits, exact divisions, target coverage, CSV schema and total score.

MODEL REGISTRY
For every candidate model, create a manifest with source, licence, training data version, code commit, seed, framework, architecture, model size, file size, precision, input/output contract, Kaggle handle/version, checksums, validation score, latency, VRAM, rules status and limitations.
Use immutable pinned versions. Never use `latest` for final inference. Never upload credentials, transient caches or unnecessary training files.

EXPERIMENT DISCIPLINE
- Maintain a machine-readable experiment ledger.
- Establish baselines before enhancements.
- Change one major variable at a time.
- Use fixed seeds and reproducible splits.
- Include ablations; explain why every accepted component contributes.
- Run tests in a fresh process and, for Generalist, without internet.
- Keep best-known artefacts immutable and enable rollback.
- Report negative results honestly.

AGENT COORDINATION
Use specialist agents for compliance, model research, artifact engineering, Generalist vision/policy, Santa symbolic search, Santa learned heuristics, evaluation and integration. Give each agent a bounded workstream and require concrete files/metrics. Do not let multiple agents edit the same central module simultaneously. The orchestrator owns merges and release decisions.

DELIVERABLES
1. Official rules and resource audit.
2. Kaggle Models/Datasets inventory.
3. Candidate model catalogue with licenses and offline status.
4. Reproduced baseline metrics for both competitions.
5. Generalist training, policy, memory and inference pipeline.
6. Santa exact solver, private candidate portfolio and optional learned search ranker.
7. Versioned manifests and reproducible model artefacts.
8. Experiment ledger and ablation reports.
9. Final offline notebook validation report for Generalist.
10. Full Santa independent validation and submission report.
11. Clear recommendation on which model assets to retain, reject or roll back.

Start with the audit. Do not skip ahead to model training or submission.
```

---

## 11. Research references

1. Kaggle Models documentation — https://www.kaggle.com/docs/models
2. Kaggle Notebooks documentation — https://www.kaggle.com/docs/notebooks
3. Kagglehub repository and model upload/download examples — https://github.com/Kaggle/kagglehub
4. Generalist Gaming Agents FAQ — https://generalistgaming.org/faq/
5. Generalist Gaming Agents benchmark — https://generalistgaming.org/benchmark/
6. Generalist Gaming Agent Kaggle competition — https://www.kaggle.com/competitions/generalist-gaming-agent
7. Santa 2026 Kaggle competition — https://www.kaggle.com/competitions/santa-2026
8. DINOv2 on Kaggle — https://www.kaggle.com/models/metaresearch/dinov2
9. MobileNetV3 on Kaggle — https://www.kaggle.com/models/keras/mobilenetv3
10. SigLIP on Kaggle — https://www.kaggle.com/models/keras/siglip

**Final principle:** private model assets are useful only when they create a measurable improvement, can be loaded under the competition's actual rules, and can be reproduced offline where required. Correctness, generalisation, latency and reproducibility outrank model size.
