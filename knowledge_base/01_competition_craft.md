# 01 Competition craft

Sources:
- the Kaggle Competitions guide;
- the Model Evaluation guide (7 notebooks);
- the Intro NLP guide (4 notebooks);
- arthurtok's stacking primer;
- sudalairajkumar's winning-solutions index.

## Learning path the guide recommends
1. **Getting Started competitions** (Titanic, Spaceship Titanic, NLP Disaster Tweets, Digit Recognizer) give a clean loop for practising submissions.
2. **Courses that end in a real submission:**
   - Intro ML, Intermediate ML and Feature Engineering, ending in the tabular House Prices competition;
   - Time Series, ending in Store Sales;
   - Game AI and RL, ending in ConnectX.
3. **Advanced:** sudalairajkumar's *Winning solutions of Kaggle competitions* notebook (`code/sudalairajkumar/winning-solutions-of-kaggle-competitions`).
   - It is an index of solution write-ups for past competitions, updated monthly, and the fastest way to find how a similar past problem was won.
   - It reads a dataset of links. The notebook itself only renders that dataset, so open it on Kaggle to browse.

## Validation (Model Evaluation guide, our emphasis)
- **One split is one practice test.** A single holdout can be lucky. K-fold gives K scores; report the mean and the standard deviation.
  - In the course's Titanic example, five folds give 0.80 / 0.80 / 0.80 / 0.81 / 0.85, mean 0.81, SD 0.02.
  - The SD is the noise floor: a change smaller than about 1 SD is not evidence.
- **Group the folds by the unit that is independent.** This is our standing practice, not the course's wording. Use prompts for NTL and tasks for Gemma; any near-duplicate structure needs `GroupKFold`.
- **Fit every preprocessing step inside the fold.**
  - The Intro NLP notebooks fit `CountVectorizer` and `TfidfVectorizer` on the whole dataset (`feature-extraction`, lines 54 and 108) and only split afterwards (`modeling-with-xgboost`). That leaks test-fold vocabulary and IDF statistics into training.
  - **Do not copy that pattern:** use a `Pipeline` so the vectoriser is refit per fold.
  - The same leak appears in the Advanced NLP notebooks: `vectorizer.adapt(...)` runs on the full dataset, with the comment "fit on full dataset for representative vocab", before `validation_split`.
- **Keras `validation_split` gotcha:** it takes the **last** 20% of the arrays, without shuffling. If the data is sorted by label, time or prompt, the validation set is biased. Shuffle first, or pass an explicit grouped `validation_data`.
- **Validation is only worth what its correlation with the leaderboard is worth.**
  - The course does not say this; our NTL history does. Gains measured out of fold (EXP-021 to EXP-043) did not transfer to the board.
  - Calibrate a local metric against board reads before trusting it.

## Metrics: what to remember
- **Regression:**
  - MAE: robust, same units as the target.
  - MSE/RMSE: punish large errors.
  - R² can be negative, meaning worse than predicting the mean.
  - Adjusted R² penalises useless features.
- **Classification:**
  - Accuracy misleads on imbalanced data; a 99/1 split gives 99% accuracy by always predicting the majority class.
  - Precision means few false alarms; recall means few misses.
  - F1 is their harmonic mean.
  - ROC/AUC is threshold-free separability; AUC 0.5 is chance.
  - Pick precision or recall by which mistake costs more (Type I vs Type II).
- **When metrics disagree:** first check imbalance, then the threshold. The default 0.5 threshold is rarely optimal, so tune it on validation folds only.
- **Balanced accuracy** (NTL's metric) is the mean of per-class recall. Every class counts equally, so a gain on a small class is worth as much as one on a big class, and losses on the other 15 classes can cancel a target-class gain (R1, 2026-11-14).
- **LLMs:** exact-match metrics do not apply to free text. Use semantic similarity, rubric judges or human grading (see `03`).

## Stacking (arthurtok primer, in its essentials)
1. **First level:** each base model produces out-of-fold (OOF) predictions on train, built with K-fold so no row is predicted by a model that saw it. Test predictions are the mean over the K fold models.
2. **Second level:** a meta-model (XGBoost in the primer, often logistic regression) is trained on the matrix of OOF predictions.
3. **Gains come from diversity.** Uncorrelated base models are what make a stack pay; check the correlation of OOF predictions first.
4. **The trap:** training base models on the full train set and stacking their in-sample predictions leaks the label into the meta-model.

Our NTL R2 integration needs exactly this. The S2 gate must sit on OOF probabilities of the incumbent, and at present only our 8B member has them.

## Practical checklist (synthesis)
- [ ] Read the rules page fully: limits, runtime, internet, licence, team merger and final-pick dates.
- [ ] Look up past competitions with a similar task in the winning-solutions index.
- [ ] Build the CV split around the true independent unit, and measure its SD.
- [ ] Get a trivial baseline on the board early, to check the local and board correlation.
- [ ] One change at a time, pre-registered, and compared on the same folds.
- [ ] Keep an OOF matrix of every model, for later stacking.
- [ ] Final picks: one robust (best CV) and one bolder, unless the rules require otherwise; for Gemma, one small model.
