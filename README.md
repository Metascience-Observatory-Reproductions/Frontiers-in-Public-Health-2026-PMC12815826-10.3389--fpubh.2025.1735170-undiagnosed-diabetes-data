# Reproducing data in "Socio-behavioral determinants of undiagnosed type 2 diabetes in middle-aged adults: a cross-sectional analysis" with a random number generator

**Summary**

- All **1,800 cells** of the supplementary dataset `Data_Sheet_4.csv` (200 participants × 9 columns:
  Age, Gender, BMI, PhysicalActivity, DietScore, Smoking, FBG_mgdL, HbA1c_percent,
  UndiagnosedDiabetes) are reproduced by one seeded program: NumPy's legacy generator, seed 42.
- The recipe is a sequence of `normal(mean, sd, 200)` columns, three `shuffle`s of fixed category
  counts, and a `choice` of 29 case rows whose glucose, HbA1c and BMI are then redrawn.
- The paper describes the data as measurements on 200 enrolled outpatients and does not say that any
  value was generated.
- The screen flagged 635 values in 14 runs; the full program explains every cell, including the
  diagnosis column.
- Several statistics in the paper's text and tables do not follow from the dataset (see
  *Supporting observations*).

## Paper

Alrossies A. S., Alsubaie N., Shah Z. A., Ilyas M., Habib I., Saddique G., Shah S. M.
"Socio-behavioral determinants of undiagnosed type 2 diabetes in middle-aged adults: a
cross-sectional analysis." *Frontiers in Public Health* 2026; 13 (article 1735170).
[doi:10.3389/fpubh.2025.1735170](https://doi.org/10.3389/fpubh.2025.1735170) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12815826).

## Dataset

`Data_Sheet_4.csv` is the supplementary file of the article; `PMC12815826-undiagnosed-diabetes.csv`
is a copy with the paper's column names. The paper presents the cohort as measured:

- "From January to June 2024, we conducted a cross-sectional study at outpatient clinics of tertiary
  care hospitals in Peshawar, Khyber Pakhtunkhwa, Pakistan." (Methods, Study design and setting)
- "Trained staff collected data using standardized protocols during a single fasting visit."
  (Methods, Data collection)
- "We enrolled 200 participants to ensure an adequate statistical power." (Methods, Sample size)
- "All 200 participants completed the study." (Results, Participant characteristics)
- Data availability statement: "The original contributions presented in the study are included in
  the article/Supplementary material, further inquiries can be directed to the corresponding
  authors."
- "Data were analyzed using Python 3.9 (Python Software Foundation) and SPSS version 28.0 (IBM Corp.,
  Armonk, NY, USA)." (Methods, Statistical analysis) and "All statistical codes are available in the
  Supplementary materials for reproducibility purposes." (Methods, Data quality)

The article XML has no "simulat", "synthetic", "seed" or "hypothetical"; "random" occurs only in
"missing-at-random assumption".

## Finding

The dataset is the output of this program (`replay.py`; seed once, draw in this order):

```python
np.random.seed(42)
age      = np.random.normal(40.2, 3.1, 200)                      # clipped to 35-45
gender   = shuffle(["Male"] * 102 + ["Female"] * 98)
bmi      = np.random.normal(27.5, 3.2, 200)
activity = shuffle(["Low"] * 60 + ["Moderate"] * 100 + ["High"] * 40)
diet     = np.random.normal(3.1, 1.1, 200)                       # clipped to 1-5
smoking  = shuffle(["Yes"] * 50 + ["No"] * 150)
fbg      = np.random.normal(106.2, 13.1, 200)                    # floored at 80
hba1c    = np.random.normal(5.82, 0.53, 200)
rows     = np.where((fbg >= 126) | (hba1c >= 6.5))[0]            # 36 rows
cases    = np.sort(np.random.choice(rows, 29, replace=False))    # UndiagnosedDiabetes = 1
fbg[cases]   = np.random.uniform(126, 145, 29)                   # then, in row order
hba1c[cases] = np.random.uniform(6.5, 7.2, 29)
bmi[cases]   = np.random.normal(30.2, 3.1, 29)
# printed: age, BMI, diet, FBG to 1 decimal; HbA1c to 2 decimals
```

- **Distributions.** Age, BMI, diet score, glucose and HbA1c are normal draws; the 29 cases'
  glucose and HbA1c are uniform draws starting at the diagnostic thresholds, and their BMI is a
  normal draw with a higher mean. Sex, activity and smoking have exactly the counts printed in
  Table 2 (102 men; 60/100/40 low/moderate/high; 50 smokers).
- **Stream.** One stream, seed 42, consumed in the order above. Nothing is reseeded.
- **Derived values.** The diagnosis column is not computed from the printed glucose and HbA1c: it is
  the `choice` of 29 of the 36 rows that meet the criteria on the first draws, before overwriting.
- **Clips.** 36 draws fall outside a bound and are held at it (age 35/45, diet score 1/5, glucose
  80): 17 age cells, 14 diet cells, 5 glucose cells (`clipped_cells.csv`). For 34 of them the
  printed value differs from the rounded draw. No BMI or HbA1c draw needs a clip, so their bounds
  are not identified.
- The paper does not say the values were simulated or generated.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and exits
non-zero on any mismatch. It prints:

    Age: 200 of 200 cells reproduced
    ... (one line per column) ...
    36 of those cells sit at a clip bound (clipped_cells.csv)
    1800 of 1800 cells reproduced (200 rows x 9 columns)

## Published vs generated values

Generated values are rounded as printed, from `compare.csv` (all 200 rows, exact draws). ID 3 is a
case row; the age of ID 7 and the glucose of ID 12 are clipped cells.

| ID | | Age | Gender | BMI | PhysicalActivity | DietScore | Smoking | FBG_mgdL | HbA1c_percent | UndiagnosedDiabetes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | published | 41.7 | Male | 25.8 | High | 2.4 | No | 107.9 | 6.16 | 0 |
| | generated | 41.7 | Male | 25.8 | High | 2.4 | No | 107.9 | 6.16 | 0 |
| 3 | published | 42.2 | Female | 29.9 | Moderate | 3.6 | Yes | 127.9 | 6.51 | 1 |
| | generated | 42.2 | Female | 29.9 | Moderate | 3.6 | Yes | 127.9 | 6.51 | 1 |
| 7 | published | 45.0 | Female | 33.1 | Moderate | 3.7 | No | 139.2 | 6.67 | 1 |
| | generated | 45.0 | Female | 33.1 | Moderate | 3.7 | No | 139.2 | 6.67 | 1 |
| 12 | published | 38.8 | Female | 23.7 | Low | 2.4 | Yes | 80.0 | 6.06 | 0 |
| | generated | 38.8 | Female | 23.7 | Low | 2.4 | Yes | 80.0 | 6.06 | 0 |
| 200 | published | 36.7 | Female | 29.7 | Low | 4.0 | No | 121.8 | 6.1 | 0 |
| | generated | 36.7 | Female | 29.7 | Low | 4.0 | No | 121.8 | 6.10 | 0 |

## Supporting observations (`python checks.py`)

1. **Table 1 equals the dataset's summary.** Recomputed mean ± SD and ranges match Table 1
   (for example BMI 28.07 ± 3.42, range 19.5–35.5; glucose 110.43 ± 14.89, range 80–144.9). In
   Table 2, age, BMI, glucose and HbA1c means and SDs also match; the diet score of the
   no-diabetes group is 3.14 ± 1.04 in the data against 3.2 ± 1.0 printed.
2. **The criteria split in the text does not match the data.** The Results say 17 of 29 cases met
   both criteria, 8 HbA1c only and 4 glucose only (the Discussion gives 23.6% for HbA1c-only
   cases; the Results give 27.6%). In the dataset all 29 cases meet both criteria (glucose
   126.2–144.9, HbA1c 6.51–7.18). Seven rows (IDs 46, 60, 98, 119, 162, 170, 195) meet a
   criterion but have UndiagnosedDiabetes = 0.
3. **Several p-values do not follow from the dataset.** Physical activity: χ² p = 0.268 against
   0.018 printed; linear trend p = 0.547 against 0.045 (Figure 1) and 0.04 (text). Diet score:
   t-test p = 0.62 against 0.39. Age p = 0.26 against 0.28. Sex (0.128 against 0.12) and smoking
   (0.417 against 0.42) agree.
4. **BMI ≥ 30 counts.** The cases agree (17 of 29, 58.6%). Among non-cases the dataset has
   48 of 171 (28.1%); the paper prints 44 (25.7%). The share of those with BMI ≥ 30 who are cases
   is 17/65 = 26.2% in the data and 27.9% in the Discussion. No case has BMI < 25, as stated.
5. **Table 3 refitted** (BMI, activity per category decrease, smoking, diet; my coding):
   BMI OR 1.37 (1.18–1.59) against 1.36 (1.16–1.70) printed. The others differ: activity 1.02
   (p 0.94) against 1.54 (p 0.024); smoking 1.49 (p 0.40) against 1.33 (p 0.005); diet 1.00
   against 0.97. AUC 0.76 against 0.74; at probability 0.15 sensitivity 72.4% and specificity
   64.3% against 65.5% and 73.7%.
6. **Values at a bound.** Age has 7 cells at 35.0 and 11 at 45.0; diet score 11 at 1.0 and 6 at 5.0;
   glucose 6 at 80.0.

## Not explained

- **The bounds.** Age 35–45, diet 1–5 and glucose ≥ 80 are identified; no draw of BMI or HbA1c
  reaches a bound, so any bound for them (Table 1 gives 19.5–35.5 and 4.5–7.18) cannot be told from
  the data. No upper glucose bound is needed.
- **The case parameters.** `normal(30.2, 3.1)`, `uniform(126, 145)` and `uniform(6.5, 7.2)` were
  fitted; they reproduce every cell, but other parameters might too.
- **The seven rows** that meet a criterion yet carry UndiagnosedDiabetes = 0 (observation 2).
- **Tables 2 and 3 and Figure 1.** The differences in observations 2–5 are not explained. They are
  consistent with a different version of the data or different analysis code, but nothing here
  shows which.

## Open checks

- Other supplementary files of the article (the Methods say the statistical code is in the
  Supplementary materials) were not fetched; only `Data_Sheet_4.csv` was screened.
- No earlier version (thesis, preprint) by these authors was searched for.
- The dataset has no height or weight columns, so BMI cannot be recomputed as weight ÷ height².

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the
  values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as
data or results exactly from a standard random-number generator with a well-known seed. The scripts
are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that
language), so you do not need to trust any detection tool: run them and compare the output with the
published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this
write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell
it reports as reproduced equals the published value, and any published cell that does not reproduce
is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It
does not show how they got there. There can be innocent explanations, such as a placeholder table
left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections
above state what the paper says about the values and what is still unexplained.

## Technical notes

- NumPy's legacy `RandomState` (the stream behind `np.random.seed(42)`) is frozen across NumPy
  versions. `shuffle` consumes 32-bit words, `normal` consumes pairs of uniform doubles (polar
  method), `choice(..., replace=False)` is a permutation. In the screen's block table the BMI
  column starts at normal-draw position 308 of an "odd" alignment, because the gender shuffle
  before it uses 278 words, the same as 139 doubles.
- The screen's block table (Generator details below) lists 14 runs: age (185 values), diet score
  (187), and stretches of BMI, glucose and HbA1c between the case rows.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'DietScore' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(3.1, 1.1, 840)` | — | 640–839 | 187 of 187 |
| F1B2 | , column 'Age' | `np.random.seed(42)`, then `np.random.normal(40.2, 3.1, 200)` | — | 0–199 | 185 of 185 |
| F1B3 | , column 'HbA1c_percent' | `np.random.seed(42)`, then `np.random.normal(5.82, 0.53, 1196)` | — | 1167–1195 | 29 of 29 |
| F1B4 | , column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(27.5, 3.2, 382)` | — | 353–381 | 29 of 29 |
| F1B5 | , column 'FBG_mgdL' | `np.random.seed(42)`, then `np.random.normal(106.2, 13.1, 996)` | — | 967–995 | 27 of 27 |
| F1B6 | , column 'HbA1c_percent' | `np.random.seed(42)`, then `np.random.normal(5.82, 0.53, 1302)` | — | 1277–1301 | 25 of 25 |
| F1B7 | , column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(27.5, 3.2, 488)` | — | 463–487 | 25 of 25 |
| F1B8 | , column 'FBG_mgdL' | `np.random.seed(42)`, then `np.random.normal(106.2, 13.1, 1102)` | — | 1077–1101 | 24 of 24 |
| F1B9 | , column 'HbA1c_percent' | `np.random.seed(42)`, then `np.random.normal(5.82, 0.53, 1276)` | — | 1257–1275 | 19 of 19 |
| F1B10 | , column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(27.5, 3.2, 462)` | — | 443–461 | 19 of 19 |
| F1B11 | , column 'FBG_mgdL' | `np.random.seed(42)`, then `np.random.normal(106.2, 13.1, 1076)` | — | 1057–1075 | 18 of 18 |
| F1B12 | , column 'FBG_mgdL' | `np.random.seed(42)`, then `np.random.normal(106.2, 13.1, 1056)` | — | 1040–1055 | 16 of 16 |
| F1B13 | , column 'HbA1c_percent' | `np.random.seed(42)`, then `np.random.normal(5.82, 0.53, 1256)` | — | 1240–1255 | 16 of 16 |
| F1B14 | , column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(27.5, 3.2, 442)` | — | 426–441 | 16 of 16 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PMC12815826-undiagnosed-diabetes.csv` | the published dataset (`Data_Sheet_4.csv`) |
| `replay.py` | regenerates every cell (NumPy only), writes `compare.csv` and `clipped_cells.csv` |
| `compare.csv` | `<column>_published`, `_generated`, `_diff` for all 1,800 cells |
| `clipped_cells.csv` | the 36 draws held at a bound |
| `checks.py` | recomputed summaries and tests (no generator) |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declared that financial support was received for this work and/or its publication. Princess Nourah Bint Abdulrahman University Researchers Supporting Project number (PNURSP2025R487), Princess Nourah bint Abdulrahman University, Riyadh, Saudi Arabia."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
