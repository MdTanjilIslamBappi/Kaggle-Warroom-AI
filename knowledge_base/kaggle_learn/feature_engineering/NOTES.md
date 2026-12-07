# Feature Engineering (Kaggle Learn, Ryan Holbrook): notes

Data: Ames housing (78 features, target SalePrice, metric RMSLE). Every exercise was run in Chrome and checked by Kaggle's grader.
Lesson 1 ("What is FE") has no graded exercise on the course page; our answers are in answers/fe_ex1.json.

## 1. What is feature engineering
- Feature types: OverallQual is ordinal, CentralAir binary, GrLivArea continuous, Neighborhood nominal, Fireplaces discrete.
- `TotalBaths = FullBath + BsmtFullBath + 0.5*(HalfBath + BsmtHalfBath)`: weight the parts by domain meaning rather than summing them blindly.
- Loop: discover (plots/MI), create, validate (CV), select.

## 2. Mutual Information (exercise complete on 2026-12-04; Kaggle unlocked the next lesson)
- MI (`mutual_info_regression`, with `discrete_features` set for integer columns) detects *any* dependence, not just linear, and measures each feature univariately.
- Ames top MI: OverallQual, Neighborhood 0.57, GrLivArea 0.50, YearBuilt 0.44, GarageArea 0.42, TotalBsmtSF 0.39, GarageCars 0.38, FirstFlrSF 0.37, BsmtQual 0.36, KitchenQual 0.33. The themes are location, size and quality.
- A low-MI feature can still matter through an **interaction**. BldgType alone is weak, but its slope with GrLivArea differs by type (per-category lmplot trend lines diverge); with MoSold it does not.
- **Apply to our comps:** run MI as a quick first screen on any new tabular table (Fraud, NTL meta-features); use per-group trend plots to find interactions worth an explicit product feature. MI is univariate, so never drop a feature on MI alone.

## 3. Creating Features (exercise complete on 2026-12-04; graded Correct, Kaggle unlocked the next lesson)
- Ratios and sums of same-unit columns: LivLotRatio, Spaciousness = (1st+2nd floor)/rooms, TotalOutsideSF. Trees cannot easily learn ratios, so give them the ratio directly.
- Interaction: `get_dummies(BldgType).mul(GrLivArea, axis=0)` is a per-category slope feature.
- Count feature: `df[cols].gt(0).sum(axis=1)` (PorchTypes). Split a categorical: `str.split("_", n=1, expand=True)[0]`. Group transform: `groupby(k)[c].transform("median")`.
- All 5 together: 5-fold CV RMSLE **0.1395**. The course baseline is about 0.143.
- **Apply to our comps:** group-transform features (value relative to its group's median or mean) are the cheapest strong features. Count-of-nonzero across related columns compresses sparse blocks. Fit group stats inside folds when the group statistic involves the target.

## 4. Clustering With K-Means (exercise complete on 2026-12-04; graded Correct, Kaggle unlocked the next lesson)
- K-means on 5 standardized area features (k=10, n_init=10) gives a `Cluster` label feature. `fit_transform` gives 10 **distance-to-centroid** features.
- Label plus distances: CV RMSLE **0.1382**, versus about 0.143 for raw features. The distance features are smoother than a hard label.
- Scaling matters because k-means is distance-based. Standardize when the units differ; leave the data as is when the units are the same and the magnitude is meaningful (e.g. lat/long).
- **Apply to our comps:** cluster-distance features are a cheap way to give a GBDT "regime" information. Candidates: cluster the board states or feature vectors in ConnectX opponent modelling, or the LLM-output embedding stats in NTL. Fit k-means inside the folds if it is used for CV.

## 5. Principal Component Analysis (exercise complete on 2026-12-04; graded Correct, 0.13792 < 0.140 bar)
- PCA on standardized GarageArea, YearRemodAdd, TotalBsmtSF, GrLivArea. PC1 is overall "size/quality" (all loadings the same sign). PC3 contrasts GarageArea and YearRemodAdd against living area.
- Loading-inspired features `GrLivArea+TotalBsmtSF` and `YearRemodAdd*TotalBsmtSF` give CV RMSLE **0.13792**. Using the components themselves as features works as well.
- PCA extremes flag outliers. In Ames they are mostly the Edwards "Partial" sales (huge new houses sold cheap). Decide whether the test set contains such rows before dropping them.
- **Apply to our comps:** use PCA loadings to *invent* features (sums or products along the dominant directions) rather than only reducing dimensions. PCA on standardized features is also a quick outlier and regime detector. Fit PCA inside the folds.

## 6. Target Encoding (exercise complete on 2026-12-04; graded Correct; course 6/6 tutorials and exercises checked)
- Good candidates are high-cardinality categoricals and domain-important ones, such as Neighborhood in Ames. A category's count (value_counts) shows whether smoothing matters.
- `MEstimateEncoder(cols=["Neighborhood"], m=5.0)` is fit on a held-out **encoding split** (20% of the data) and then transforms the training split. Smoothing gives `w*cat_mean + (1-w)*global_mean` with `w = n/(n+m)`.
- Overfitting demo: target-encode a random "Count" feature on the *same* data it was fit on, and XGB scores almost perfectly on it but the feature is pure leakage. Always encode out-of-fold or on a separate split.
- **Apply to our comps:** high-cardinality IDs (fraud: card/merchant; NTL: prompt/source IDs) should use OOF target encoding with m-smoothing, never full-train means. Report CV only with encoding refit inside each fold.
