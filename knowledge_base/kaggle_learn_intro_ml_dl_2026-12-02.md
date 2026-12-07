# Kaggle Learn: Intro to ML + Intro to DL (read in full 2026-12-02 ~18:30 GMT+6)

Read via Chrome, all 7 ML lessons (Becker/Cook) + 6 DL lessons + TPU bonus (Holbrook). Summary in own words.

## Course content (one line per lesson)
- ML1 how models work: decision tree, leaves = group averages.  ML2 pandas describe.  ML3 define/fit/predict/evaluate, fix random_state.
- ML4 validation: in-sample MAE ~435 vs held-out ~266k on the same tree: never score on training data.
- ML5 under/overfit: sweep max_leaf_nodes [5,50,500,5000] on held-out MAE, keep the minimum (500).
- ML6 random forest: averaging many trees beats best single tree (191.7k vs ~244k), works at defaults.
- ML7 competitions: submit.
- DL1-2 linear unit, dense+ReLU stacks.  DL3 loss vs optimizer, minibatch/epoch, LR and batch size matter most, Adam default; scale inputs to common range.
- DL4 learning curves: train-vs-val gap = noise learned; capacity (wider vs deeper); EarlyStopping(min_delta, patience, restore_best_weights) with a huge epoch budget.
- DL5 dropout = implicit committee/ensemble; batchnorm stabilises/speeds training, can replace input scaling.
- DL6 binary: train on smooth cross-entropy, report accuracy (non-smooth metric can't be a loss).
- Bonus TPU: Wide&Deep (linear model beside a deep net), 8 replicas, batch per replica power of 2, steps_per_execution=256, tf.data cache/shuffle/prefetch, EarlyStopping(patience 2) + ReduceLROnPlateau(factor 0.2); epoch 1 163 s (compile) then ~28 s.

## Mapped to our open work (proposals, not yet tested)
1. SANTA-018 ranker: bag/seed-average several LightGBM rankers (RF/dropout committee idea) and use the committee in greedy/beam; select num_leaves and stop rounds on the ROLLOUT finish rate (ML5/DL4 on the deployed metric), not top-1.
2. Proxy-loss vs real metric (DL6): ranker trains on logloss, judged on finished programs; the gap is exposure bias -> DAgger (running).
3. NTL: Wide&Deep = TF-IDF linear logits beside the LLM logits; early stopping with restore-best on fold-0 every N steps + in-kernel wall guard; first epoch includes compile time (TPU lesson: 163 s vs 28 s) -> step-time probes must exclude step 1.
4. TPU: 13.95 h left this week while GPU is 0 until 12-05 06:00 GMT+6.
