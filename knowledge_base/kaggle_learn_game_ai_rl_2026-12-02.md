# Kaggle Learn: Intro to Game AI and Reinforcement Learning (read 2026-12-02)

I read all 4 lessons plus the Halite bonus, full text, in Chrome. Source: kaggle.com/learn/intro-to-game-ai-and-reinforcement-learning.

## Lessons (short)
1. **Play the Game (ConnectX).**
   - An agent is `agent(obs, config) -> int`.
   - An invalid move loses the game at once.
   - Evaluate with win % over many rounds, swapping who goes first: middle-only 0.65 (35 invalid plays) vs leftmost-valid 0.82 against random.
2. **One-step lookahead.**
   - Score every valid move with a hand-made heuristic and break ties at random.
   - Window heuristic: +1e6 for four in a row, +1 for an open three, −100 for an opponent open three.
   - 0.96 vs random.
   - Tune the heuristic by playing against it and fixing the bad moves you see.
3. **N-step lookahead (minimax, depth 3).**
   - Assume the opponent minimises your heuristic, so pick the move with the best worst case.
   - The heuristic gains −1e4 for an opponent four.
   - 1.00 vs random over 50 games. Cost grows as 7^depth; alpha-beta is the next step (left as an exercise).
4. **Deep RL (PPO, Stable-Baselines3, CNN policy).**
   - Reward: +1 win, −1 loss, −10 invalid move, +1/42 per surviving move (reward shaping for credit assignment).
   - 60k timesteps gives 0.68 vs random, weaker than the 1-step heuristic.
   - Invalid output falls back to a random valid move.
   - An agent trained against one opponent only learns to beat that opponent; self-play or diverse opponents are needed.
5. **Halite bonus.**
   - A state-machine bot: a ship switches COLLECT→DEPOSIT above 500 cargo and DEPOSIT→COLLECT below 200.
   - The gap between the two thresholds is hysteresis, which stops dithering. Each ship keeps its state between turns.

## Mapped to our work

### GGA (generalist-gaming-agent): pixels-only, real-time, 32 games, private = 16 unseen games
- **G1. Never waste a decision on an invalid or empty action.**
  - In lesson 1, an invalid move cost 35 games out of 100.
  - In GGA, an unparsable or invalid LLM output should fall back to a cheap valid action (the last good action, or a genre default), not `skip`.
  - Check: count skip/invalid steps in our local harness logs before any change.
- **G2. Modes with hysteresis (Halite).**
  - Keep an explicit per-game macro state (explore / exploit / recover-when-stuck) with separate enter and exit thresholds.
  - Use frame-difference or score change as the signal, so the agent does not flip strategy every 200 ms.
- **G3. Robust (worst-case) choice when unsure (minimax idea).**
  - When the brief gives a lose condition, prefer actions whose worst plausible outcome is safe.
  - Example: in action games, keep moving or dodging rather than standing still.
  - This is cheap as a reflex layer.
- **G4. Evaluate like lesson 1.**
  - Use many rounds and report variance; the Data page says sampled agents vary 0.001–0.01.
  - Tuning on the 4 sample games is the "trained vs random only" trap from lesson 4: it improves public, not private.
  - Any GGA change needs a held-out game set, not the samples.
- **G5. Shaped progress signal.**
  - The per-step +1/42 survival bonus helped PPO credit assignment.
  - Without a score API, a cheap pixel-change or survival-time signal could rank candidate reflex policies locally.
  - This is the idea behind the earlier GGA hold-out eval plan.

### Santa (ML-guided rebuild)
- **S1.** Lesson 4's "agent only beats the opponent it trained on" matches our exposure bias. A ranker trained on expert states fails on its own rollout states; DAgger (SANTA-018) is the fix already running.
- **S2.** Lookahead beats a greedy heuristic (0.96 at depth 1, 1.00 at depth 3). This is the SANTA-018 gate C beam-search arm: depth-k search over ranker top-m instead of greedy top-1. Use it only if the ranker gate passes, as pre-registered.

None of these is tested yet. Each needs its own pre-registered experiment before any claim.
