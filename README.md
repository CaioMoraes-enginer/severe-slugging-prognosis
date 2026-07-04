# Severe Slugging Prognosis in Offshore Oil Wells

> Machine-learning **prognosis** (early anticipation) of **Severe Slugging** (severe intermittency)
> in offshore, naturally flowing oil wells, using LSTM and XGBoost over Petrobras's **3W dataset**,
> with SHAP for explainability.

Undergraduate thesis (TCC) by **Caio Leandro de Moraes** — UNESP, scholarship program **PRH-ANP/MCT no. 34**.

---

## Table of contents

- [Motivation](#motivation)
- [What makes this work different](#what-makes-this-work-different)
- [The problem in one picture](#the-problem-in-one-picture)
- [Dataset (3W)](#dataset-3w)
- [Methodology — the 8 phases](#methodology--the-8-phases)
- [Models](#models)
- [Evaluation](#evaluation)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Reproducibility](#reproducibility)
- [Current status](#current-status)
- [References](#references)
- [License & data](#license--data)
- [Acknowledgments](#acknowledgments)

---

## Motivation

Severe Slugging is a multiphase-flow hydraulic instability that alternates long periods of liquid
production with violent, high-pressure gas/liquid ejections. It damages topside equipment, disrupts
phase separation, lowers average production, and poses a safety risk. Petrobras classifies it as a
high-impact anomaly in its 3W dataset (Vargas, 2019).

Detecting slugging *after* it starts is reactive — by then it is already causing harm. This project
aims to **predict** it a few minutes ahead, giving operators enough **lead time** to react (e.g.,
choke adjustment or auxiliary gas lift).

## What makes this work different

Most 3W literature (Vargas, 2019; Fernandes Junior, 2022) treats each anomaly as a **static snapshot**
— classifying the current state. This project instead applies a **sliding window** to turn detection
into **prognosis**: given the recent sensor history `[t-L, t]`, predict whether slugging will occur in
a future interval `[t, t+H]` with `H > 0`, and measure the achieved lead time.

## The problem in one picture

```
        past window (look-back L)          future horizon (H)
   |---------------------------------|-----------------------|
  t-L                                t                      t+H
   \____________ model input _______/   \___ label: slugging? ___/
```

The label of the window `[t-L, t]` is: *"will there be Severe Slugging in `[t, t+H]`?"* — a binary
target. This is prognosis (`H > 0`), not detection (`H = 0`).

## Dataset (3W)

- Source: [petrobras/3W](https://github.com/petrobras/3W) — public dataset of undesirable events in oil wells.
- Cloned into `data/raw/3W/` (not versioned here — see `.gitignore`).
- Each instance is a **multivariate time series** sampled at **1 Hz**, with pressure/temperature/flow
  sensors (`P-PDG`, `P-TPT`, `T-TPT`, `P-MON-CKP`, `T-JUS-CKP`, `P-JUS-CKGL`, `T-JUS-CKGL`, `QGL`).
- **Scope of this thesis:** only class **0 (Normal Operation)** and class **3 (Severe Intermittency)**;
  transient label `103` marks the pre-slugging window where prognosis is learned.

| Class folder | Meaning | Used here |
|:---:|---|:---:|
| `0/` | Normal Operation | ✅ |
| `3/` | Severe Intermittency (Severe Slugging) | ✅ |
| `1,2,4–8/` | Other anomalies | ❌ |

See [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) for the full variable table and label semantics.

## Methodology — the 8 phases

| Phase | Focus | Key deliverable |
|:---:|---|---|
| **0** | Environment setup | Reproducible project + dataset downloaded |
| **1** | Exploratory Data Analysis (EDA) | Plots, quality inventory, class counts |
| **2** | Cleaning | NaN/frozen handling, per-well normalization |
| **3** | Temporal windowing (sliding window) | `X/y` train/test arrays split **by well** |
| **4** | Baseline models | First F1 for LSTM & XGBoost |
| **5** | Hyperparameter optimization | Best configs via Optuna + `GroupKFold` |
| **6** | Evaluation & generalization | Metrics + **lead-time** analysis on unseen wells |
| **7** | Explainability (SHAP) | Physical-operational coherence check |

Details in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## Models

- **LSTM** (Recurrent Neural Network) — captures long-term temporal dependencies natively from the
  raw `(look_back, n_features)` window.
- **XGBoost** (Gradient Boosting) — operates on statistical features summarizing each window
  (mean, std, min, max, slope, etc.).

The scientific question: *for slugging prognosis, does the LSTM's long-term memory pay off its
computational cost versus a well-engineered tabular XGBoost?*

## Evaluation

This is an **imbalanced** binary problem, so **accuracy alone is never reported**. The mandatory set is:

- **Precision, Recall, F1** (macro and per class) + **confusion matrix**
- **Precision-Recall curve** (preferred over ROC under imbalance)
- **Lead time** — for each true positive, how many seconds ahead the alarm fired (median, IQR, boxplot)
- **Generalization** — measured on wells never seen in training or validation (`GroupKFold`)

## Project structure

```
algoritmo/
├── data/
│   ├── raw/         # 3W dataset (cloned; git-ignored)
│   ├── interim/     # cleaned intermediate data (git-ignored)
│   └── processed/   # model-ready X/y arrays (git-ignored)
├── notebooks/       # 01_exploracao → 05_xgboost
├── src/             # reusable Python modules
├── models/          # trained models + scaler.pkl (git-ignored)
├── results/         # metrics, figures, SHAP outputs
├── docs/            # methodology and reference material
├── requirements.txt # pinned dependencies
└── README.md
```

> **Note:** raw/interim/processed data and trained models are intentionally **not** committed
> (they are large and reproducible). The `data/raw/3W/` dataset is obtained by cloning the
> official Petrobras repository — see setup below.

## Setup

**Requirements:** Python 3.13, Git.

```powershell
# 1. Clone this repository
git clone <repo-url>
cd algoritmo

# 2. Create and activate the virtual environment (Windows / PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
#   If PowerShell blocks activation, run once:
#   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download the 3W dataset into data/raw/ (shallow clone is enough)
git clone --depth 1 https://github.com/petrobras/3W.git data/raw/3W
```

On Linux/macOS, activate with `source venv/bin/activate` instead of the PowerShell command.

## Reproducibility

- Dependencies are **pinned** in `requirements.txt` (scikit-learn updates are known to change results).
- All random generators are **seeded** (`random`, `numpy`, `tensorflow`, and `random_state` for XGBoost).
- Train/test splits are done **by well** (leave-some-wells-out) to prevent data leakage.
- Each experiment is logged with its configuration in `results/`.

## Current status

**Phase 0 — Setup: complete.** Reproducible project scaffold, pinned environment, and the 3W dataset
cloned locally.

**Phase 1 — EDA: in progress.** Inventory of classes 0 and 3, quality summary, and exploratory plots
generated (`src/eda_utils.py`, `src/gerar_eda.py`, outputs in `results/eda/`). Behavioral analysis to
be completed in `notebooks/01_exploracao.ipynb`.

## References

Key sources (full ABNT entries live in the thesis text):

- **Vargas et al. (2019)** — *A realistic and public dataset with rare undesirable real events in oil wells.* J. Petroleum Science and Engineering, v. 181.
- **Tariq et al. (2021)** — *A systematic review of data science and ML applications to the oil and gas industry.*
- **Fernandes Junior (2022)** — retroactive classification on the 3W.
- **Theyab (2018)** — mechanisms and mitigation of slugging.
- **Chen & Guestrin (2016)** — XGBoost. · **Goodfellow, Bengio & Courville (2016)** — Deep Learning. · **Lundberg & Lee (2017)** — SHAP.

## License & data

- **Code:** for academic use as part of an undergraduate thesis. A formal open-source license may be
  added after the defense.
- **3W dataset:** © Petrobras, distributed under its own license at
  [petrobras/3W](https://github.com/petrobras/3W). It is **not** redistributed in this repository; you
  must obtain it from the official source.

## Acknowledgments

Developed with support from the **PRH-ANP/MCT no. 34** scholarship program, at UNESP.
