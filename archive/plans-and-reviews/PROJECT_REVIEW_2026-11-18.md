# Project review — 2026-11-18

Written by Claude Code (GLM-5.3-Flash) after reading: `REVIEW_PACKET_2026-11-13.md`, `CLAUDE_CODE_TOPPER_PLAYBOOK_2026-11-13.md`, the full `kaggle/reports/EXPERIMENT_REGISTER.csv` (283 rows, EXP-001 through GEMMA/NTL-20261115), `kaggle/reports/STATUS.md`, the `kaggle_google/` quantum ledger, and the live Kaggle API state (submissions list + leaderboard) read today at ~12:00 UTC.

Nothing here is encouragement. Section 1 is the verified status. Sections 2–5 are criticism. Sections 6–8 are what I would actually do to climb.

---

## 1. Verified status (as of 2026-11-18, read live, not assumed)

### Gemma 4 Developer Agent (primary; entry deadline 11-25, finals 12-02)

| File | Draws (public, ~60 tasks) | Mean |
|---|---|---|
| g31b001 (public budget-fit 31B) | 0.17, 0.18 | 0.175 |
| g31b004 (public LB0.24 bundle, unmodified) | 0.17, 0.17 | 0.170 |
| g31b006 (g31b004 + edit guard v3) | 0.15 | 0.150 |
| E4B family (all bundles, 12+ submissions) | 0.03 – 0.06 | ~0.045 |
| combo50 (best E4B candidate) | 0.05, 0.05 | 0.050 |

- Board today: top **0.29** (Yurnero), a dense tier at **0.24** (~8 teams), rank 10 = 0.24. You are at 0.17/0.18 — roughly rank 2,400+.
- **C2 scored 0.17** (ref 58366897) — not yet recorded in the register. Per your own amendment A1 (threshold 0.040), **g31b001 already wins the pick**: gap 0.005 ≪ 0.040.
- **Slots missed: Nov 16 and Nov 17 had no submission.** The quota exhaustion (39.6/30 h, refresh 11-21) blocks the g31b009 *kernel*, but board *submissions* are independent of it. C3/C4 already carry a standing owner go from 2026-11-13 ("Yes, all four repeats"); `phasec_next.sh` simply was never re-run after the session closed. That is a process failure, not a resource failure.

### Name That LLM (deadline 2027-01-13/14)

- Best: **0.684**, an unmodified copy of a public notebook (ref 58296037), rank ~620/5,790. Top 0.769, rank 10 = 0.747.
- Your own models: 0.48–0.59 on the board. Every point above 0.592 on your account comes from copying public work (0.663 → 0.682 → 0.684).
- The GLM contrast-feature line: real signal (AUC 0.883/0.836–0.894 on 1,080 fresh rows, three-label recall 0.05 → 0.60), but the pre-registered full-refit BA gate failed twice. The gated S2 variant passed offline (+0.0157, lower bound +0.0026) and the S3 board test returned exactly 0.684 — which is **not evidence of anything**, because you could not confirm the guard ever changed a label on the scored run. You then closed NTL-053. That closure is premature under your own standards: the experiment returned "no information", not "no effect".

### Quantum (deadline 2027-01)

- v8 = 25.27821, rank ~1,020/2,991, built from pinned public circuits — **not prize-eligible**, and you know it. Own DQI generator closed at M2 (395k Toffolis vs the 151k gate). 20-Nov milestone correctly declared infeasible. Parked until after 12-02 — correct.

### Everything else

- PLE hackathon: NO-GO, correct (no dev credits, ~27M tokens/task).
- Provider-terms review for NTL: six provider ToSes read; risk correctly left OPEN.

---

## 2. The blunt verdict

**Your process is excellent and your results are poor, and the process is partly why.**

Since 2026-10-21 you have run ~180 registered experiments. The complete list of board-score gains on your account in that period:

1. Switching Gemma from E4B to 31B (someone else's bundle, copied): 0.05 → 0.17.
2. Copying progressively better public NTL notebooks: 0.663 → 0.682 → 0.684.

Everything else — ~30 E4B bundles, ~10 edit-mechanism arms, guard v7/v8/v9, reproduce-first, budget40, graph navigation, LoRA 4B/8B, sibling specialists, self-training, prior-shift, S3 re-rank — produced **zero** board points. Several were correctly killed by your own gates. That is not a fluke; it is a pattern with three root causes:

**(a) You are testing mechanisms that are smaller than your instruments can see.**
The 51-task paired rig has a minimum detectable effect of ~5 tasks (your own number, GEMMA-20261114-005 era). The mechanisms you keep registering have priors of 1–3 tasks. Result: INCONCLUSIVE, over and over — reproduce-first (20 vs 20), budget40 (20 vs 19), guard v7 (7 vs 9), editplan v1–v3 (3–4 vs 8). You knew this before registering each one (the register even records "P(inconclusive) ~70%"). Running an experiment you have pre-declared to have a 70% chance of being uninformative, ten times, is activity, not research.

**(b) The real bottlenecks are proven, and they are not the ones you keep attacking.**
Your own dense-metric rows are unambiguous:
- Localisation is *not* the bottleneck (file-hit 25–29 of 38; graph stage-0 closed with the oracle ceiling at +0.051).
- Budget is *not* the bottleneck (0 of 577 E4B runs hit 480 s; 31B mean 211 s of a 6-min/task allowance; budget40 +1 = noise).
- **Patch correctness given the right file is the bottleneck** (resolved-given-file-hit ≈ 30% for E4B; 31B failures "edited the gold region yet failed", 23/31 verified only with self-written scripts).
The one live mechanism aimed at that bottleneck — g31b009 regress (verify against the repository's own tests) — is pre-registered, built, and has been stuck for 3 days on quota. It should be the single highest-priority GPU item on 11-21.

**(c) Every gain came from external artifacts, and you are not spending enough slots on the external frontier.**
The 0.24 tier exists and is reachable by *someone* with 31B — SAVE and Alberth Moreira hit 0.24 on Nov 16 with what appears publicly to be the same bundle family that scored 0.17 for you twice. Either their private half of the public board is luck (SD ~2 tasks → 0.24 is +3.5σ over 0.17, unlikely for 8 teams) or their exact artifact differs from what you pulled. You fetched one 0.24 notebook on 11-09 and stopped. There is a live question — "what exactly separates the 0.24 tier from the 0.17 copies?" — that you have spent one submission and a few read-only notebook pulls on, versus ~40 submissions and ~100 GPU-hours on your own mechanisms. That ratio is backwards.

---

## 3. Gemma-specific criticism

**3.1 The E4B line was a sunk-cost trap and the small-model bonus is still one.**
You spent ~12 of your scarcest slots (1/day) on E4B scores between 0.03 and 0.06, before your own NOTE-2026-11-06 concluded "no public E4B/E2B bundle above 0.06 exists" and "the 0.10 small-board ties look like noise-top". The stop rule eventually fired on 11-13 — good — but only after ~2 weeks. Worse: **the planned final pair still reserves one of two finals for combo50 (0.05, 0.05).** Do the arithmetic with me:

- To win the small-model bonus you need the *top* small-model entry. The leader is at 0.117 and you are at 0.050, a gap of 4 tasks on 60, with no E4B mechanism on the table that has ever moved more than 1 task. P(win) ≈ 0.
- So combo50 as a final pick has EV ≈ 0 for the bonus, and it *forfeits* the main-prize lottery ticket that a second 31B candidate would carry.
- The only argument for combo50 is "the rules require E4B among the picks to be eligible for the bonus". Eligibility without a chance of winning is not worth a final slot. If you want to keep the ticket, fine — but make that a conscious owner decision with this math in front of you, not a default.

**3.2 The phase C pick rule is now decided; C4 is nearly dead weight.**
With A1's threshold and 0.005 gap, g31b001 wins unless g31b004's remaining draws produce a ≥0.040 swing — C3 (g31b001) is still useful as a third variance draw on your likely final artifact, but C4 (g31b004) cannot plausibly flip the pick and should be repurposed. What to repurpose it to: see section 6.

**3.3 You still have not characterized 31B variance.**
All your noise-floor talk (SD 0.025, "1.5 tasks") is an *E4B* estimate transferred by assumption — your own playbook section 3.2 flagged this, and you still wrote "board SD ~1.5 tasks" into 31B decision rows. g31b001's 0.17/0.18 pair suggests 31B per-draw spread may be ~1 task, which would make several of your "not distinguishable" calls needlessly conservative and the 0.24-tier gap (+4 tasks) less hopeless than it looks. Three draws on the final artifact (C3 plus 12-01/12-02 kept free — good) partially fixes this. Record `s` explicitly when C3 lands, as A1 instructs.

**3.4 The untested Gemma levers that could plausibly add ≥3 tasks** (answering review-packet question 4 honestly):
1. **g31b009 regress (repo-test verification)** — aimed exactly at the proven bottleneck; paired arm built; run on 11-21. Highest EV per GPU-hour left on the board.
2. **The 0.24-tier artifact hunt** — systematic: pull every public notebook/team description above 0.18, diff prompts/configs/model ids against g31b001, and if a difference exists, one board slot on it. You did this once for one notebook. The tier is 8 teams deep; the information is sitting in public.
3. **Sampling on 31B**: temperature 0.0 was only ever tested as an E4B mechanism arm (O2). One board slot on g31b001 + temp 0.0 is cheap, mechanism-plausible (less drift into wrong-patch territory), and untested.
4. **Empty-patch fallback agent**: 4–12% of tasks end with an empty/NO_PATCH patch (base 4, repro-first 9 of 51). A same-variant second agent invoked only when the primary is about to submit an empty patch costs almost nothing in the 12 h budget and converts a couple of tasks at most — but it is the only multi-agent idea that fits your measured runtime profile.
I do *not* recommend more call/time-budget arms: you have measured that the cap binds only on loops, and budget40 came out +1.

**3.5 Finals-day risk is unmanaged.**
The plan "keep 12-01/12-02 free" is good, but the *selection itself* (picking the two finals in the Kaggle UI, confirming model variant and hashes) has no runbook. Two deadline miss-modes exist: picking a stale ref, or picking the right bundle but the wrong submission. Write the half-page selection runbook before 11-25, not on 12-01.

---

## 4. NTL-specific criticism

**4.1 Closing NTL-053 on a no-information result is the opposite of your own standards.**
The S3 board test scored exactly 0.684 — the incumbent's exact value. You yourself wrote "the shorter-than-expected wall time makes a fallback plausible" and "we cannot tell whether S3 changed labels". A gate that may have silently disabled the treatment is a **broken experiment**, not a null result. Your register has an explicit category for this (EXP-036: "BLOCKED/INVALID, not a measurement"). NTL-053 got closed as if it were a null. Fix:
- Instrument the kernel: log, per gated row, `incumbent_label`, `s3_label`, `changed y/n`, and write it as a kernel output artifact.
- Resubmit once. If `changed` is all zeros → real null, close for good, and you've learned the gated rows don't exist on the board. If labels changed and the score stayed 0.684 → the S2 gain does not transfer to the incumbent; close with real evidence. Either way you get a definitive answer for ~1 day and one of five daily slots. NTL submissions are 5/day and you are using ~1/day — this is the cheapest definitive experiment left in the whole portfolio.

**4.2 Accept the strategic ceiling or attack it deliberately.**
The gap to rank 10 is 0.063 ≈ exactly the GLM-trio recall deficit. Your contrast features move that trio by +0.19–0.25 recall but cost ~4.3 h of the 9 h scoring budget and have never improved overall BA offline on a full refit. The honest options:
- One instrumented S3 attempt (4.1), then **stop**; or
- A fundamentally different integration (distill the contrast into a cheap feature, e.g., train a small classifier on the 1,440 scored rows to mimic the GLM log-prob gap — costs seconds at inference, may keep part of the signal). This is the only NTL idea I'd add to the ledger, and only after 4.1 resolves.

**4.3 Protecting the pick.**
The 0.684 copy reproduced identically twice (0.684, 0.684). adapt_w 1.0 is worth ≥0.010 (your own ablation) — do not ship any variant that touches it. Your two identical reads showing zero same-code spread is a genuinely good result; keep it.

---

## 5. Process criticism

1. **Slots died with sessions, three times.** Power failure (11-10/11), WSL restart (11-13), session close (11-15). Each cost real submissions. A standing owner go plus `phasec_next.sh` exists precisely for this; it must be hosted somewhere that survives the Claude session — the cloud-ubuntu-us VM already runs your graders; a one-line cron there (allowlisted bundle + sha256 + "no PENDING today") removes this entire failure class. Do not build anything fancier.
2. **The register records pending rows as "PENDING" and then nobody closes them.** C2 is still "PENDING" in the register while the score has been visible since ~11-16. A stale register erodes the one asset that makes this project auditable.
3. **Register hygiene is otherwise the best thing in this repo.** Append-only corrections, amendments before results, provenance manifests, licence chase-downs (the jday96314 forum hunt was thorough). I want to be clear: the discipline is not the problem. The *experiment mix* is.
4. **Underpowered local arms kept getting funded after their powerlessness was documented** (EXP-033a, the MDE table, PORTFOLIO_CRITIQUE). Each new edit-mechanism arm should have had to argue "effect size ≥ MDE" before a GPU-hour was spent. Most couldn't have.

---

## 6. What I would do, in order (2026-11-18 → 12-02)

**Today (no GPU needed):**
1. Submit **C3 = g31b001** (sha256 58272998…, already under the 11-13 standing go) — recovers the lost slots and adds a third draw on your likely final artifact.
2. Record C2's 0.17 in the register; append the C2-result row.
3. Fix the NTL S3 instrumentation (section 4.1) and submit it — one of five NTL slots.

**11-19 → 11-20 (board slots, no GPU):**
4. Slot: **g31b001 + temperature 0.0** (new pre-registration row first; one line, single change).
5. Slot: the best artifact found by the **0.24-tier hunt** (pull + diff public notebooks ≥0.18; if nothing differs, spend the slot on a g31b001 third/fourth draw instead).

**11-21 (quota reset — the important day):**
6. Push **g31b009 regress arm only** (base_full traces already exist from the Kaggle base arm — no need to re-run the base). ~4 h quota. Score with the frozen `paired_eval55.py` rule.
7. If MEETS: submit g31b009 as the 11-22 slot; it then competes with g31b001 for a final pick on mean + robustness.

**11-23 → 11-30:**
8. Repeat draws of the leading 31B artifact to bank variance knowledge; keep one slot for any mechanism that survived its gate.
9. Decide the **combo50 question** (section 3.1) explicitly, in writing, with the EV math. Default recommendation: second 31B candidate over combo50, unless the owner accepts a ~0% bonus ticket.

**12-01 → 12-02:**
10. Nothing new. Selection runbook (section 3.5): two picks, hash-verified, recorded in the register before pressing confirm.

**After 12-03:** quantum decision (round12 rebuild vs close) and the NTL endgame (0.684 pick + whatever 4.1 taught you), per the existing park decision.

---

## 7. Answers to the review packet's questions (short, since you asked a reviewer to attack them)

1. *4 slots on identical 31B repeats?* Two were justified (they produced the A1 threshold and the first 31B variance hint); the remaining two are not — see 3.2/6. A 3-draw mean with SD ~1.5 tasks separates ~0.04, i.e., it can certify "clearly worse", not "clearly better".
2. *0.017 tie rule?* Correctly amended to 0.040 before the draws — this was good pre-registration discipline. With C2 in, the gap (0.005) is far inside noise; the pick should also weigh robustness (g31b001 is the simpler, directly-verified artifact).
3. *combo50 as the E4B pick?* Statistically defensible; strategically ~worthless (3.1). Owner call.
4. *Missed E4B lever worth +3 tasks?* No — and your data has now closed every E4B avenue I can name. The E4B ceiling on this scaffold is ~0.05–0.06.
5. *R1 sample size?* 60/label with prompt clustering gives ~±0.03 on macro-BA — adequate to detect the +0.0157 S2 effect marginally, and R1 did its job (primary failed, S2 passed). The S2 gate "BA not lower" is fine as a point-estimate rule, and the one-sided bound you added for S2 is the right upgrade.
6. *Cheapest path if R1 passes?* You did it (S2 → S3). The failure was in instrumentation, not design — see 4.1.
7. *Quantum extract under 151k?* Outside my competence to assert; your lower-bound analysis of the J-fraction family and the decision to close were consistent. The 889Q/round12 external leads remain the only reopening paths, and the park-until-12-03 decision is right.
8. *Process rules too early/late?* The stop rules fired correctly. The failure mode is the opposite of what you feared: not stopping too late, but spending on experiments whose informativeness was already known to be low.

---

## 8. One-paragraph summary

You have built an unusually honest research operation around three competitions, and it has produced two real board gains in four weeks — both from adopting external artifacts, none from internal mechanisms, while the internal mechanism programme consumed the majority of slots and GPU-hours on effects smaller than your own instruments' resolution. With 14 slots and ~2 GPU-quota cycles left before the Gemma finals, the climbing move is not another small mechanism: it is (a) recover the slot cadence, (b) run the one mechanism aimed at the *proven* bottleneck (g31b009), (c) hunt the 0.24-tier difference in public, and (d) make the final-pair decision an explicit EV calculation instead of a default that spends half your prize eligibility on a 0.05 ticket against a 0.117 leader.

*Files referenced: kaggle/reports/EXPERIMENT_REGISTER.csv; kaggle/reports/STATUS.md; reports/GEMMA_POST_B2_PLAN_2026-11-13.md (+A1); reports/results/g31b_paired_modal.md; reports/results/g31b_budget40.md; reports/NTL_* result JSONs; live Kaggle API reads 2026-11-18.*
