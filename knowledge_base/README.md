# Kaggle knowledge base

Built 2026-11-14 from the 13 Kaggle Learn pages the owner collected, plus everything they link to that carries content:
- 72 course notebooks, about 1.17 million characters.
- 12 Google whitepapers, about 150,000 words.

Everything here is a summary in our own words, organised for use in the Gemma, NTL and Quantum work and in future competitions.

## Files

| File | Use it when |
|---|---|
| `01_competition_craft.md` | Starting or running any competition: validation, metrics, leakage, stacking, where to find past winning solutions |
| `02_agents_adk.md` | Building or debugging an LLM agent. The Gemma harness *is* Google ADK, so this file maps straight onto it |
| `03_llm_evaluation.md` | Measuring an LLM or agent: trajectory metrics, LLM-as-judge, pairwise judging, Kaggle Benchmarks SDK, prompting rules |
| `04_domain_reference.md` | Quick reference: NLP ladder, transfer learning for CV, TensorFlow, feature engineering, data cleaning, geospatial |
| `05_applied_ideas.md` | What this material suggests for our live competitions, as hypotheses. **Nothing in it is registered or approved** |
| `kaggle_learn_5day_agents_2026-12-02.md` | Full 12-02 re-read of the 5-Day AI Agents guide (5 whitepapers, May 2026 versions, plus 11 codelabs), with ideas mapped to GGA/Santa/NTL |
| `kaggle_learn_game_ai_rl_2026-12-02.md` | Intro to Game AI and RL course (ConnectX, minimax, PPO, Halite) mapped to GGA and Santa |
| `kaggle_learn_intro_ml_dl_2026-12-02.md` | Intro ML / DL course notes (12-02) |
| `kaggle_learn_advanced_nlp_2026-12-03.md` | Advanced NLP guide (Transformer from scratch) read in full 12-03; course defects; exposure-bias link to SANTA-017; no NTL/VQCC lever |
| `quantum_programming_languages_survey_2026-12-03.md` | 4 quantum-language pages (TQI, BlueQubit, OriginQC, IBM Qiskit beyond Python) read 12-03; stack map; no VQCC lever, R not needed |
| `santa_research_2026-12-04.md` | Santa outside research 12-04: literature names (addition sequence, MCM/Hcub, SAT SLP), forum measurements, ideas R1-R2 |
| `SOURCES.md` | Every URL, notebook slug and whitepaper, with where the local copy lives |

## Ground rules for using this KB
- **Sources are reference, not authority.** Several course notebooks contain textbook mistakes; the worst is fitting TF-IDF on the full data before the split (see `01`, leakage). Our own register and evidence win over course advice.
- **Ideas from `05` follow the normal process.** Each needs a mechanism note, a pre-registered decision rule, and the owner's go before any kernel push or submission.
- **Local copies stay read-only.** They live outside the repos in `~/kb_sources/` (notebooks as `.ipynb` plus `content.md`; whitepapers as `.pdf` plus `.txt`). They are read and never executed, as the standing rules require for downloaded code.
- **Kaggle Benchmarks AI credit:** the standing rule still applies; it must not be used to make training data.

## Coverage
- **Complete as of 2026-11-14:**
  - every content link on the 13 pages;
  - every course lesson notebook;
  - every whitepaper.
- Six notebooks had been renamed on Kaggle. The page links still use the old slugs, so the API returned 404; they were pulled under their new slugs (`SOURCES.md`).
- **Not pulled:**
  - Learn-course exercise forks (`code/fork/...`); these are blank exercise copies.
  - Third-party showcase notebooks listed on the link-hub pages (Titanic tutorials, CV and TensorFlow examples); `04` lists them by name and purpose.
  - YouTube livestreams and podcasts.
- **How deeply things were read:**
  - Notebooks: teaching text and key code.
  - Whitepapers: tables of contents, summaries, and the sections relevant to our work. The rest stays searchable in `~/kb_sources/whitepapers/*.txt`.
- [Google Skills: Understand Google Cloud Agents](google_skills/understand_google_cloud_agents_NOTES.md): ADK orchestration, A2A, deploy ladder, agent security (2026-12-04)
