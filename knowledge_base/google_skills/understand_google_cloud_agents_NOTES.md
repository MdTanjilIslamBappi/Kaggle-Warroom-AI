# Google Skills: Understand Google Cloud Agents (T-GCAGNT-B v1.2), notes 2026-12-04

Source: skills.google path 3273, course template 1504 ("Agentic AI on Google Cloud").
The lessons are an Articulate Rise bundle (public GCS, runtime-data.js). Full text extract,
local only, not in repo: scratchpad gskills/course.txt (35 lessons, ~156 KB).
These are my own notes and summaries, not copied text.

Related: [02_agents_adk.md](../02_agents_adk.md), [kaggle_learn_5day_agents_2026-12-02.md](../kaggle_learn_5day_agents_2026-12-02.md)

## Course map
1. Intro to agents: model + tools + memory; observe -> plan -> act.
   Patterns: single agent, sub-agent, orchestrator/router.
2. Gemini Enterprise: intranet search, assistant, no-code agent workflows over company knowledge.
3. Conversational Agents (Dialogflow CX lineage): flows + generative fallbacks; support use case.
4. CX Agent Studio: AI-assisted agent creation; keeps customer context across channels.
5. Building agents with Gemini: Gemini API on the agent platform, enterprise connectors, model garden.
6. ADK: code-first agents (Python/Go/Java), multi-agent, A2A + MCP, orchestration, eval, deploy.
7. Security, access control, deployment: threats, principles, Model Armor, IAM, runtimes, monitoring, lifecycle.

## ADK essentials (most useful for us)
- **Workflow agents (no LLM routing):**
  - SequentialAgent: fixed pipeline.
  - ParallelAgent: independent fetches run concurrently, for latency.
  - LoopAgent: repeat until a condition or max_iterations, e.g. refine code against unit tests.
- **LLM-driven routing:** an LlmAgent picks a tool or sub-agent from its instructions and the query. Agents nest (each has one parent), like an org chart.
- **Split of responsibility:**
  - The LLM handles ambiguity: interpreting requests, summarising, choosing tools.
  - Deterministic code handles critical actions: API writes, database writes, calculations.
  - The workflow agent decides when things stop.
  - Example: a budget formula is a code tool, so results repeat and can be audited.
- **Stateless specialists, stateful orchestrator:**
  - Session state is the orchestrator's "clipboard". Specialists (researcher, judge) are stateless, so a crash or restart loses nothing.
  - Define the state schema before coding (e.g. findings, judge_feedback).
- **Loop exit:** the judge writes status into state. A tiny custom "escalation checker" agent reads it and yields an event with `escalate=True` to break the LoopAgent.
- **A2A:**
  - Each agent serves a contract at `/.well-known/agent.json`: identity, input schema, output schema (like OpenAPI for agents).
  - The orchestrator adds remote specialists with `remote_a2a_agent(url)`. No code import is needed, and the agents can use different languages or models (cheap researcher, expensive builder).
- **MCP** for data and tools. ADK also wraps tools from LangChain, LangGraph, CrewAI and LlamaIndex, and can use agents as tools.
- **Streaming:** the server reads the ADK event stream and maps each event author to UI status ("researcher is working").
- **Dev loop:** CLI plus web UI for local runs and debugging.
- **Built-in eval** scores both the final answer and the trajectory (the steps taken).

## Deployment options (cost and control ladder)
| Target | When | Notes |
|---|---|---|
| Agent runtime (managed, ex Agent Engine) | default for ADK agents | One CLI deploy. Managed scaling, sessions and memory. A2A native. |
| Cloud Run | custom containers, variable traffic | Scales to zero, pay per use. Web UI, REST or A2A. GPU possible. |
| GKE | many instances, special hardware | Inference Gateway and custom HPA; most control short of VMs. |
| Compute Engine | long-running stateful agents, legacy OS needs | Most overhead: you patch, scale and secure it yourself. |
| Conversational Agents / CX Studio | low-code agents | Versions published to dev/staging/prod environments. Channel integrations (Messenger, telephony). |

Lifecycle: version snapshots, then staging with red-team checks before prod, plus a fast rollback path (needed because model behaviour is non-deterministic).

Monitoring:
- Cloud Logging: every interaction and tool call.
- Cloud Trace: latency split across LLM, tools and memory.
- Cloud Monitoring: QPS, error rate, latency.
- Agent metrics: escalation rate, outcomes, tool failure rate.

## Security model
- **Threat surfaces:**
  - Input: prompt injection when the agent can't tell instructions from data.
  - System prompt mixed with untrusted data.
  - Multi-step planning: errors compound.
  - Tools: high-impact actions.
  - Memory poisoning: an injected "fact" persists.
  - Output rendering: XSS, or exfiltration through image URLs.
- **Two main risks:** rogue actions, and sensitive data disclosure.
- **Three principles:**
  1. Well-defined human controllers.
  2. Limited, dynamically scoped powers.
  3. Observable actions and planning (log inputs, reasoning, actions, outputs).
- **Hybrid defence in depth:**
  - Deterministic policy layer outside the model that intercepts tool calls (e.g. block purchases over $X, confirm high-risk actions).
  - Reasoning layer: adversarial training plus small guard classifier models.
- **Model Armor** screens prompts and responses: injection and jailbreak detection, DLP masking or redaction of PII in both directions, safety categories.
- **AuthN vs AuthZ:**
  - AuthN: who is the principal (service account, API key, OAuth client).
  - AuthZ: IAM roles, i.e. what that principal may do.
  - Give the agent its own least-privilege service account; use VPC Service Controls as a data perimeter.

## Use in our projects
- **Our reviewer pipelines** (`tools/gemini_review_k3.py`, `or_review.py`, kaggle benchmark tasks) map well onto ADK:
  - ParallelAgent fans out to several reviewer models (we did that by hand for ConnectX v4c).
  - LoopAgent runs researcher -> judge, exiting through escalate=True when the judge passes.
  - Keep state (findings, verdicts) in the orchestrator only, so a crashed reviewer can be re-run.
- **"Deterministic code for critical actions"** matches our owner rules: submits, deletes and spend stay outside the LLM, behind explicit gates. Same pattern as the policy layer for agents we ship.
- **Kaggle agent comps** (GGA, Gemma harness):
  - Score trajectories as well as final answers.
  - Version every agent, hold out an eval set (as with staging), and keep rollback (our "finals" slots).
- **Cheapest hosting if we ever deploy:** Cloud Run (scale to zero) on the $50 dev credit. Avoid GKE and always-on VMs.
- **Memory poisoning and injection apply to us:** treat downloaded notebooks and web pages as data; already our rule.

## Portal status (2026-12-04)
- All lessons opened in Chrome and ticked (points went from 560 to 1090).
- **All 7 quizzes passed at 100%:**
  - Intro to agents
  - Gemini Enterprise
  - Conversational Agents
  - CX Agent Studio
  - Building with Gemini
  - ADK
  - Security/deploy
- **Labs: all 4 done at 100%, course fully complete (2026-12-04, owner go).** Credits left: 27.
  - GSP1320 "Introduction to Gemini Enterprise": 100/100.
  - "Build a basic Conversational Agent Flow": 100/100 on the retake (email 20:03 GMT+6).
    - The first attempt recorded 50% (email 19:50 GMT+6): built through the Dialogflow CX REST API and ended too early, so the grader missed half the checks.
    - Lesson: do labs in the console the way the steps describe, and run every Check my progress before End Lab.
  - "Develop an App with the Gemini API": 100/100.
    - The checks needed the Streamlit app actually used: click Generate in every tab.
    - Also needed the deployed Cloud Run URL to be visited.
  - GENAI104 "Get Started with ADK": 100/100.
    - Task 3: `adk web`, with the google_search tool added to the agent.
    - Task 4: programmatic Runner, then `output_schema` with a Pydantic `CountryCapital`, giving `{"capital":"Paris"}`.
    - Task 5: `adk run` in the CLI.
    - Task 6: multi-agent llm_auditor, where a critic marks a claim Inaccurate and a reviser rewrites it.
    - The task 6 check passed only about 30 s after the run, once the trace had uploaded.
- **ADK takeaways:**
  - `.env` per agent directory, with `GOOGLE_GENAI_USE_VERTEXAI=TRUE`, project, `LOCATION=global` and `MODEL`.
  - `adk web --otel_to_cloud` sends traces to Cloud Trace.
  - The Dev UI Trace tab shows invocation -> invoke_agent -> call_llm -> generate_content timings, handy for latency debugging.
  - `output_schema` forces JSON.
- Quiz answers worth remembering:
  - Agent memory is where stored injections persist.
  - A2A "standardized message formats" is how ADK agents coordinate.
  - Reusable tools come from agent garden plus ADK.
  - Grounding = RAG over internal manuals plus Google Maps for live locations.
