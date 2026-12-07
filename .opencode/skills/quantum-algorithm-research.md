---
name: Quantum Algorithm Research
description: Assess quantum and hybrid classical-quantum approaches (QAOA, VQE, quantum kernels) with problem mapping, advantage hypotheses and classical simulation validation; use for optimisation-heavy competition problems
---

# Skill: Quantum Algorithm Research

## Purpose
Rigorous exploration of quantum computing advantages for competition problems.

## When to Use
- When problem maps to optimisation/sampling/ML (Quantum Researcher)
- After classical baselines established (mandatory)
- For specific problem classes: QUBO, MaxCut, portfolio optimisation, clustering

## Methodology

### 1. Problem-to-Quantum Mapping
| Classical Problem | Quantum Formulation | Algorithm |
|-------------------|---------------------|-----------|
| Binary optimisation | Ising Hamiltonian / QUBO | QAOA, VQE, Quantum Annealing |
| Combinatorial optimisation | Cost Hamiltonian | QAOA, QWOA |
| Sampling / Generative | Born machine / QGAN | VQC, QCBM |
| Classification | Quantum kernel / Variational classifier | QSVM, VQC |
| Clustering | Quantum k-means / spectral | Qk-means, Quantum spectral |
| Dimensionality reduction | Quantum PCA | qPCA |

### 2. Classical Baseline Requirement
**MANDATORY:** Before any quantum work:
- Strong classical baseline (GBT, NN, specialised solver)
- Documented in BASELINE_REPORT.md
- Quantum advantage hypothesis: "Quantum will outperform classical by X% because [theoretical reason]"

### 3. Algorithm Selection Framework
| Algorithm | Problem Fit | NISQ Readiness | Simulatable Qubits |
|-----------|-------------|----------------|-------------------|
| QAOA | QUBO/MaxCut | Medium (shallow circuits) | ~30-40 |
| VQE | Ground state / chemistry | High (adaptive) | ~20-30 |
| VQC | Classification | Medium | ~20-30 |
| Quantum Annealing | Ising/QUBO | High (D-Wave) | ~5000 (hardware) |
| Quantum Kernels | SVM-like | High (shallow) | ~30 |
| QML (TFQ/PennyLane) | Hybrid NN | Medium | ~20-30 |

### 4. Noise-Aware Design
- **Error Mitigation:** Zero-noise extrapolation, probabilistic error cancellation, readout correction
- **Circuit Depth:** Minimise (target < 100 2-qubit gates for NISQ)
- **Qubit Count:** Map to available hardware/simulator
- **Shot Count:** Statistical error budgeting

### 5. Hybrid Classical-Quantum Protocol
1. Classical preprocessing → feature selection → dimension reduction
2. Quantum subroutine on reduced problem (≤20 qubits)
3. Classical post-processing → ensemble integration
4. End-to-end gradient estimation (parameter shift, finite diff)

### 6. Validation Hierarchy
1. **Noiseless Simulation:** Statevector / exact (verify logic)
2. **Noisy Simulation:** Density matrix / Monte Carlo (realistic)
3. **Hardware Run:** If available and justified (cost/benefit)
4. **Classical Comparison:** Same problem, same compute budget

### 7. Output
- QUANTUM_RESEARCH.md:
  - Problem mapping derivation
  - Classical baseline results
  - Algorithm selection with justification
  - Circuit designs, parameter counts
  - Simulation results (noiseless + noisy)
  - Resource estimates (qubits, depth, shots, runtime)
  - Go/No-Go decision with Commander

## Integration
- Quantum Researcher primary user
- Classical baseline from ML Architect
- Algorithm Engineer implements circuits
- Experiment Manager tracks quantum experiments
- Resource Monitor estimates quantum compute costs
- Commander approves hardware runs