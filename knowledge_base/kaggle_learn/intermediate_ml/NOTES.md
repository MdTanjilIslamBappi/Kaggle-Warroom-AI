# Intermediate Machine Learning (Kaggle Learn)

The data for every exercise is the Iowa house prices set (home-data-for-ml-course). Answers are in ../answers/iml_ex*.json.

## 1. Introduction (lesson + exercise: Kaggle grader "Correct" on 2026-12-04)
- The exercise compares 5 RandomForest variants by validation MAE. Best is model_3 (n_estimators=100, criterion='absolute_error').
- The lesson: pick models with a held-out split, never with training error. When the metric is MAE, the loss can match it (criterion='absolute_error').
- **Apply to our comps:** match the training loss to the scored metric. Examples: NTL uses balanced accuracy, so use class weights; GGA uses its score.

## 2. Missing Values (lesson + exercise: all 6 checks "Correct" on 2026-12-04)
- Facts from the data: train has 1168 rows; 3 columns have missing values (LotFrontage 212, MasVnrArea 6, GarageYrBlt 58), 276 in total.
- Validation MAE: dropping those columns 17,838; median imputation 17,792. The lesson's "imputation + missing indicator" is the third method.
- Dropping a column can beat mean imputation when the missing value itself means something. Example: a missing GarageYrBlt means "no garage", and filling 0 or the mean hides that.
- **Apply to our comps:** treat "missing" as a feature, not noise. Add an is_missing flag column, and let tree models (LightGBM/XGB) handle NaN natively instead of imputing. NTL tabular features and the Fraud set both have missing patterns that may carry signal.

## 3. Categorical Variables (lesson + exercise: checks "Correct" on 2026-12-04)
- Validation MAE on house prices: one-hot on columns with fewer than 10 levels = 17,525. This beat ordinal encoding and dropping the categoricals.
- Ordinal encoding fails when validation has levels never seen in training (Condition2, RoofMatl, Functional). Either drop those columns or use `OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)`.
- Cost of one-hot = rows x (levels - 1) extra entries. For 1e4 rows and 100 levels that is 990,000; ordinal adds 0.
- Remember: sklearn >= 1.2 uses `sparse_output=False`, and the column names must be cast to str after concat.
- **Apply to our comps:** for high-cardinality IDs (Fraud card/merchant ids, NTL categories) use target or frequency encoding fit inside the CV folds, or the native categorical support in LightGBM/CatBoost. Do not one-hot them. Unseen test levels need an explicit "unknown" bucket.

## 4. Pipelines (lesson + exercise: checks "Correct" on 2026-12-04)
- `ColumnTransformer` takes (numeric: SimpleImputer(median)) and (categorical: Pipeline[most_frequent imputer -> OneHotEncoder(handle_unknown='ignore')]). Put it in a `Pipeline` with the model, and call fit/predict once on the raw frames.
- Validation MAE: the baseline (constant imputer + RF100) is beaten by median imputer + RF500 at **17,348**.
- A pipeline is the guard against leakage: preprocessing is fit only on the training fold, both inside cross_val_score and at test time.
- **Apply to our comps:** wrap every tabular model (NTL tabular head, Fraud) as a sklearn Pipeline so that CV refits the encoders and imputers for each fold. This prevents silent leakage of target encoding into the CV score.

## 5. Cross-Validation (lesson + exercise: complete on 2026-12-04, Kaggle unlocked the next lesson)
- `get_score(n)` = mean 3-fold CV MAE of Pipeline(SimpleImputer, RF(n)), for n = 50..400.
- The curve is noisy: 18,354 at 50, a peak of 18,395 at 100, the **best 18,249 at n=200**, then flat at about 18,270 up to 400. Differences of about 100 MAE are inside fold noise.
- CV costs k times the compute but removes split luck. Use it on small data (<~10k rows); a single hold-out is enough on large data.
- **Apply to our comps:** report CV mean ± sd and never chase gaps smaller than about 1 sd (same lesson as the Gemma board-noise rule). For hyperparameter picking, choose the flat region, not the single minimum. Use the same folds (fixed seed) for every arm so comparisons are paired.

## 6. XGBoost (lesson + exercise: complete on 2026-12-04, all 3 steps graded Correct)
- Default `XGBRegressor(random_state=0)`: MAE **18,162**. With `n_estimators=1000, learning_rate=0.05`: MAE **17,224** (-5%). With `n_estimators=1` (the deliberate "break the model" step): MAE 42,678.
- Default levers: many trees with a small learning rate, plus `early_stopping_rounds` on a validation set, plus `n_jobs`. The lesson's early-stopping pattern is `fit(..., eval_set=[(X_valid,y_valid)])`; in xgboost >= 2 `early_stopping_rounds` goes in the constructor.
- **Apply to our comps:** the GBDT baseline for any tabular comp (Fraud, NTL meta-features) should be lr 0.02-0.05 with early stopping on CV folds, not defaults. Refit on all the data with about 1.1 x the mean best iteration.

## 7. Data Leakage (lesson + exercise: complete on 2026-12-04; Kaggle shows the **course finished**)
- **Target leakage:** a feature that only exists *after* the target is known. Examples: the "average sales price in the neighbourhood" feature includes the house's own price; "took antibiotics" when predicting pneumonia.
- **Train-test contamination:** preprocessing fitted on validation or test rows. Fix it with fit-inside-fold pipelines.
- Warning sign: a CV score that is "too good" (e.g. 98% on credit-card data, driven by the `expenditure` column). Find the single dominant feature and ask *when* it becomes known.
- The exercise questions were scored on reasoning. In q4, patient-level aggregates of surgeon outcomes leak the target unless they are computed only from *prior* surgeries.
- **Apply to our comps:** for any aggregate or target-encoded feature, compute it from out-of-fold or strictly earlier rows. For time-ordered data (Fraud), use time-based folds. In Santa/ConnectX replays, opponent stats must come from games *before* the one being predicted (CX-016 step 1).
