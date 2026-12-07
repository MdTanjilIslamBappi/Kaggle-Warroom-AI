# Santa 2026: outside research (2026-12-04, owner ask)

Sources read 12-04 ~01:00-01:40 GMT+6: our KB course notes, Kaggle forum (CLI `topics show`), Google/ResearchGate/GitHub
searches. Ideas only: no code was downloaded or run. GitHub Santa repos are mostly unlicensed: read-only, never copy.

## What the problem is, in literature terms
- **Addition sequence** (several targets in one chain; NP-complete, Downey-Leong-Sethi 1981). Heuristics: Bos-Coster
  (iterate on the largest remaining target, propose differences/ratios), simulated annealing and artificial-immune
  variants (Cruz-Cortes; SA paper 2024), ILP exact model (Abbas 2023). Go lib `mmcloughlin/addchain` implements Bos-Coster.
- **Multiple constant multiplication (MCM)**: build many constants with min adders sharing a graph. Hcub
  (Voronenko-Pueschel 2007, SPIRAL; within 4 % of optimal at 19 bits) picks each new intermediate by an estimated
  distance to ALL remaining targets (A-distance, weighted). RAG-n, exact ILP/SAT models (Garcia 2022, Aksoy).
- **Shortest straight-line programs via SAT** (Fuhs, Schneider-Kamp SAT10) - exact only for tiny windows.

## What the forum measured (data, may be biased by the engines that made the frontier)
- Score = 26,898 closings + bank; frontier bank ~3.7 instr/target (chenshiyo 762013). Per-target cost rises with
  target/value_limit (x2.6 top vs bottom): near the limit no product fits, only +,-,/ closings.
- Frontier is a LOCAL optimum: peephole superoptimizer (windows <=10 instr + 2 new values + full re-allocation) finds 0
  gains on all 1,000 (762885); recombining public programs gives nothing (761295; our SANTA-005 agrees).
- Planted-maze test (762837): public Triwalk engine from a rough start ends 1.25x the planted program on big puzzles,
  but started from a different blueprint reaches 0.89x in 5 min. **The start basin decides big puzzles.**
- Public frontier is a monoculture (beam lineage + Triwalk forks). Top teams: "fresh starts beat more polishing",
  low-Jaccard recombination, ~1k CPU-h. Gap now: public 125,228 vs #1 122,651 (2.1 %).

## Mapped to us (hypotheses, not registered)
- R1 FRESH-BASIN (best bet): own constructor that is NOT the public beam lineage - Hcub-style choice of each bank value
  by estimated cost to all remaining targets (closing = bank product +/- nudge, or +,-,/ near the limit), random
  target orders/weights for diversity - then our own short polish; keep per puzzle only if strictly shorter.
  Targets first: puzzles with the lowest bits/instruction (most slack) and the most targets.
- R2 Exact small windows: ILP/CP-SAT addition-sequence model for the 5-8 bank values of one target group (tiny ILP),
  only where R1 leaves near-ties.
- Already killed, do not repeat: pool recombination/MILP (005), shared-value search (015), planted values (016),
  ML ranker rebuild (017-019), peephole (forum).
