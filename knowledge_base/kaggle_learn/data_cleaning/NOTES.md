# Kaggle Learn: Data Cleaning (completed 2026-12-04, all 5 exercises credited in Chrome)

## 1. Handling missing values
- First ask *why* a value is missing: not recorded (impute) vs does not exist (leave NaN / indicator).
- `df.isnull().sum()`; overall share: `df.isnull().sum().sum() / np.prod(df.shape) * 100`.
- `dropna()` drops rows (on NFL data it dropped every row); `dropna(axis=1)` drops columns (41 of 102 kept).
- `fillna(0)`; `bfill(axis=0).fillna(0)` = take the next row's value, then 0.
- Exercise (SF building permits): same calls; compare dropped-columns count via `shape[1]` difference.

## 2. Scaling vs normalization
- Scaling = change the *range* (min-max to 0..1, `mlxtend.preprocessing.minmax_scaling(df, columns=[...])`). For distance models: SVM, KNN.
- Normalization = change the *shape* toward Gaussian (`scipy.stats.boxcox`, positive values only; returns (data, lambda)). For LDA, Gaussian NB, t-tests.
- Exercise (Kickstarter): scale `goal`; Box-Cox `pledged > 0` subset, keep the index with `pd.Series(..., index=pos.index)`.

## 3. Parsing dates
- Date columns load as `object`; `pd.to_datetime(col, format="%m/%d/%y")` (fast, strict) or `infer_datetime_format=True` (slow, may guess wrong).
- Mixed formats: find bad rows with `col.str.len()` value counts, fix by `.loc`, then parse.
- `.dt.day` etc.; histogram of day-of-month (bins=31) is a sanity check: a flat shape with a dip at 31 means day/month were not swapped.
- Exercise (earthquakes): rows 3378, 7512, 20650 held ISO timestamps; fixed to `%m/%d/%Y` strings.

## 4. Character encodings
- Python 3 `str` is Unicode; `bytes` need `.decode(enc)`; `.encode("utf-8", errors="replace")` loses info.
- Guess an encoding: `charset_normalizer.detect(open(f,'rb').read(10000))` (Windows-1252 typical for old CSVs).
- `pd.read_csv(f, encoding="Windows-1252")`; `to_csv` writes UTF-8 by default.
- Exercise: `sample_entry.decode("big5-tw").encode("utf-8")`; police-shootings CSV read with Windows-1252.

## 5. Inconsistent data entry
- Look at `col.unique()` sorted; normalize with `.str.lower().str.strip()`.
- Fuzzy matching: `fuzzywuzzy.process.extract(s, choices, limit=10, scorer=fuzz.token_sort_ratio)`; replace all matches above a ratio (47 merged "south korea"/"southkorea"; 70 for "usa").
- Always re-check `unique()` after replacing; low thresholds merge distinct values.

## Use in our projects
- Before modelling any tabular comp: missing-reason audit, then date parse + day-of-month histogram, then category string normalization with a fuzzy-match report (review, do not auto-merge below ~80).
- Box-Cox / log1p only for linear/NB models; tree models (our GBDT default) do not need scaling.
