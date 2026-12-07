# 02 Agents and Google ADK

Sources:
- 5-Day AI Agents Intensive (Nov 2025, updated May 2026): 10 notebooks and 5 whitepapers;
- 5-Day GenAI Intensive (Mar–Apr 2025), Day 3: Agents;
- Agents Companion whitepaper.

**Why this matters for us:** the Gemma 4 Developer Agent harness compiles our YAML into **Google ADK** agent trees (`data/HARNESS_README.md`: `adk-submission`, `google-adk 1.36.1` in the probe). Everything below about ADK agents, tools and callbacks applies directly. The harness forbids competitor Python except ADK skill scripts, so only YAML-expressible features are usable.

## Agent building blocks
- **Agent = model + tools + orchestration loop + memory/context.** The whitepaper frames five levels of agent capability, from a single model call up to self-evolving multi-agent systems.
- **"AgentOps":** a discipline that treats reliability, governance, identity and least-privilege policies as first-class engineering, not an afterthought.

## Multi-agent workflow patterns (Day 1b)
| Pattern | ADK class | Use when | Key property |
|---|---|---|---|
| LLM orchestrator | `Agent` with `sub_agents` or `AgentTool` | the next step depends on content | flexible, but the order is **not guaranteed**; an LLM may skip or reorder steps |
| Fixed pipeline | `SequentialAgent` | steps build on each other | deterministic order |
| Fan-out | `ParallelAgent` (usually inside a `SequentialAgent` with an aggregator after it) | independent sub-tasks | concurrency |
| Refinement loop | `LoopAgent(sub_agents=[critic, refiner], max_iterations=N)` | output needs review and rewrite | stops when an agent calls an *exit* tool, or at `max_iterations` |

- **Exit mechanics of the loop:** a `LoopAgent` does not understand "APPROVED" by itself.
  - The course gives the refiner an `exit_loop` function tool, and the critic writes its verdict to session state.
  - The refiner reads it through `{critique}` placeholder interpolation (the critic's `output_key`) and either rewrites or calls the exit tool.
  - **Always** set `max_iterations`.
- **Agents pass data through state.** `output_key="x"` stores an agent's final text in `session.state["x"]`; any later instruction can reference `{x}`. The Gemma harness README confirms `{variable}` interpolation from state (it pre-fills `{problem_description}`).
- **`AgentTool` and sub-agents differ:**
  - With `AgentTool`, the wrapped agent runs like a function; its result returns to the caller, which keeps control.
  - With a sub-agent, control *transfers* to the child.

## Tools (Day 2 notebooks and the Agent Tools/MCP whitepaper)
- **Return structured dicts** with an explicit status, `{"status": "success", "data": …}` or `{"status": "error", "error_message": …}`, so the model can recognise failure.
- **The docstring is the interface.** Name, description and every parameter are sent to the model. Whitepaper rules:
  - clear specific names (`create_critical_bug_in_jira_with_priority`, not `update_jira`);
  - describe every input and output;
  - short parameter lists;
  - documented defaults;
  - targeted examples.
- **Describe actions, not implementations.** System instructions say *what* to achieve ("create a bug") rather than which tool to call. Don't restate tool docs in the prompt, and **don't dictate workflows**: give the objective and let the model choose.
  - Caveat from our data: the rigid budget rules in g31b001 were empirically motivated (agents that kept reading past about 12 calls rarely resolved). Treat this whitepaper advice as a hypothesis for us, not a rule.
- **Tool design:**
  - publish *tasks*, not raw API calls;
  - keep tools granular;
  - **design for concise output**, because large tool outputs flood the context;
  - validate inputs inside the tool.
- **Code execution:** LLMs are unreliable at arithmetic. Delegate computation to a code-executor agent (`BuiltInCodeExecutor`, Gemini-side), wrapped as an `AgentTool`.
- **Long-running operations / human-in-the-loop:** a tool can pause for an approval and resume (`ToolContext`, resumable apps).
- **MCP:** a standard client–server protocol (JSON-RPC over stdio or HTTP) solving the N×M integration problem.
  - Its primitives are tools, resources, prompts, sampling, elicitation and roots.
  - Risks: tool shadowing, malicious tool definitions or content (prompt injection), sensitive-data leaks, and no scope limiting. Filter the tools you expose (`tool_filter`).
- **Transient errors:** configure HTTP retries with backoff, e.g. `HttpRetryOptions(attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429,500,503,504])`.

## Context engineering: sessions and memory (Day 3)
- **Context engineering** means dynamically assembling everything the model needs into the window each turn: instructions, history, memories, retrieved facts and tool outputs.
- **Session = one conversation:** an event log plus `state`. In ADK it is `InMemorySessionService` or `DatabaseSessionService` for persistence.
- **Long-context costs:** the window limit, money, latency, and **quality**, which degrades with noise and autoregressive drift as the history grows.
- **Compaction strategies:**
  - keep the last N turns;
  - token-based truncation;
  - recursive summarisation;
  - in ADK, `EventsCompactionConfig(compaction_interval=k, overlap_size=1)`, which replaces old events with one summary event (they are not deleted). Custom compactors are possible.
- **Memory = cross-session knowledge.** It works as an LLM-driven ETL: *extract* key facts, *consolidate* them (merge, resolve conflicts, delete stale entries), then *retrieve*.
  - Retrieval can be reactive (`load_memory`, when the agent decides) or proactive (`preload_memory`, every turn, which costs more tokens).
  - Run generation asynchronously, after the response.
  - Track provenance, and guard against memory poisoning and PII leaks.
- **Callbacks** hook into the lifecycle: `before/after_agent`, `before/after_model` and `before/after_tool`. **Plugins** are bundles of callbacks applied globally. Typical uses are logging, guards, auto-saving memory and redacting.

## Observability (Day 4a)
- **Three pillars:**
  - logs, the diary;
  - traces, the narrative: every LLM call, tool call, its arguments and timing, as linked spans;
  - metrics, the health report.
- **Debug loop:** symptom → trace → root cause → fix. `adk web --log_level DEBUG` gives a Trace tab per step. Production uses a logging plugin, e.g. `LoggingPlugin`.

## Production (Day 5)
- **A2A (Agent2Agent) protocol** lets independent agents discover each other through an *agent card* and call each other over HTTP; it complements MCP.
- **Deployment:** Vertex AI Agent Engine or Cloud Run, with CI/CD, evaluation gates before release, and staged rollout. The whitepaper calls this "AgentOps".
- **Agents Companion:** multi-agent topologies (hierarchical, diamond, peer-to-peer, collaborative, adaptive loop, response mixer); "agentic RAG"; and *contracts*, meaning an agent task spec with deliverables, acceptance criteria, negotiation and subcontracts, for higher-stakes tasks.

**12-02 update:** the full re-read (whitepapers + all 11 codelabs, exact ADK APIs: workflow agents, `output_key`, `request_confirmation`, compaction, memory tools, `BasePlugin`/`LoggingPlugin`, `adk eval` evalsets, `to_a2a`/`RemoteA2aAgent`) is in `kaggle_learn_5day_agents_2026-12-02.md`.

## Gemma-harness mapping (check every point against `data/HARNESS_README.md` before use)
| ADK feature | Usable in the harness? | Note |
|---|---|---|
| `SequentialAgent` / `ParallelAgent` / `LoopAgent` | **yes**, declared in YAML (README lines 121–125; `LoopAgent max_iterations` 1..500) | same base model for every sub-agent |
| `AgentTool` | yes (`tools[*].agent_tool.config_path`) | e.g. a read-only analyser |
| `output_key` and `{state}` interpolation | **yes** (README section 2.3: `output_key` saves the final text to `session.state`; the instruction may reference `{output_key}` variables) | |
| `include_contents: none` | yes | a sub-agent can start with a clean context, which works as context isolation |
| `AgentTool` `skip_summarization` | yes | returns the tool agent's output raw |
| custom Python function tools | **no**; closed registry of 9 tools | only skill scripts (`.py` inside `skills/`) run Python |
| exit tool for `LoopAgent` | **unknown**; needs a host tool or skill that escalates | otherwise the loop runs to `max_iterations` |
| callbacks | only from the closed `CallbackRegistry` | |
| LoRA adapters | yes, under 3 GiB total, `.safetensors` | |
