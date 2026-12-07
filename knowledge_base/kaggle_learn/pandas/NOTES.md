# Kaggle Learn: Pandas (completed 2026-12-04, 6/6 exercises credited in Chrome)

## 1. Creating, reading, writing
- `pd.DataFrame({'col': [..]}, index=[..])`, `pd.Series([..], index=[..], name='x')`.
- `pd.read_csv(path, index_col=0)` (avoid the duplicated unnamed index column); `.shape`, `.head()`; `df.to_csv(path)`.

## 2. Indexing, selecting, assigning
- `df.col` / `df['col']`; `iloc` = position (end exclusive), `loc` = label (end INCLUSIVE: `loc[:99]` = 100 rows).
- `df.loc[[0,1,10,100], ['country','province']]`; conditional: `df.loc[(df.a == 'x') & (df.b >= 95)]`, `.isin([...])`, `.isnull()/.notnull()`.
- Assign constant or iterable: `df['idx_back'] = range(len(df), 0, -1)`.

## 3. Summary functions and maps
- `describe()`, `mean/median`, `unique()`, `value_counts()`.
- `Series.map(f)`; `df.apply(f, axis='columns')` row-wise (slow); vectorised `s - s.mean()` is the fast path.
- `idxmax()` for argmax label: `(df.points / df.price).idxmax()`.
- Substring counts: `df.description.map(lambda d: 'tropical' in d).sum()`.

## 4. Grouping and sorting
- `groupby('k').size()` (= `value_counts`), `groupby('k').col.agg([min, max])` (pass "min"/"max" strings in new pandas: FutureWarning seen), `groupby(['a','b']).size()` gives a MultiIndex; `reset_index()` flattens.
- `sort_values(by=['min','max'], ascending=False)`, `sort_index()`.

## 5. Data types and missing values
- `.dtype`, `.dtypes`, `astype(str)`; object = strings.
- `isnull().sum()`, `fillna('Unknown')`, `replace(a, b)`.

## 6. Renaming and combining
- `rename(columns={...})`, `rename_axis('wines', axis='rows')`.
- `pd.concat([a, b])` (same columns), `a.join(b, lsuffix=, rsuffix=)` on index, `set_index('key').join(other.set_index('key'))` for key joins; `merge` for general.

## Gotchas met
- Clicking Run All many times while the kernel was starting left pandas half-imported (AttributeError inside `pandas/__init__`). Fix: Run > Restart & clear outputs, then one Run All.
