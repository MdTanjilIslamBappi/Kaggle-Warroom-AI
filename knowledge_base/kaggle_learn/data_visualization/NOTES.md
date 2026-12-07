# Kaggle Learn: Data Visualization (completed 2026-12-04, 7/7 exercises credited in Chrome, 100%)

Seaborn on top of matplotlib. Pattern: `plt.figure(figsize=(w,h))`, one `sns.*plot(...)`, `plt.title/xlabel`.

| Goal | Plot | Call |
|---|---|---|
| Trend over time | line | `sns.lineplot(data=df)` (all cols) or `data=df['col']` |
| Compare groups | bar | `sns.barplot(x=df['val'], y=df.index)` (horizontal for long labels) |
| 2-D table / correlations | heatmap | `sns.heatmap(df, annot=True)` |
| Relationship | scatter / regression | `sns.scatterplot(x=, y=, hue=)`, `sns.regplot(x=, y=)`, `sns.lmplot(x=, y=, hue=, data=)` (one fit per hue) |
| Categorical vs numeric | swarm | `sns.swarmplot(x=cat, y=num)` |
| Distribution | hist / KDE | `sns.histplot(data=df, x=, hue=)`, `sns.kdeplot(..., fill=True)`, `sns.jointplot(x=, y=, kind='kde')` |
| Styling | theme | `sns.set_style('darkgrid'|'whitegrid'|'dark'|'white'|'ticks')` |

Exercise takeaways (numbers taken from the data, not hard-coded):
- Line charts (LA museums): Avila Adobe peaks in spring/summer (Mar-Aug) -> seasonal staff then.
- Bar/heatmap (IGN scores): Wii racing scores low; Xbox One is the best racing platform; heatmap best/worst combos per the course solution (from memory, not re-checked): Simulation on PS4 high, Shooting/Fighting on Game Boy Color low.
- Scatter (candy): sugar barely predicts popularity (slight positive slope); chocolate candies more popular and price matters more for chocolate; swarmplot (step 7) tells the chocolate story best.
- Distributions (cancer): malignant tumours have larger 'Area (mean)' and wider spread; 'Radius (worst)' = 25 -> very likely malignant (KDE of malignant dominates above ~18).

Use in our projects:
- EDA template: lineplot of CV/LB by version, heatmap of feature-target correlation, hue-split KDE per class for each candidate feature (fast leakage / signal check, e.g. NTL, fraud).
- regplot/lmplot with hue is a quick check for interaction effects before adding cross features (feature-engineering notes).
- Final project needs a dataset attached to the notebook (Add Input); the checker only tests a CSV under ../input and that a figure exists.
