# Quantum programming-language survey pages, read 2026-12-03 (owner-supplied)

Sources (all read in full, paraphrased):
1. The Quantum Insider, "State of quantum computing programming languages", 2026-06-19.
2. BlueQubit, "2026 Beginner's Guide to Quantum Programming Languages", 2026-04-23.
3. OriginQC, "Programming Language for Quantum Computing: 2026 Developer Guide", 2026-04-30.
4. IBM Quantum blog, "Qiskit beyond Python: Fortran, C++, and Julia", 2026-10-06.

## Content
- **The stack:** host language (Python, mostly), then an SDK (Qiskit, Cirq, PennyLane, Q#, CUDA-Q, Braket, PyQuil, QPanda, Bloqade), then IR/ISA (OpenQASM 3, Quil, QIR via MLIR/LLVM), then compiler/optimizer (Qiskit transpiler, PyTKET, Classiq Qmod synthesis), then control/hardware.
- **Special tools:**
  - Stim: stabilizer and QEC simulation.
  - Q# / Azure resource estimator, and QURI VM: FTQC resource estimation.
  - Quipper and Silq: academic, typed, uncompute-aware languages.
- **IBM page:** since Qiskit 2.0 there is a C API to the Rust core, with bindings qiskit-fortran, qiskit-cpp (header-only) and Qiskit.jl, all sharing one library. Execution goes through the qiskit-ibm-runtime C client. Nothing is measured on that page.
- **Missing from all four:** none covers Toffoli/T-count reduction, qubit reuse, arithmetic/reversible circuits or FT compilation passes. Pages 1-3 are surveys or promotional.

## Project verdict
- **VQCC:** no lever. Costs are scored by the official kickmix verifiers; our own static and simulated counts are exact, so an outside resource estimator adds nothing. Silq/Quipper-style automatic uncompute is weaker than the hand-scheduled measurement-based uncompute the frontier circuits already use. Q11 plan unchanged.
- **R language:** none of the four mentions R tooling. That confirms the Q11 note that R is not needed.
- **Possible later use:** Qiskit.jl or the Rust core only if we ever need a fast external transpiler. Not planned.
