# 03 Evaluating LLMs and agents

Sources:
- Agent Quality whitepaper (May 2026);
- Agents Companion (Feb 2025);
- ADK Day 4b notebook;
- GenAI Day 1 "Evaluation and structured output" notebook;
- Prompt Engineering whitepaper;
- the 7-module Kaggle Benchmarks Deep Dive plus its getting-started notebook.

## Framework: outside-in, then inside-out (Agent Quality)
1. **Outside-in (black box):** did the end-to-end task succeed? Measure task success, user outcome, cost and latency.
2. **Inside-out (glass box):** when a run fails, walk the trace and check each layer in turn:
   1. **Planning:** hallucination, off-topic output, context pollution, repetitive loops.
   2. **Tool selection and parameters:** wrong tool, missing call, hallucinated tool or parameter names, malformed JSON.
   3. **Reading tool results:** misread numbers, missed entities, and especially **not recognising an error state** and carrying on as if the call succeeded.
   4. **Retrieval (RAG):** irrelevant or stale context, or the context ignored.
   5. **Efficiency and robustness:** excess calls, latency, redundant work, unhandled exceptions.
   6. **Multi-agent dynamics:** misunderstandings, loops, role conflicts.

   The goal is to move from "the answer is wrong" to "the answer is wrong *because* …".
3. **Quality pillars:** effectiveness, efficiency, robustness, safety/trust.

## Trajectory metrics (Agents Companion)
These compare the agent's action sequence against a reference trajectory:

| Metric | Passes when |
|---|---|
| Exact match | the sequence is identical |
| In-order match | the reference steps appear in order, extra steps allowed |
| Any-order match | all reference steps appear, in any order, extra steps allowed |
| Precision | the share of predicted calls that are in the reference |
| Recall | the share of reference calls that were made |
| Single-tool use | a given tool appears at all ("has it learned to use X?") |

- **Limitation:** each metric needs a reference trajectory.
- **ADK default:** `tool_trajectory_avg_score` (exact match by default) plus `response_match_score` (ROUGE-like text similarity). Thresholds go in `test_config.json`, cases in `*.evalset.json`, and the run is `adk eval <agent> <evalset> --config_file_path … --print_detailed_results`, or through pytest.
- **User simulation:** an LLM plays the user and generates dynamic multi-turn tests instead of fixed prompts.

## Judges
- **LLM-as-judge:** give a strong model the query, the output, a reference if one exists and a **rubric**, and have it reason before scoring.
- **Pointwise** scoring rates one output on a scale such as 1–5. It is coarse and noisy, and judges have scale bias.
- **Pairwise** scoring asks "A or B?" and reports win/loss/tie. **Prefer pairwise:** a win rate is a more reliable improvement signal than a small change in a noisy 1–5 score.
  - Swap the A/B positions to cancel position bias.
  - The GenAI notebook makes pairwise judges sortable (`__lt__`) and memoises calls to rank many prompt variants.
- **Agent-as-judge:** a critic agent reads the *trace* and checks:
  - Was the plan logical?
  - Was tool X the right first choice?
  - Were the arguments correct?

  It catches process failures even when the final answer looks right.
- **Human-in-the-loop:** use for calibration and the hard tail. A reviewer UI collects user feedback into new eval cases.
- **Responsible-AI evaluation** runs alongside: safety, bias, prompt-injection resistance.

## Kaggle Benchmarks SDK (`kaggle_benchmarks`, repo `Kaggle/kaggle-benchmarks`)
- **Core model:**
  - *actors* (user, system, LLM) send *messages* into *chats*;
  - *contexts* control which messages an LLM sees (`is_visible_to_llm`);
  - chats can nest and fork.

  Every run leaves an inspectable trace.
- **LLMs:** `LLMChat.prompt(...)` / `.respond(schema=...)`; models are reached through the Kaggle `ModelProxy`.
- **Structured output:** `process_schema` turns a type (int, dict, dataclass, Pydantic) into prompt instructions plus a parser. A parse failure raises `ResponseParsingError`; retry it with a limit.
- **Tools:** Python functions become tools. Code runs in `ScriptRunner`, `IPythonREPL` or `LocalEnvironment`, chosen with `envs.current`.
- **ReAct loop:** a schema-forced decision (`tool` + `args` or `final_answer`) with a hard `max_steps` and stop only on `final_answer`. Practical advice: retry parse errors with a limit, cap steps, and log every observation.
- **Tasks:**
  - `@kbench.task(name=...)` wraps a function, and a `Run` records its parameters, result, timings, chat, assertions and sub-runs.
  - With a `bool` return the result type is pass/fail; numeric and dict results are reported values.
  - The `assertions.assert_*` helpers record failures without raising.
- **Scale:** `task.evaluate(evaluation_data=df, grid={...}, n_jobs=k, max_attempts=…, stop_condition=…)`. Runs that fail by exception are filtered out; assertion failures stay in with `passed=False`. `%choose` picks the task shown on the Task Detail page.
- **Use for us:** a clean harness for any LLM-judged evaluation we run on Kaggle. **Rule:** Benchmarks AI credit must not be used to create training data.

## Prompting rules worth keeping (Prompt Engineering whitepaper)
- **Sampling:**
  - temperature 0 for single-answer reasoning (CoT is greedy decoding);
  - higher temperature only for diversity, e.g. self-consistency;
  - top-K, top-P and temperature interact, so tune them together.
- **Techniques:**
  - zero-shot, then few-shot (start with about 6 examples);
  - system, role and context prompts;
  - **step-back** (ask the general question first);
  - **chain of thought** (reason first, answer last, and extract the answer separately);
  - **self-consistency** (sample N reasoning paths at high temperature and majority-vote the answer, which gives a pseudo-confidence at N× cost);
  - tree of thoughts;
  - ReAct;
  - automatic prompt engineering (generate variants, score them, keep the best).
- **Classification few-shot:** **mix up the class order** of the examples, or the model learns the order.
- **Prefer instructions over constraints** ("do X" rather than a list of "don't"s); be specific about the output format; use JSON plus a schema, with JSON repair for truncated output.
- **Document every prompt attempt** (model, settings, prompt, output): outputs drift across model versions and even across identical calls.

## How this maps onto our evaluation practice
- **Board reads are pointwise and noisy** (Gemma: steps of 1/60, single-read SD about 0.05). Paired designs on the same tasks follow the same logic as pairwise judging, and our McNemar on discordant pairs is the right statistic.
- **We already save Gemma traces** (`trace_<task>.json`). Inside-out classification of failures (`05` idea G2) needs no GPU.
