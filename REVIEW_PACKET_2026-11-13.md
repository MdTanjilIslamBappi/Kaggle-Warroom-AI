# Review packet for ChatGPT, 2026-11-13

**What this is:** a self-contained summary for an outside review, to be pasted by the owner. Nothing has been sent to ChatGPT by us.

**How it was built:**
- Every number comes from our experiment register (`reports/EXPERIMENT_REGISTER.csv`) or from Kaggle scores read with the CLI.
- Nothing here has been reviewed by ChatGPT or anyone else yet.
- Plans marked "pre-registered" were written and committed before the result they act on.

**What we ask of the reviewer:**
- Attack the plans and the decision rules in section 4.
- Look for errors of reasoning, of statistics, or of omission.
- Please say where you would act differently and why.
- We do not need encouragement or a summary back.

## 1. Gemma 4 Developer Agent (Kaggle; primary)
**The task**
- Submit an agent bundle that drives a Gemma 4 model on software-engineering tasks.
- The score is the fraction of hidden tasks solved. The public board uses about 60 tasks, so 1 task is about 0.017. The private half, about 60 other tasks, decides the final ranking.
- Each team may make one submission per UTC day, with one pending at a time.

**Prizes and dates**
- Two final picks must be made by 2026-12-02 23:59 UTC. The entry deadline is 2026-11-25.
- A separate small-model prize needs one of the two picks to use E4B or E2B.
- The small-model board is led at 0.117. Our signal bar for E4B is 0.10.

**Scored record** (each draw is one submission of an identical file, checked by sha256)

| File | Model | Draws | Mean |
|---|---|---|---|
| g31b001: public budget-fit bundle, unmodified (Apache-2.0) | 31B | 0.17 | 0.17 |
| g31b004: public bundle reported at LB 0.24, unmodified | 31B | 0.17 | 0.17 |
| g31b006: g31b004 + our edit-call guard v3 | 31B | 0.15 | 0.15 |
| combo50: our E4B bundle | E4B | 0.05, 0.05 | 0.05 |
| e4b budget-fit port | E4B | 0.05, 0.05, 0.03 | 0.043 |
| E4B safety-rules bundle (hash not recorded, excluded) | E4B | 0.06 | 0.06 |
| B1: g31b004's prompt ported to E4B | E4B | 0.05 | 0.05 |
| B2: E4B budget-fit + edit guard v3 | E4B | pending | |

**What we know about noise**
- From repeated E4B draws, one draw has an SD of about 0.025 (about 1.5 tasks).
- The 0.24 reported for g31b004 did not reproduce: it scored 0.17.

**Other observations**
- Locally, 0 of 577 E4B runs hit the 480 s time budget.
- The 28-call cap binds only on loops.

**Pre-registered stop rule (GEMMA-20261112-002)**
- If B1 and B2 are both below 0.10, there is no B3 and E4B prompt-porting stops.

**Pre-registered post-B2 plan (GEMMA-20261113-002)**

*Case S: B2 below 0.10.*
- **Phase C:** four identical-file 31B repeats, in the order g31b001, g31b004, g31b001, g31b004. Each gets a hash check and no retry on error.
- **31B pick:**
  - the higher 3-draw mean;
  - g31b001 if the gap is under 0.017;
  - the other file if one errors twice.
- **E4B pick:** combo50, with no E4B slots spent.
- **After phase C:**
  - nothing new without a written mechanism note and its own pre-registration;
  - 12-01 and 12-02 are kept free.

*Case B: B2 at 0.10 or more.*
- B3 repeats B2's file first. Phase C follows.
- **E4B pick:** B2's file if the B2/B3 mean is at least 0.10, otherwise combo50.

*Not in the plan:*
- new E4B prompt ports;
- LoRA fine-tunes;
- graph tools;
- local single-GPU 31B runs as a stand-in for the board, because the scorer is multi-GPU.

## 2. Name that LLM (Kaggle)
**The task:** label which of about 18 LLMs wrote each passage.

**Our position**
- Best is public 0.682, from an unmodified copy of a public notebook.
- Our own LoRA models scored 0.48 to 0.59 on the board.
- The board's top is about 0.755.

**Hypothesis (NTL-053)**
- Real-model likelihood features from public GGUF weights may separate the confusable group: glm-5.3, glm-5.3-flash and one Claude model.
- The weights are GLM-5.3-Flash and GLM-5.3 (MIT licence).
- We wrote our own PyTorch port of both architectures, checked against llama.cpp to within 5e-5. They run as Kaggle GPU kernels that stream the weights layer by layer.

**Results so far, on 360 passages with GroupKFold by prompt**

| Step | What was tested | AUC | Stack test (three-label acc.) | Balanced accuracy | Verdict |
|---|---|---|---|---|---|
| A | single-model log-likelihood | 0.720 (glm-5.3-flash) | | | gate failed |
| B | two-scorer contrast features | **0.883** (glm-5.3) | +0.25 (glm-5.3 recall 0.05 to 0.60) | **-0.011**, CI spans 0 | registered rule needs both: failed |

**Retest R1 (pre-registered as NTL-20261112-002, runs from 2026-11-14)**
- **Data:** 1,080 new passages, 60 per label, disjoint from the old 360.
- **Rule:** the same as step B, judged on the new rows only. All three must hold:
  - AUC of at least 0.85 for glm-5.3 or glm-5.3-flash;
  - three-label accuracy gain of at least +0.15;
  - balanced accuracy not lower.
- **No submission** follows from it either way.

## 3. Quantum circuit compilation (Kaggle)
**Board standing**
- Our board entry is 25.27821.
- It uses pinned public circuits, so it is not prize-eligible.

**Plan W4-G1:** write our own prize-eligible generator for the dqi task (decoding over GF(2^12)).

**How it went**

| Step | What | Result |
|---|---|---|
| M0 | build the reference | passed |
| M1 | own 42-AND multiplier, scan | passed |
| M2 | in-place Euclid extract, synthesis and conversion | failed: needs 151k Toffolis or fewer for all forward stages together |

The M2 numbers:
- Our best family was an in-place J-fraction extract with block Moebius steps. The ideas come from an Apache-2.0 public source and were reimplemented in our own code.
- It costs about 395k Toffolis for extract and conversion.
- A lower bound with the boundary term free still gives 153k for the extract alone.

The line was closed on 2026-11-12. It reopens only with an extract idea that has a costed path under 151k at about 885 qubits.

## 4. Questions for the reviewer
1. **Gemma, 4 slots on repeats.** We plan to spend 4 of about 19 slots on identical 31B repeats. The purpose is to choose between two files that each scored 0.17.
   - With an SD of about 0.025 per draw, is a 3-draw mean able to separate them?
   - Is it better to submit one new 31B mechanism change instead? If so, which change, and what evidence would justify it?
2. **Gemma, the 0.017 tie rule.** Is the tie rule sensible, or should the pick be based on something other than the public mean, given that the private half decides?
3. **Gemma, the E4B pick.** Is combo50 (0.05, 0.05) the right E4B pick? We excluded a single 0.06 draw because its file cannot be identified with certainty.
4. **Gemma, ideas we may have missed.** Is there an E4B lever we have not considered that could plausibly add about 3 tasks? Prompt ports, the time budget and the call cap are already ruled out by data.
5. **NTL, the R1 test itself.**
   - Is 1,080 passages (60 per label) enough to detect a real balanced-accuracy gain?
   - Is "balanced accuracy not lower" well posed when the gain is concentrated in 3 of 18 labels?
6. **NTL, if R1 passes.** What is the cheapest sound way to turn these features into a board gain, given that scoring the full test set needs an estimated 10 or more GPU hours?
7. **Quantum.** Can you name any extract method for the continued-fraction / Berlekamp–Massey step over GF(2^12), on 70-word syndromes, that is plausibly under 151k Toffolis in place?
8. **Process.** Is anything in the rules above likely to make us stop too early or keep going too long?
