"""Regenerate the supplementary dataset (Data_Sheet_4.csv) with NumPy's legacy generator, seed 42.

One program, one stream, drawn in this order (np.random.seed(42)):

    Age           normal(40.2, 3.1, 200), clipped to 35-45
    Gender        shuffle of 102 "Male" followed by 98 "Female"
    BMI           normal(27.5, 3.2, 200)
    PhysicalActivity  shuffle of 60 "Low", 100 "Moderate", 40 "High"
    DietScore     normal(3.1, 1.1, 200), clipped to 1-5
    Smoking       shuffle of 50 "Yes" followed by 150 "No"
    FBG_mgdL      normal(106.2, 13.1, 200), floored at 80
    HbA1c_percent normal(5.82, 0.53, 200)
    cases         the rows with FBG >= 126 or HbA1c >= 6.5 (36 rows); choice(rows, 29, replace=False)
                  gives the 29 UndiagnosedDiabetes = 1 rows. In row order those rows then get new
                  FBG = uniform(126, 145), HbA1c = uniform(6.5, 7.2) and BMI = normal(30.2, 3.1).

Every cell is compared with the published value; compare.csv gets published, generated (the
generator's exact output after the clip, before rounding) and diff. Exits non-zero on any mismatch.
Needs NumPy only.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC12815826-undiagnosed-diabetes.csv"
DECIMALS = {"Age": 1, "BMI": 1, "DietScore": 1, "FBG_mgdL": 1, "HbA1c_percent": 2}
CATEGORICAL = ["Gender", "PhysicalActivity", "Smoking"]
COLUMNS = ["Age", "Gender", "BMI", "PhysicalActivity", "DietScore", "Smoking",
           "FBG_mgdL", "HbA1c_percent", "UndiagnosedDiabetes"]
N = 200


def generate():
    rs = np.random.RandomState(42)                      # same stream as np.random.seed(42)
    raw = {}
    raw["Age"] = rs.normal(40.2, 3.1, N)
    gender = np.array(["Male"] * 102 + ["Female"] * 98)
    rs.shuffle(gender)
    bmi = rs.normal(27.5, 3.2, N)
    activity = np.array(["Low"] * 60 + ["Moderate"] * 100 + ["High"] * 40)
    rs.shuffle(activity)
    raw["DietScore"] = rs.normal(3.1, 1.1, N)
    smoking = np.array(["Yes"] * 50 + ["No"] * 150)
    rs.shuffle(smoking)
    fbg = rs.normal(106.2, 13.1, N)
    hba1c = rs.normal(5.82, 0.53, N)
    # the cases: drawn from the rows that meet the diagnostic criteria on these values
    candidates = np.where((fbg >= 126) | (hba1c >= 6.5))[0]
    cases = np.sort(rs.choice(candidates, 29, replace=False))
    fbg[cases] = rs.uniform(126, 145, 29)
    hba1c[cases] = rs.uniform(6.5, 7.2, 29)
    bmi[cases] = rs.normal(30.2, 3.1, 29)
    raw["BMI"], raw["FBG_mgdL"], raw["HbA1c_percent"] = bmi, fbg, hba1c
    diabetes = np.zeros(N, dtype=int)
    diabetes[cases] = 1

    bounds = {"Age": (35.0, 45.0), "DietScore": (1.0, 5.0), "FBG_mgdL": (80.0, None)}
    gen, clipped = {}, []
    for c in ("Age", "BMI", "DietScore", "FBG_mgdL", "HbA1c_percent"):
        x = raw[c].copy()
        lo, hi = bounds.get(c, (None, None))
        if lo is not None:
            x = np.where(raw[c] < lo, lo, x)
        if hi is not None:
            x = np.where(raw[c] > hi, hi, x)
        for i in np.where(x != raw[c])[0]:
            clipped.append((i + 1, c, float(raw[c][i]), float(x[i])))
        gen[c] = x
    gen.update(Gender=gender, PhysicalActivity=activity, Smoking=smoking, UndiagnosedDiabetes=diabetes)
    return gen, clipped


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    gen, clipped = generate()
    out, tally = [], {c: [0, 0] for c in COLUMNS}
    for i, r in enumerate(rows):
        rec = {"ParticipantID": r["ParticipantID"]}
        for c in COLUMNS:
            pub, g = r[c], gen[c][i]
            if c in CATEGORICAL:
                ok, gtxt, diff = pub == g, str(g), ""
            elif c == "UndiagnosedDiabetes":
                ok, gtxt, diff = int(pub) == int(g), str(int(g)), "0" if int(pub) == int(g) else f"{int(pub) - int(g):.2e}"
            else:
                d = float(pub) - float(g)
                ok = abs(d) <= 0.5 * 10 ** -DECIMALS[c] + 1e-9     # printed = round(generated)
                gtxt, diff = repr(float(g)), "0" if d == 0 else f"{d:.2e}"
            tally[c][0] += ok
            tally[c][1] += 1
            rec[f"{c}_published"], rec[f"{c}_generated"], rec[f"{c}_diff"] = pub, gtxt, diff
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    pubs = {(int(r["ParticipantID"]), c): float(r[c]) for r in rows for c in DECIMALS}
    with open(HERE / "clipped_cells.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ParticipantID", "column", "draw_before_clip", "value_after_clip", "published"])
        for i, c, raw_v, v in clipped:
            w.writerow([i, c, repr(raw_v), repr(v), pubs[(i, c)]])
    for c in COLUMNS:
        print(f"{c}: {tally[c][0]} of {tally[c][1]} cells reproduced")
    ok = sum(v[0] for v in tally.values())
    n = sum(v[1] for v in tally.values())
    print(f"{len(clipped)} of those cells sit at a clip bound (clipped_cells.csv)")
    print(f"{ok} of {n} cells reproduced (200 rows x 9 columns)")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
