# Kaggle Learn courses: notes for our competitions

The courses are done in Chrome on the owner's Kaggle account, and every exercise is checked by Kaggle's own grader.
Method: pull the exercise notebook (`kaggle kernels pull alexisbcook/exercise-<slug>`) and fill the answer cells with `fill.py` (answers/*.json -> filled/*.ipynb).
Then open /code/fork/<id> in Chrome, use File > Import Notebook to load the filled notebook, and click Run All. Read the grader's "Correct" output.
Gotchas: the first Run All only starts the session and runs one or two cells, so click Run All again after about 40 s. If a cell hangs for more than 2 min, use Run > Restart & clear outputs, then a single Run All. A wrong answer does not stop Run All; fix the cell and press Ctrl+Enter. The "Up next" or "Great work" popup means the exercise is credited.

| Course | Notes | Status |
|---|---|---|
| Intermediate Machine Learning | [intermediate_ml/NOTES.md](intermediate_ml/NOTES.md) | **done 2026-12-04** (7/7 exercises graded in Kaggle) |
| Feature Engineering | feature_engineering/NOTES.md | **done 2026-12-04** (6/6 tutorials + exercises checked in Kaggle) |
| Machine Learning Explainability | ml_explainability/NOTES.md | **done 2026-12-04** (5/5 tutorials + 4/4 exercises checked in Kaggle) |
| Data Cleaning | data_cleaning/NOTES.md | done 2026-12-04 (5/5 ex credited) |
| Pandas | pandas/NOTES.md | done 2026-12-04 (6/6 ex credited) |
| Data Visualization | data_visualization/NOTES.md | done 2026-12-04 (7/7 ex credited, 100%) |
| Computer Vision | computer_vision/NOTES.md | done 2026-12-04 (100%, portal) |

At the end, cross-course ideas go in NEW_AVENUES.md.
