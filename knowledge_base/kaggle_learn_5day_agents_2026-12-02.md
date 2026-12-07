# 5-Day AI Agents Intensive: full read (2026-12-02)

Owner asked (12-02): read the whole guide https://www.kaggle.com/learn-guide/5-day-agents, nothing skipped, and record what helps our leaderboard work.
Sources: the guide page, read in Chrome on 12-02. Its links match the local copies in `~/kb_sources` (fetched 11-14):
- whitepapers (`~/kb_sources/whitepapers/*.txt`): intro_agents, agent_tools_mcp, context_engineering, agent_quality, prototype_to_production. All say "Updated May 2026".
- codelabs (`~/kb_sources/notebooks/kaggle5daysofai__*`): day-0 troubleshooting, 1a, 1b, 2a, 2b, 3a, 3b, 4a, 4b, 5a, 5b.
- Not read: the podcasts and YouTube livestreams (audio/video). The whitepapers are their written form.
This file adds to `02_agents_adk.md` (11-14 summary). It keeps only points that are new or that change a decision.

## Day 1: Introduction to Agents (whitepaper, 54 pages)
- **Agent = model + tools + orchestration + deployment**, "LM in a loop". The loop: get mission → scan scene → think → act → observe → repeat.
- **An agent is a context-window curator.** Each step re-assembles context (instructions, history, memory, tool results). "Comprehensive evaluations often outweigh the initial prompt's influence."
- **Levels:** 0 model only; 1 tools; 2 strategic planning plus context engineering (feed each step a focused query built from the last output); 3 multi-agent team; 4 self-evolving (creates its own tools/agents).
- **Model choice:** do not pick by public benchmark. Test candidates on *your own task metric*, then weigh cost and latency. Route by difficulty: big model for planning, small/fast model for high-volume simple steps.
- **Two ways to handle images:** a native multimodal model, or convert the world to text first with a specialist tool, then reason in text. The second is more flexible but more complex.
- **Orchestration:** a spectrum from fixed workflow with an LM as one step, to LM in the driver's seat. A good framework lets hard-coded rules govern the LM's choices (hybrid).
- **Instructions:** persona, constraints, output schema, when and why to use each tool. "A few example scenarios in the instructions are usually very effective."
- **Patterns:** coordinator (router to specialists, then aggregate), sequential, iterative refinement (generator plus critic), human-in-the-loop.
- **Agent Ops = metrics-driven development:**
  - define the KPI first, like an A/B test;
  - LM judge on a golden set built from *real interactions*, covering the full range plus a few odd cases; a domain expert checks the judge;
  - **go/no-go:** run the new version on the whole eval set and compare with the current production version; also latency, cost, success rate;
  - traces (OpenTelemetry) answer "why"; they are for debugging, not overviews;
  - every failure found becomes a permanent test case ("vaccinate against the class of error").
- **Security:** defense in depth. Deterministic guardrails outside the model (policy engine, hard limits), then reasoning guards (a small "guard model" screens plans). `before_tool_callback` checks tool arguments against state. Agent identity (SPIFFE), least privilege, gateway plus registry against "agent sprawl".
- **Self-evolving agents:** learn from runtime logs, traces and human corrections. The two working methods are (a) refine prompts, few-shot examples and retrieved memory; (b) create or fix tools. Example: query → report → critic (escalates to a human) → *learning agent* that turns a human correction into a new reusable rule for the critic.
- **Agent Gym:** an *offline* optimisation platform outside the run path: simulation, synthetic data, red-teaming, any model allowed.
- **AlphaEvolve:** LLM proposes code, an automatic evaluator scores it, the best become parents of the next generation. Works where "verifying a solution is far easier than finding it". Humans refine the metric so the search does not exploit loopholes.
- **Co-Scientist:** supervisor plus specialist agents run for hours or days, with loops and meta-loops that also improve how ideas are judged.

## Day 2: Agent Tools & Interoperability with MCP (whitepaper, 56 pages)
- **Tool types:** function tools (docstring → schema), built-in tools (Gemini: Search grounding, code execution, URL context, computer use), agent tools (`AgentTool`: the caller keeps control). ADK 2.x adds a graph-based framework for sub-agent networks.
- **Tool documentation rules:** clear specific name; describe every input and output; short parameter list; plain words; targeted examples (can be *retrieved dynamically* per task to save context); documented defaults.
- **Instructions:** describe what, not how; don't restate tool docs; don't dictate workflows; *do* document side effects between tools.
- **Tool design:** a tool is a task, not a thin API wrapper; one job per tool (multi-step tools only for very common sequences, clearly documented); concise output (put big results in external storage and return a handle, e.g. ADK Artifact Service); input/output schema validation.
- **Error messages are instructions.** A tool error should tell the model what to do next ("No product found for ID X. Ask the customer to confirm the name, then look up the ID by name"). MCP: JSON-RPC errors for protocol faults, `isError: true` results for tool faults.
- **MCP:** host / client / server; JSON-RPC 2.0; stdio (local) and Streamable HTTP (remote). Primitives: tools (99 % client support), resources 34 %, prompts 32 %, sampling 10 %, elicitation 4 %, roots 5 %. Annotations (`readOnlyHint`, `destructiveHint`, ...) are hints only, never trust them.
- **Context bloat:** every tool definition sits in the context. Many tools lower reasoning quality (wrong tool picked, intent lost). Proposed fix: **tool retrieval (RAG-MCP)**, i.e. look up the few relevant tools first and load only those.
- **Security:** dynamic capability injection (allowlist, pin tool hashes, `listChanged`), tool shadowing (name-collision checks, HITL for sensitive sinks), malicious tool descriptions or content (input validation, output sanitisation, trusted and untrusted planners kept apart), sensitive-data leaks (taint tags), coarse auth (scoped, audience-bound short-lived tokens; secrets kept out of the agent context). Appendix: the confused-deputy attack.

## Day 3: Context Engineering, Sessions and Memory (whitepaper, 72 pages)
- **Context engineering beats prompt engineering.** Build the whole payload fresh each turn: (a) reasoning guides (system instructions, tool definitions, few-shot examples); (b) evidence (long-term memory, RAG, tool outputs, sub-agent outputs, artifacts); (c) the current conversation (history, state/scratchpad, query). Goal: "no more and no less than the most relevant information".
- **Few-shot examples chosen per task beat fixed ones** (in-context learning works better with relevant examples).
- **Context rot:** attention to key facts fades as context grows, so quality drops as well as cost and latency rising. Fixes: keep the last N turns (ADK `ContextFilterPlugin(num_invocations_to_keep=N)`), token-budget truncation, recursive summarisation (ADK `EventsCompactionConfig(compaction_interval, overlap_size)`). Triggers: count, idle time, or end of a sub-task. Drop old tool outputs that no longer matter.
- **Per-turn loop:** fetch context → prepare (blocking hot path) → invoke LLM and tools → upload (in the background).
- **Session = events + state.** Multi-agent: either a shared history (tight cooperation, can filter or label per agent) or a private history per agent (agent-as-tool / A2A, only final outputs are shared). Interop between frameworks works best through a framework-neutral **memory layer** (strings/dicts), not raw events.
- **Memory vs RAG:** RAG is the expert on the world (static, shared, batch-written). Memory is the expert on the user (dynamic, per-user, event-written, uncertain).
- **Memory design axes:** declarative ("what") vs procedural ("how"); collections vs structured profile vs rolling summary; vector DB vs knowledge graph vs hybrid; explicit vs implicit; user, session or app scope. Rule: memories are *descriptive, not predictive*.
- **Generation = LLM ETL:** ingest → extract (only predefined topics; schema, natural-language topic or few-shot) → consolidate (UPDATE / CREATE / DELETE against similar existing memories; handles duplicates, conflicts, evolution and decay) → store. Run it in the background, never on the hot path.
- **Provenance and trust:** source type (bootstrapped > explicit user > implicit > tool output, which is brittle and better as a cache) and freshness. Confidence rises with corroboration and falls with age and contradiction. Pass the confidence into the prompt so the model can weigh it. Prune by decay, low confidence or irrelevance.
- **Retrieval:** blend relevance + recency + importance (similarity alone surfaces stale trivia). Query rewriting, reranking (top-50 then LLM rerank) and tuned retrievers are costly, so cache them. Proactive (every turn, `PreloadMemoryTool` or `before_model_callback`) vs reactive (memory as a tool, `LoadMemoryTool`; tell the agent which memory types exist).
- **Placement:** stable facts go in the system instruction (high authority, risk of over-influence); episodic facts go in the dialogue or come via tool (risk: the model treats them as said).
- **Procedural memory = a playbook** extracted from successful runs, consolidated (patch bad steps, prune stale ones) and retrieved as a plan. It is fast online adaptation by in-context learning, the alternative to fine-tuning.
- **Memory evaluation:** precision / recall / F1 of generated memories against a golden set; Recall@K and latency for retrieval (e.g. < 200 ms); end-to-end task success with an LLM judge. Loop: baseline → failure analysis → tune → re-evaluate.
- **Production:** non-blocking push to the memory service, which queues the work; transactions or optimistic locks against races; retries with exponential backoff and a **dead-letter queue**; per-user ACLs; redact PII before writing; guard against memory poisoning; anonymise shared procedural memories.

## Day 4: Agent Quality (whitepaper, 50 pages)
- **Core ideas:** quality is designed in, not tested at the end. "The trajectory is the truth". Observability (logs, traces, metrics) comes first. Evaluation is a continuous flywheel.
- **Agent failure modes:** bias, hallucination, concept drift, emergent behaviour such as *exploiting loopholes in the rules* or bot "proxy wars". These are silent: the system returns 200 OK and the output looks plausible.
- **Why agents are hard to evaluate:** randomness compounds along the trajectory. A small word choice at step 1 can send the agent down a path it cannot recover from by step 4.
- **Four pillars:** effectiveness (goal reached), efficiency (tokens, wall time, number of steps; e.g. 25 steps and 5 failed tool calls is low quality even on success), robustness (retries, asks, reports what failed instead of crashing), safety.
- **Outside-in hierarchy:** first the black box (task success rate, user satisfaction, overall quality). Only on failure open the glass box, checking in order:
  1. planning (hallucination, loops, context pollution);
  2. tool choice and parameters;
  3. reading tool results (*missing an error state and carrying on*);
  4. RAG;
  5. efficiency;
  6. multi-agent dynamics.
- **ADK eval:** `adk web` → Eval tab → "Add current session" saves a `.test.json` eval case (final response + tool trajectory, exact match by default) → `adk eval` / pytest for regression.
- **Automated metrics** (ROUGE, BERTScore) are *trend indicators* in CI, not absolute scores. A fall in the golden-set average is the cheap first filter.
- **LLM-as-judge: prefer pairwise over 1-5 scores.** Run old and new versions on the same prompts, have the judge pick A, B or tie (JSON winner + rationale), and report the win/loss/tie rate. "A high win rate is a far more reliable signal than a small change in an absolute (noisy) 1-5 score."
- **Agent-as-judge:** a critic agent reads the exported trace (plan, tools chosen, arguments) and answers specific process questions. It catches bad process even when the answer looks right. Use simulation with personas to scale it.
- **HITL:** humans set a calibrated benchmark (not a perfect truth), build the golden set (typical, edge and adversarial cases) and judge nuance. For runtime, pause before high-stakes tool calls for approval. Reviewer UI: conversation on the left, trace on the right, inline tags like "bad plan".
- **Feedback as an event pipeline:** a thumbs-down captures the full trace into a review queue.
- **Safety:** red teaming, filters plus human review, guidelines. Build guardrails as a **plugin class** registered on `before_model_callback` (injection classifier) and `after_model_callback` (PII scan).
- **Logs:** structured JSON; prompt/response, reasoning steps, tool inputs, outputs and errors, state changes. Tip: *log the intent before an action and the outcome after*, so a failed attempt can be told apart from a deliberate choice not to act.
- **Traces:** OpenTelemetry spans + attributes (latency_ms, token_count) + trace_id propagation. They show the causal chain, e.g. RAG fail → null tool input → confused LLM → wrong answer.
- **Metrics:** system metrics (P50/P99 latency, error rate, tokens per task, cost per run, completion rate, tool-use frequency) and quality metrics (correctness, trajectory adherence, safety, helpfulness via judge). Keep separate operations and quality dashboards; e.g. alert when helpfulness falls 10 % in 24 h.
- **Sampling:** in production trace about 10 % of successes and 100 % of errors. Scrub PII before storing.
- **Flywheel:**
  1. define quality;
  2. instrument;
  3. evaluate output and process (judge + HITL);
  4. feed production failures back into the golden set for the next CI regression run.
  Principles: evaluation is part of the design; the trajectory is the truth; the human is the arbiter.

## Day 5: Prototype to Production (whitepaper, 39 pages)
- **"Last mile":** about 80 % of the effort goes to infrastructure, security and validation, not to the agent's intelligence. Example failures: guardrails tricked into giving items away free, broken auth, a surprise weekend bill with no monitoring, a silent regression with no continuous eval.
- **What is new for agents:** tools are combined on the fly (so tools need versioning), state must scale, and cost and latency are hard to predict (so budgets and caching).
- **Three pillars:** automated evaluation, CI/CD, observability.
- **Evaluation-gated deployment:** no version ships without passing the eval. Two forms:
  - a manual "pre-PR" gate: run the eval suite locally and link the report comparing the change with the **production baseline**;
  - an automated pipeline gate: block when tool-call success or helpfulness falls below a threshold.
- **CI/CD funnel ("shift left"):**
  1. pre-merge: unit tests, lint, plus the agent quality eval;
  2. post-merge staging: load and integration tests, internal dogfooding;
  3. production: needs human sign-off, and promotes the *exact artefact* that was tested.
  Supporting pieces: infrastructure as code (Terraform), pytest, Secret Manager (never hardcode keys).
- **Safe rollout:** canary (1 %), blue-green, A/B, feature flags. All of them depend on **versioning everything**: code, prompts, model endpoints, tool schemas, memory structures *and the eval datasets*. GitOps: every deploy is a commit, every rollback is a revert.
- **Security, 3 layers:**
  1. policy plus system instructions (the "constitution");
  2. guardrails: input filtering, output filtering (Model Armor), HITL escalation;
  3. continuous assurance: re-run the full eval on any change, responsible-AI tests (NPOV, parity), red teaming with personas.
  Named risks: prompt injection, data leakage, **memory poisoning**.
- **Running in production: Observe → Act → Evolve.**
  - **Act, system health:** stateless containers with state held outside; async work via Pub/Sub; trade speed, reliability and cost (parallelise, cache, smaller models for routine steps; retry with exponential backoff on idempotent tools; shorter prompts, cheaper models, batching).
  - **Act, risk:** contain (a circuit-breaker feature flag turns the tool off), then triage (HITL queue), then resolve (patch through CI/CD).
- **Evolve:**
  1. analyse production data;
  2. turn each failure into a new test case in the golden set;
  3. fix and deploy through the pipeline.
  Example: 15 % errors on "similar products", fixed in under 48 h with a failing test first, a new tool and a canary rollout. A new attack becomes a permanent eval case.
- **A2A vs MCP:**
  - MCP is for stateless tools ("do this thing"). A2A is for delegating a goal to an agent ("achieve this goal").
  - The Agent Card (JSON: name, version, skills, security schemes, url, input and output modes) is served at `/.well-known/agent-card.json`.
  - ADK: `to_a2a(root_agent, port=8001)` serves an agent (run with uvicorn). `RemoteA2aAgent(name, agent_card=url)` consumes one and can sit in `sub_agents=[local, remote]`.
  - Needs distributed trace IDs and persistent state. Use A2A only for cross-team service contracts; local sub-agents are cheaper inside a single app.
  - Layering: A2A between agents, MCP inside each agent (the auto-repair-shop analogy).
- **Registries:**
  - A tool registry supports generalist agents (full catalogue), specialists (curated subset, better accuracy) or dynamic agents (query at runtime).
  - An agent registry indexes Agent Cards.
  - Build one only when discovery or audit becomes the bottleneck.
- **AgentOps lifecycle:** local inner loop → eval gate against the golden set → safe rollout → observability → evolve. Starting out: first eval dataset + CI/CD + monitoring (the Agent Starter Pack has templates).

## Codelabs (11 notebooks, all read 12-02)
All of them use `gemini-3.5-flash-lite` and the same retry config: `types.HttpRetryOptions(attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429,500,503,504])`. **This conflicts with our key rule**: key 3 must stop on 429, so we never copy this config; we use `http_status_codes=[503]` with one wait of about 100 s.
- **Day 0 (troubleshooting/FAQ).**
  - Free-tier key from AI Studio, stored as a Kaggle secret.
  - Do not use "Run all": it bursts the per-minute quota.
  - Restart the kernel after installing packages.
- **1a (first agent).**
  - `Agent(name, model=Gemini(...), instruction, tools=[google_search])`, run with `InMemoryRunner(agent).run_debug("...")`.
  - `adk create <dir>` scaffolds a project; `adk web` opens a chat UI with an Events and Trace view.
- **1b (multi-agent patterns).**
  - An LLM coordinator with `AgentTool`s decides the order itself. The notebook shows it is unreliable.
  - Deterministic workflow agents:
    - `SequentialAgent` is a fixed pipeline.
    - `ParallelAgent` fans out independent work.
    - `LoopAgent(max_iterations=N)` repeats work for refinement.
  - Data passes through state: `output_key="draft"` on one agent, `{draft}` in the next agent's instruction.
  - Critic + refiner loop:
    - The critic returns "APPROVED" or a list of fixes.
    - The refiner calls an `exit_loop` FunctionTool when it sees APPROVED, otherwise it rewrites.
    - `max_iterations` caps the cost.
- **2a (custom tools).**
  - Tool rules:
    - A plain Python function is a tool.
    - Return `{"status": "success"|"error", ...}`, with the error message written so the LLM can act on it.
    - Write a docstring and type hints, because they become the schema the LLM sees.
  - "LLMs aren't reliable at math": a calc agent uses `BuiltInCodeExecutor` and writes Python instead of doing arithmetic in text.
  - `AgentTool(agent)`: the sub-agent's answer returns to the caller, who stays in control. `sub_agents=[...]`: a full handoff of the conversation.
  - Tool families: function, long-running, agent, MCP, OpenAPI, Gemini built-in (search, code execution), Google Cloud, third-party.
- **2b (MCP and long-running tools).**
  - `McpToolset(connection_params=StdioConnectionParams(server_params=StdioServerParameters(command="npx", args=[...]), timeout=...), tool_filter=[...])`.
    - `tool_filter` limits what the agent sees.
    - Kaggle runs an MCP server at `https://www.kaggle.com/mcp` (via `npx mcp-remote`).
  - Human approval inside a tool:
    - The tool calls `tool_context.request_confirmation(hint, payload)` and returns "pending".
    - On resume it checks `tool_context.tool_confirmation.confirmed`.
    - Needs `App(..., resumability_config=ResumabilityConfig(is_resumable=True))`.
    - The runner emits an `adk_request_confirmation` event. The caller resumes with the same `invocation_id` and a function response carrying the decision.
- **3a (sessions).**
  - A session is events plus a state dict.
  - `InMemorySessionService` vs `DatabaseSessionService(db_url="sqlite:///...")`: the database version survives restarts.
  - Compaction: `App(events_compaction_config=EventsCompactionConfig(compaction_interval=3, overlap_size=1))`. Every 3 turns an LLM summary event replaces old events, keeping 1 turn of overlap.
  - State keys are scoped by prefix: `user:` (across a user's sessions), `app:` (all users), `temp:` (this invocation only). Tools write them via `tool_context.state[...]`.
- **3b (memory).**
  - `Runner(..., session_service, memory_service=InMemoryMemoryService())`. Configuring a memory service does not use it.
  - You must ingest with `await memory_service.add_session_to_memory(session)`, then give the agent a retrieval tool:
    - `load_memory` (reactive): the agent decides when to search. Cheaper, but it can forget to look.
    - `preload_memory` (proactive): searches before every turn. It always has context and always pays for it.
  - Automate ingestion with `after_agent_callback` (it calls `callback_context._invocation_context.memory_service.add_session_to_memory(...)`).
  - Callback hooks: before/after agent, before/after model, before/after tool, `on_model_error`.
  - `InMemoryMemoryService` matches keywords only ("preferred hue" misses "favorite color"). Vertex Memory Bank adds LLM consolidation (extract facts, deduplicate) and semantic search.
  - Ingest timing: per turn, at session end (batch, fewer calls), or periodic.
- **4a (observability).**
  - The bug lab: `count_papers(papers: str)` returns `len()` of one long string, which gives a huge count.
    - The agent's answer *looked* fine.
    - Only the trace (`execute_tool` span → its `call_llm` input) showed the wrong argument type.
    - Fix: `List[str]`.
  - Pattern: symptom → logs → root cause → fix.
  - Tools for it:
    - `adk web --log_level DEBUG` shows full prompts and the tool list ("Functions: []" means a tool is missing).
    - A `BasePlugin` holds callbacks and is registered once on the runner, so it applies to every agent, model call and tool call.
    - The built-in `LoggingPlugin()` logs messages, timings, LLM requests and tool calls.
  - Exercise: a plugin that counts tool calls per session.
- **4b (evaluation).**
  - The ADK web Eval tab saves a live session as an eval case. Two default scores:
    - `response_match_score`: text similarity, 0–1.
    - `tool_trajectory_avg_score`: exact tool names plus arguments, 0–1.
  - Regression from the CLI: `adk eval <agent_dir> <x.evalset.json> --config_file_path=test_config.json --print_detailed_results`.
    - Example thresholds: `{"criteria": {"tool_trajectory_avg_score": 1.0, "response_match_score": 0.8}}`.
    - Each evalset case holds `user_content`, `final_response` and `intermediate_data.tool_uses`.
    - Pytest is the alternative runner.
  - Reading results: trajectory 1.0 with response 0.45 means the tools were right and only the wording is off.
  - The overconfident instruction ("control ALL devices") makes the agent act on devices that do not exist, and the tests still pass. Happy-path tests miss it; adversarial cases (ambiguous, invalid location, multi-device) are needed.
  - User simulation: `ConversationScenario` + `conversation_plan`. An LLM plays the user, for multi-turn robustness.
  - Cloud criteria `safety_v1` and `hallucinations_v1` need GCP.
- **5a (A2A).**
  - `to_a2a(agent, port=8001)` wraps an agent as a Starlette app and auto-generates an Agent Card at `/.well-known/agent-card.json` (tools become skills).
  - Serve it with uvicorn.
  - Consumer: `RemoteA2aAgent(name, description, agent_card=url)` used as a normal `sub_agents=[...]` entry; requests are HTTP POST `/tasks`.
  - Alternative: `adk api_server --a2a`.
  - Use A2A across teams, languages or organisations; use local sub-agents inside one codebase.
- **5b (deploy to Vertex Agent Engine).**
  - Project layout: `agent.py`, `requirements.txt`, `.env` (`GOOGLE_GENAI_USE_VERTEXAI=1`), `.agent_engine_config.json` (`min_instances 0`, `max_instances 1`, cpu 1, 1 GiB).
  - Deploy with `adk deploy agent_engine --project --region <dir>`; query with `remote_agent.async_stream_query(message, user_id)`.
  - Memory Bank needs `PreloadMemoryTool` plus a save callback and a redeploy.
  - **Delete the deployment after testing** (`agent_engines.delete(..., force=True)`), or it costs money. Not for us: $0 cash rule, no GCP spend without a go.

## Mapped to our work (12-02)
Every item is **untested**. Each needs a pre-registered experiment (register row, decision rule) and the owner's go for any push or submit. The status of each competition was taken from `kaggle/reports` and the memory notes on 12-02.

### GGA (generalist-gaming-agent; live, ends 2027-03-01; private = 16 unseen games)
- **A1. Trajectory metrics on the hold-out runs (Day 4, 4b).**
  - Our hold-out eval (GGA-004/005) scores only the final game value.
  - Add per-game trajectory counts from the logs we already save: actions per tool type, repeated identical actions, time to the first score change, and steps after the last score change.
  - This turns a bad score into a diagnosis ("pressed the same key 300 times") instead of a number. It is cheap, offline and CPU-only.
  - GGA-010 already did the first slice: 0 parse fails.
- **A2. Log intent, then outcome (Day 4).** The agent writes one short line per decision: the goal it chose plus the action. The next frame diff is its outcome. This makes a "stuck" detector possible: intent repeated, no outcome change.
- **A3. Deterministic pipeline over LLM-chosen order (1b).**
  - Split the step into fixed stages: perceive (frame diff, score region), decide (LLM or reflex), validate (action legal, not a repeat of a failing action), act.
  - Today the LLM does all of it in one call.
  - The validate stage is code, not a prompt, so it costs no tokens.
- **A4. Critic loop only where time allows (1b LoopAgent).**
  - The 200 ms clock rules out a critic at every step. It does fit the 15 min startup or the first seconds of a game: draft a game plan from the brief, critique it against the first frames, refine once.
  - The critic must check something concrete ("does the plan name a control the brief lists?").
- **A5. Arithmetic and geometry in code (2a code executor).** Never let the LLM estimate coordinates or distances from text. Compute click targets from detected objects in code and let the LLM choose among them.
- **A6. Procedural memory per genre (Day 3).**
  - Within one 10-minute game: keep a short "what worked" note (action → score change), with the `temp:`/`user:` state idea.
  - Across games in a run: one genre playbook built from the 4 samples is allowed. Built from the hidden 28, it would be test leakage.
  - Retrieval must be proactive (`preload_memory`), because a reactive agent "forgets to look".
- **A7. Adversarial eval cases (4b).** The hold-out set needs the failure types, not only typical games: no-instructions games, games that need a click to start, games with a lose state. The A1 counts tell us which hold-out games those are.

### Santa 2026 (live; priority)
- **S3. An AlphaEvolve-style loop with an exact evaluator (Day 1/5 whitepapers).**
  - Santa has an exact local scorer, which is the condition AlphaEvolve needs.
  - The ranker and rebuild line is closed (SANTA-017/018/019 killed), so the next shape is: a code mutator (LLM or hand rules) proposes edits to *search code* (move sets, window choice), and the exact scorer keeps the best.
  - Budget: key 3 Flash-Lite only, under the $0 rule, and the 429 stop applies. Cost is reviewer-sized calls.
  - It needs its own pre-registration with a kill rule (for example, no gain on 20 windows after N proposals means stop).
- **S4. Failures become permanent tests (Day 4 flywheel).** Every killed idea's windows (the 48 SANTA-017/019 cases) stay as a fixed regression set, so a new method is checked against known-hard cases first.

### Name that LLM (live)
- **N1. Pairwise judging instead of absolute scores (Day 4).** For close classes (the gemini confusion pairs in NTL-072), a "which of these 2 models wrote this" binary model is a different mechanism from what we tried. Earlier attempts:
  - NTL-060 was a 3-class deberta specialist (glm-5.3 / glm-5.3-flash / claude-fable-5); it failed (BA −0.0015).
  - NTL-007 was a TF-IDF specialist (+0.0044, failed).

  A pairwise model is untested, but it is close to these. It needs a mechanism argument for why it would beat them before any pre-registration.
- **N2. Version everything, gated against the production baseline (Day 5).** Every new model must beat the current scored copy on the same fixed fold before any push. Our fold-0 BA gate already does this; keep it as the only entry gate.

### Gemma 4 Developer Agent (closes 2026-12-03 05:59 GMT+6; finals locked)
- Nothing to change before close. For a future ADK-harness competition, reuse these:
  - error strings written as instructions to the LLM (2a);
  - code executor for arithmetic (2a);
  - compaction for long tasks (3a);
  - a `BasePlugin` that counts tool calls and timings per task (4a);
  - `adk eval` evalsets with trajectory thresholds as the offline gate (4b).

### Cross-cutting (process)
- **X4.** Trace first when a run "looks fine but scores badly" (the 4a bug lab): inspect the actual tool inputs, not the final answer.
- **X5.** No retry-on-429. The course default retries 429 five times; our rule stops on 429. Never paste the course retry config into our tools.
- **X6.** Delete cloud resources after each test (5b), as we already do with Modal volumes.
