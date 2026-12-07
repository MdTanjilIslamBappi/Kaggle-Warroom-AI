# Machine Learning Explainability (Kaggle Learn, done in Chrome on the owner's account)

## 1. Use cases (tutorial read 2026-12-04)
Insights are used for debugging, informing feature engineering, directing data collection, human decisions and building trust.
- Example: in a loan-default competition with anonymised f1..fN, explainability showed that f527 and f528 were tangled together, which pointed to the "golden feature" f527 - f528. **Apply:** on anonymised comps, look for interacting top pairs and try their differences and ratios.

## 2. Permutation importance (exercise complete on 2026-12-04; Q2 graded Correct)
- After fitting, shuffle one validation column and measure the drop in score. It is cheap and model-agnostic. `eli5 PermutationImportance(model, random_state=1).fit(val_X, val_y)`; sklearn has `sklearn.inspection.permutation_importance`.
- NYC taxi (RF): dropoff_lat 0.84, pickup_lat 0.83, pickup_lon 0.59, dropoff_lon 0.54, passenger_count about 0. Latitude matters more because Manhattan trips run mostly north–south, so latitude spread means distance.
- Adding abs_lat_change and abs_lon_change (distance) makes those features dominate, and the location features shrink.
- Feature scale does **not** change permutation importance for trees. High importance also does not say *direction* or *per-unit cost* (Q6).
- **Kaggle gotcha:** running Run All twice in a row left the kernel stuck (the eli5 cell ran for more than 2 minutes). Fix: Run > Restart & clear outputs, then a single Run All.

## 3. Partial dependence plots (exercise complete on 2026-12-04)
- PDP: vary one feature over a grid while holding the other rows' data, then average the predictions. Use `sklearn.inspection.PartialDependenceDisplay.from_estimator(model, X, [feat])`; a 2D version takes `[(f1, f2)]` and draws a contour plot.
- Taxi: every coordinate PDP is **U-shaped**. The model has no distance feature, so a coordinate acts as a proxy for "far from the centre", which means a longer trip. On the 2D pickup_lon × dropoff_lon PDP, contours follow the diagonal (same longitude means a short trip). Q3: a ride from -73.955 to -74 would be about **$6 cheaper** if it started at -73.98 (the grader rejected my first guess of 15).
- After adding the abs_lat_change and abs_lon_change features, the pickup_longitude PDP flattens: distance now explains the effect.
- Q5/Q6 lessons: (a) PDP can be flat while permutation importance is high. With y = X1·X2 on symmetric data the PDP of X1 is flat, but shuffling X1 hurts the model, because interaction effects average out in a PDP. (b) You can build data so the PDP shows any shape (a piecewise function).
- **Apply:** use a PDP plus an ICE (individual conditional expectation) view to spot proxy features. When a coordinate or ID feature shows a U-shape or similar, engineer the hidden variable (distance, group size) explicitly.

## 4. SHAP values (exercise complete on 2026-12-04)
- SHAP decomposes one prediction: prediction = base value + sum of the per-feature SHAP values. `shap.TreeExplainer(model).shap_values(row)`; `shap.force_plot(explainer.expected_value[1], sv[1], row)`. For deep models use DeepExplainer; for any model use KernelExplainer (slow, approximate).
- Hospital readmission exercise: permutation importance shows number_inpatient as the top feature. Its PDP rises, and so does the time_in_hospital PDP (but only weakly). A `patient_risk_factors(model, row)` helper returns a force plot for a single patient.
- **Version gotcha:** newer shap returns an ndarray of shape (n, features, classes) for classifiers, while older versions return a list per class. Normalise with `[sv[...,k] for k in range(sv.shape[-1])] if isinstance(sv, np.ndarray) and sv.ndim == 3 else sv`. Do **not** use `np.ndim(list)`, which also gives 3 and then crashes on `.shape`.

## 5. Advanced SHAP (exercise complete on 2026-12-04; Q1 graded Correct; course finished)
- **Summary plot** (a beeswarm: each dot is a row × feature; x = SHAP value, colour = feature value). It shows the spread of effects, not just the average. diag_1_428 (heart failure) has a bigger *range* of effects than payer_code_?, even though few rows have it. Range of effects ≠ permutation importance: a rare feature with a huge effect can have low permutation importance.
- **Dependence contribution plot** (`shap.dependence_plot(feat, sv[1], X, interaction_index=other)`): x = feature value, y = its SHAP value, colour = the interacting feature. A "jumbled" vertical spread at a fixed x means interactions (num_lab_procedures). In Q5 a downward slope among pink dots and a flat one among blue dots means the effect depends on other_feature.
- In this data num_medications has a wider effect range than num_lab_procedures.
- **Apply in our comps:** (1) a shap summary on the OOF model tells which features need interaction terms; (2) a per-row force plot on the worst OOF errors diagnoses leakage and proxy features; (3) use a TreeExplainer on LightGBM/XGB (`pred_contrib=True` is the native, fast path in LightGBM).
