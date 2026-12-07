---
name: Algorithm Discovery
description: Systematically survey and select candidate algorithms matched to data size, structure and metric, with selection criteria and falsification tests; use when choosing what to implement next
---

# Skill: Algorithm Discovery

## Purpose
Systematically discover, evaluate, and adapt algorithms for competition problems.

## When to Use
- After baselines established (Research Scientist, ML Architect)
- When standard approaches plateau
- For novel problem formulations
- When quantum/hybrid approaches considered

## Methodology

### 1. Problem Formalisation
- Define: Input space X, output space Y, loss function L, constraints C
- Identify: Supervised/unsupervised/RL, classification/regression/ranking, static/sequential
- Characterise: Data size, dimensionality, sparsity, noise level, structure

### 2. Algorithm Taxonomy Mapping
| Problem Type | Primary Algorithms | Secondary | Experimental |
|--------------|-------------------|-----------|--------------|
| Tabular Classification | GBT, NN, Linear | SVM, KNN, Naive Bayes | TabPFN, Tabular Transformers |
| Tabular Regression | GBT, NN, Linear | KRR, GP, Quantile | NGBoost, TabPFN |
| Image Classification | CNN (ResNet, EfficientNet), ViT | MLP-Mixer, ConvNeXt | SAM, DINOv2 |
| NLP Classification | BERT-family, DeBERTa | LLM fine-tune | RAG, Prompt tuning |
| Time Series | LSTM, TCN, Transformer, N-BEATS | ARIMA, Prophet, TFT | Rocket, TSFormer |
| Ranking | LambdaMART, ListNet, RankNet | LightGBM rank, XGBoost rank | Neural rankers |
| Optimisation | Bayesian Opt, CMA-ES, Genetic | Gradient-based, Simulated Annealing | QAOA, VQE |

### 3. Discovery Process
1. **Literature Mapping:** Scientific Research skill → candidate algorithms
2. **Theoretical Fit:** Match algorithm assumptions to problem characteristics
3. **Compute Budget:** Estimate training/inference cost vs. Kaggle limits
4. **Implementation Complexity:** Score 1-5 (1=sklearn, 5=custom CUDA)
5. **Risk Assessment:** Maturity, reproducibility, licensing, maintenance

### 4. Evaluation Protocol
- **Phase 1:** Quick test (10% data, 1 epoch, default params) → top 3
- **Phase 2:** Proper CV (full data, tuned) → top 1-2
- **Phase 3:** Full training + ensemble integration

### 5. Novel Algorithm Development
When no existing algorithm fits:
- Formulate as optimisation problem
- Derive gradient/update rules
- Prototype in Python/JAX
- Validate on synthetic data first
- Algorithm Engineer implements production version

### 6. Output
- ALGORITHM_EVALUATION.md with:
  - Problem formalisation
  - Candidate algorithms with fit scores
  - Phase 1/2/3 results
  - Selected algorithm(s) with justification
  - Implementation plan

## Integration
- Research Scientist discovers, ML Architect selects, Algorithm Engineer implements
- Experiment Manager tracks all algorithm experiments
- Validation Auditor verifies theoretical claims
- Quantum Researcher evaluates quantum algorithms separately