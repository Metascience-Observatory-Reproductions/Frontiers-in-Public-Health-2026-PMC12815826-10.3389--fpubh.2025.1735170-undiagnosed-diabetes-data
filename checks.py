"""Consistency checks between the supplementary dataset and the paper's own text and tables.
No generator is used here.

1. Table 1 (N = 200) recomputed from the dataset.
2. Table 2 (by diabetes status) recomputed, with the printed p-values.
3. The case definition against the data, and the paper's split of cases by criterion.
4. BMI >= 30 counts and percentages quoted in the Results and Discussion.
5. Table 3 (logistic regression), AUC and the cut-off statistics refitted.
6. Values held at a bound; round category counts; the cases' value ranges.

Run:  python checks.py      (numpy and scipy)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC12815826-undiagnosed-diabetes.csv", encoding="utf-8")))
col = lambda c: np.array([float(r[c]) for r in rows])           # noqa: E731
txt = lambda c: np.array([r[c] for r in rows])                  # noqa: E731
age, bmi, diet, fbg, hba = col("Age"), col("BMI"), col("DietScore"), col("FBG_mgdL"), col("HbA1c_percent")
sex, act, smk = txt("Gender"), txt("PhysicalActivity"), txt("Smoking")
dia = col("UndiagnosedDiabetes") == 1
n = len(rows)


def ms(x):
    return f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"


print("1. Table 1 recomputed from the dataset (printed in the paper in brackets)")
for name, x, printed in [("Age", age, "40.0 ± 2.7, 35–45"), ("BMI", bmi, "28.1 ± 3.4, 19.5–35.5"),
                         ("DietScore", diet, "3.1 ± 1.1, 1–5"), ("FBG", fbg, "110.4 ± 14.9, 80–144.9"),
                         ("HbA1c", hba, "5.90 ± 0.59, 4.5–7.18")]:
    print(f"   {name:9s} {ms(x)}, {x.min():g}–{x.max():g}   [{printed}]")

print("2. Table 2 recomputed (printed in brackets)")
for name, x, printed in [("Age", age, "40.1 ± 2.7 | 39.5 ± 2.5 | p 0.28"),
                         ("BMI", bmi, "27.6 ± 3.4 | 30.6 ± 2.6 | p <0.001"),
                         ("DietScore", diet, "3.2 ± 1.0 | 3.0 ± 1.1 | p 0.39"),
                         ("FBG", fbg, "106.3 ± 11.7 | 134.7 ± 5.3 | p <0.001"),
                         ("HbA1c", hba, "5.74 ± 0.46 | 6.86 ± 0.21 | p <0.001")]:
    p = stats.ttest_ind(x[~dia], x[dia]).pvalue
    print(f"   {name:9s} no diabetes {ms(x[~dia])} | diabetes {ms(x[dia])} | t-test p {p:.3g}   [{printed}]")
for name, v, printed in [("Male sex", sex == "Male", "11 (37.9) of 102, p 0.12"), ("Smoking", smk == "Yes", "9 (31.0) of 50, p 0.42")]:
    ct = [[(v & ~dia).sum(), (~v & ~dia).sum()], [(v & dia).sum(), (~v & dia).sum()]]
    p = stats.chi2_contingency(ct, correction=False)[1]
    print(f"   {name:9s} n with trait (no diabetes, diabetes) = {ct[0][0]}, {ct[1][0]}; chi-square p {p:.3f}   [{printed}]")
levels = ["Low", "Moderate", "High"]
ct = [[(act == l).sum() - ((act == l) & dia).sum() for l in levels], [((act == l) & dia).sum() for l in levels]]
print(f"   Activity  (no diabetes, diabetes) Low/Moderate/High = {[int(v) for v in ct[0]]}, {[int(v) for v in ct[1]]}; chi-square p "
      f"{stats.chi2_contingency(ct)[1]:.3f}   [Table 2: 52/82/37 and 8/18/3, p 0.018]")
# Cochran-Armitage trend over Low, Moderate, High
tot = np.array(ct[0]) + np.array(ct[1]); cases = np.array(ct[1]); sc = np.array([0, 1, 2])
pbar = cases.sum() / tot.sum()
T = (sc * (cases - tot * pbar)).sum()
V = pbar * (1 - pbar) * ((tot * sc ** 2).sum() - (tot * sc).sum() ** 2 / tot.sum())
print(f"   Activity linear trend (Cochran-Armitage, two-sided) p {2 * stats.norm.sf(abs(T) / np.sqrt(V)):.3f}"
      "   [Figure 1: p = 0.045; Results text: p = 0.04]")

print("3. Case definition (FBG >= 126 mg/dL or HbA1c >= 6.5%) against the data")
both = (fbg >= 126) & (hba >= 6.5)
crit = (fbg >= 126) | (hba >= 6.5)
print(f"   cases {dia.sum()}; meeting both criteria {(both & dia).sum()}, HbA1c only {((hba >= 6.5) & (fbg < 126) & dia).sum()}, "
      f"FBG only {((fbg >= 126) & (hba < 6.5) & dia).sum()}   [Results: 17 both, 8 HbA1c alone, 4 FBG alone]")
print(f"   rows meeting a criterion: {crit.sum()}, of which {(crit & ~dia).sum()} have UndiagnosedDiabetes = 0 "
      f"(IDs {', '.join(str(i + 1) for i in np.where(crit & ~dia)[0])})")
print(f"   share of cases with HbA1c >= 6.5 and FBG < 126: {((hba >= 6.5) & (fbg < 126) & dia).sum() / dia.sum():.1%}"
      "   [Results: 27.6% (8 of 29); Discussion: 23.6%]")
print(f"   cases: FBG {fbg[dia].min()}–{fbg[dia].max()}, HbA1c {hba[dia].min()}–{hba[dia].max()}; "
      f"non-cases: FBG max {fbg[~dia].max()}, HbA1c max {hba[~dia].max()}")
print(f"   prevalence {dia.sum()}/{n} = {dia.mean():.1%}; women {((sex == 'Female') & dia).sum()}/{(sex == 'Female').sum()} = "
      f"{((sex == 'Female') & dia).sum() / (sex == 'Female').sum():.1%}, men {((sex == 'Male') & dia).sum()}/{(sex == 'Male').sum()} = "
      f"{((sex == 'Male') & dia).sum() / (sex == 'Male').sum():.1%}   [18.4%, 10.8%]")

print("4. BMI >= 30")
ob = bmi >= 30
print(f"   cases {(ob & dia).sum()}/{dia.sum()} = {(ob & dia).sum() / dia.sum():.1%}   [17 (58.6%)]")
print(f"   non-cases {(ob & ~dia).sum()}/{(~dia).sum()} = {(ob & ~dia).sum() / (~dia).sum():.1%}   [44 (25.7%)]")
print(f"   share of those with BMI >= 30 who are cases: {(ob & dia).sum()}/{ob.sum()} = {(ob & dia).sum() / ob.sum():.1%}"
      "   [Discussion: 27.9%]")
print(f"   cases with BMI < 25: {((bmi < 25) & dia).sum()} of {(bmi < 25).sum()}   [Discussion: none]")

print("5. Logistic regression refitted (BMI, activity per category decrease, smoking, diet score)")
pa = np.array([{"Low": 0, "Moderate": 1, "High": 2}[a] for a in act])
X = np.column_stack([np.ones(n), bmi, -pa, (smk == "Yes").astype(float), diet])
y = dia.astype(float)
b = np.zeros(X.shape[1])
for _ in range(60):
    p = 1 / (1 + np.exp(-X @ b))
    H = X.T @ (X * (p * (1 - p))[:, None])
    b = b + np.linalg.solve(H, X.T @ (y - p))
se = np.sqrt(np.diag(np.linalg.inv(H)))
for nm, i, printed in [("BMI", 1, "1.36 (1.16–1.70), p <0.001"), ("Activity", 2, "1.54 (1.30–1.92), p 0.024"),
                       ("Smoking", 3, "1.33 (1.13–1.66), p 0.005"), ("Diet", 4, "0.97 (0.82–1.21), p 0.41")]:
    pv = 2 * stats.norm.sf(abs(b[i] / se[i]))
    print(f"   {nm:9s} OR {np.exp(b[i]):.2f} ({np.exp(b[i] - 1.96 * se[i]):.2f}–{np.exp(b[i] + 1.96 * se[i]):.2f}), p {pv:.3g}   [{printed}]")
p = 1 / (1 + np.exp(-X @ b))
r = stats.rankdata(p)
auc = (r[y == 1].sum() - dia.sum() * (dia.sum() + 1) / 2) / (dia.sum() * (~dia).sum())
pred = p >= 0.15
print(f"   AUC {auc:.2f}   [0.74]")
print(f"   at predicted probability 0.15: sensitivity {(pred & dia).sum() / dia.sum():.1%}, specificity {(~pred & ~dia).sum() / (~dia).sum():.1%}, "
      f"accuracy {(pred == dia).mean():.1%}   [65.5%, 73.7%, 72.5%]")

print("6. Values held at a bound, and round counts")
for nm, x, bounds in [("Age", age, (35.0, 45.0)), ("DietScore", diet, (1.0, 5.0)), ("FBG_mgdL", fbg, (80.0,)),
                      ("BMI", bmi, (19.5, 35.5)), ("HbA1c_percent", hba, (4.5, 7.18))]:
    print(f"   {nm}: " + ", ".join(f"{(x == v).sum()} cells equal {v:g}" for v in bounds))
print(f"   Gender: {(sex == 'Male').sum()} Male, {(sex == 'Female').sum()} Female; PhysicalActivity: "
      + ", ".join(f"{(act == l).sum()} {l}" for l in levels) + f"; Smoking: {(smk == 'Yes').sum()} Yes, {(smk == 'No').sum()} No")
