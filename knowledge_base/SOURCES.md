# Sources

All fetched 2026-11-14.

**12-02 re-read:** the guide page https://www.kaggle.com/learn-guide/5-day-agents was read again in Chrome on 2026-12-02. Its whitepaper links point to the same 5 papers we hold locally (all marked "Updated May 2026"); its 11 codelabs match `~/kb_sources/notebooks/kaggle5daysofai__day-*`. All were read in full; notes are in `kaggle_learn_5day_agents_2026-12-02.md`. The podcasts and livestreams (audio/video) were not read.

**Local read-only copies:**
- notebooks: `~/kb_sources/notebooks/<owner>__<slug>/`, each holding the `.ipynb`, `kernel-metadata.json` and `content.md`;
- whitepapers: `~/kb_sources/whitepapers/` as `.pdf` plus a `pdftotext` `.txt`.

## Guide pages (owner's list)
| Page | Type |
|---|---|
| https://www.kaggle.com/learn-guide/5-day-agents | course guide, 5 days (Nov 2025) |
| https://www.kaggle.com/learn-guide/5-day-genai | course guide, 5 days (Mar–Apr 2025) |
| https://www.kaggle.com/learn-guide/kaggle-benchmarks-deep-dive | 7 modules |
| https://www.kaggle.com/learn-guide/kaggle-competitions | link hub |
| https://www.kaggle.com/learn-guide/intro-nlp | 4 modules |
| https://www.kaggle.com/learn-guide/intermediate-nlp | 5 modules (syllabus read) |
| https://www.kaggle.com/learn-guide/advanced-nlp | page + 6 notebooks READ IN FULL 2026-12-03 -> kaggle_learn_advanced_nlp_2026-12-03.md |
| thequantuminsider.com/2026/06/19/state-of-quantum-computing-programming-languages ; bluequbit.io/blog/quantum-programming-languages ; originqc.com/blogs/programming-language-for-quantum-computing ; ibm.com/quantum/blog/qiskit-beyond-python | READ IN FULL 2026-12-03 -> quantum_programming_languages_survey_2026-12-03.md |
| https://www.kaggle.com/learn-guide/model-evaluation | 7 modules plus 2 setup notebooks |
| https://www.kaggle.com/learn-guide/transfer-learning-cv | link hub |
| https://www.kaggle.com/learn-guide/tensorflow | link hub |
| https://www.kaggle.com/learn/feature-engineering | Learn course, 6 lessons (syllabus read) |
| https://www.kaggle.com/learn/geospatial-analysis | Learn course, 5 lessons (syllabus read) |
| https://www.kaggle.com/learn/data-cleaning | Learn course, 5 lessons (syllabus read) |

## Notebooks pulled (`kaggle kernels pull`)

**Agents course:**
- `kaggle5daysofai/day-1a-from-prompt-to-action`
- `day-1b-agent-architectures`
- `day-2a-agent-tools`
- `day-2b-agent-tools-best-practices`
- `day-3a-agent-sessions`
- `day-3b-agent-memory`
- `day-4a-agent-observability`
- `day-4b-agent-evaluation`
- `day-5a-agent2agent-communication`
- `day-5b-agent-deployment`
- `day-0-troubleshooting-and-faqs`

**GenAI course (all 10):**
- `markishere/day-1-prompting`
- `day-1-evaluation-and-structured-output`
- `day-2-document-q-a-with-rag`
- `day-2-embeddings-and-similarity-scores`
- `day-2-classifying-embeddings-with-keras`
- `day-3-function-calling-with-the-gemini-api`
- `day-3-building-an-agent-with-langgraph`
- `day-4-fine-tuning-a-custom-model`
- `day-4-google-search-grounding`
- `bonus-day-extra-api-features-to-try`

**Learn courses:**
- Feature Engineering: `ryanholbrook/what-is-feature-engineering`, `mutual-information`, `creating-features`, `clustering-with-k-means`, `principal-component-analysis`, `target-encoding`, `feature-engineering-for-house-prices`
- Data Cleaning: `alexisbcook/handling-missing-values`, `scaling-and-normalization`, `parsing-dates`, `character-encodings`, `inconsistent-data-entry`
- Geospatial: `alexisbcook/your-first-map`, `coordinate-reference-systems`, `interactive-maps`, `manipulating-geospatial-data`, `proximity-analysis`
- not pulled: the exercise forks (`code/fork/...`) and `peretzcohen/us-vaccine-tracker`

**Intermediate NLP:**
- `arminnorouzig/intermediate-nlp-word-embeddings`
- `-preparing-text-data`
- `-recurrent-neural-networks`
- `-long-short-term-memory-lstm`
- `-bidirectional-long-short-term`

**Advanced NLP** (renamed on Kaggle; the guide's links redirect):
- `arminnorouzig/advanced-nlp-module-1-the-attention-revolution`
| thequantuminsider.com/2026/06/19/state-of-quantum-computing-programming-languages ; bluequbit.io/blog/quantum-programming-languages ; originqc.com/blogs/programming-language-for-quantum-computing ; ibm.com/quantum/blog/qiskit-beyond-python | READ IN FULL 2026-12-03 -> quantum_programming_languages_survey_2026-12-03.md |
- `-module-2-positional-encoding`
- `-module-3-the-encoder-decoder`
- `-module-4-building-the-transformer`
- `-module-5-inference-translation`
- `advanced-nlp-conclusion`
| thequantuminsider.com/2026/06/19/state-of-quantum-computing-programming-languages ; bluequbit.io/blog/quantum-programming-languages ; originqc.com/blogs/programming-language-for-quantum-computing ; ibm.com/quantum/blog/qiskit-beyond-python | READ IN FULL 2026-12-03 -> quantum_programming_languages_survey_2026-12-03.md |

**Benchmarks:**
- `anhoangvo/kaggle-benchmarks-core-concepts`
- `-llm-integration`
- `-structured-outputs`
- `-tool-calling-execution`
- `-react-agent`
- `-benchmarking-tasks`
- `-orchestration-parallelism`
- `nicholaskanggoog/kaggle-benchmarks-getting-started-notebook`

**Model evaluation:**
- `jeffpoulshaju/introduction-to-model-evaluation`
- `understanding-regression-errors`
- `regression-performance-metrics`
- `classification-performance-metrics`
- `cross-validation`
- `model-evaluation-faqs`
- `understanding-classification-errors` (the guide links the old slug `classification-errors`, which returns 404 from the API)
- `mpg-data-preprocessing-model-fitting`
- `titanic-data-preprocessing-model-fitting`

**Intro NLP:**
- `jeffpoulshaju/cleaning-text-data`
- `feature-extraction`
- `modeling-with-xgboost`
- `evaluating-nlp-models`

**Competitions:**
- `sudalairajkumar/winning-solutions-of-kaggle-competitions`
- `arthurtok/introduction-to-ensembling-stacking-in-python`
- other tutorial notebooks are linked but not pulled:
  - `alexisbcook/titanic-tutorial`
  - `startupsci/titanic-data-science-solutions`
  - `gunesevitan/titanic-advanced-feature-engineering-tutorial`
  - `mrisdal/exploring-survival-on-the-titanic`
  - `cdeotte/titantic-mega-model-0-84210`

## Whitepapers (Google Drive PDFs behind the Kaggle whitepaper pages; downloaded with the owner's go)
| Local file | Kaggle page | Edition |
|---|---|---|
| `intro_agents.pdf` | /whitepaper-introduction-to-agents | updated May 2026 |
| `agent_tools_mcp.pdf` | /whitepaper-agent-tools-and-interoperability-with-mcp | updated May 2026 |
| `context_engineering.pdf` | /whitepaper-context-engineering-sessions-and-memory | updated May 2026 |
| `agent_quality.pdf` | /whitepaper-agent-quality | updated May 2026 |
| `prototype_to_production.pdf` | /whitepaper-prototype-to-production | updated May 2026 |
| `prompt_engineering.pdf` | /whitepaper-prompt-engineering | Feb 2025 |
| `agents_companion.pdf` | /whitepaper-agent-companion | Feb 2025 |

| `foundational_llm.pdf` | /whitepaper-foundational-llm-and-text-generation | Feb 2025 |
| `embeddings_vector_stores.pdf` | /whitepaper-embeddings-and-vector-stores | Feb 2025 |
| `agents_2024.pdf` | /whitepaper-agents | Feb 2025 |
| `domain_specific_llms.pdf` | /whitepaper-solving-domains-specific-problems-using-llms | Feb 2025 |
| `mlops_genai.pdf` | /whitepaper-operationalizing-generative-ai-on-vertex-ai-using-mlops | Feb 2025 |

## External references found on the pages
- ADK docs: https://google.github.io/adk-docs/ (evaluation: /evaluate/, criteria: /evaluate/criteria/)
- Kaggle Benchmarks: https://github.com/Kaggle/kaggle-benchmarks (cookbook: `blob/ci/cookbook.md`, examples: `tree/ci/documentation/examples`); docs: https://www.kaggle.com/docs/benchmarks
- MCP example servers: https://modelcontextprotocol.io/examples
- Agent starter pack: goo.gle/agent-starter-pack
- Agents course recap: https://blog.google/innovation-and-ai/technology/developers-tools/ai-agents-intensive-recap/
