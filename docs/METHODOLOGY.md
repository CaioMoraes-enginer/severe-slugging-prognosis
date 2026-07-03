# Methodology & Dataset Reference

This document details the methodology and the 3W dataset for the thesis
*Severe Slugging Prognosis in Offshore Oil Wells*. It is self-contained so the repository
can be understood without external material.

---

## 1. The physical phenomenon: Severe Slugging

Severe Slugging (severe intermittency) is a hydraulic instability in multiphase flow. Liquid
accumulates at the base of the subsea riser and blocks the gas path; gas compresses behind the
blockage until its pressure overcomes the liquid's hydrostatic column, producing a violent,
high-pressure ejection. The cycle is **periodic** and **self-sustained**.

**Sensor signature:** a periodic oscillation across all pressure variables, with a phase lag between
sensors located at different points (bottomhole → seabed → surface).

**Consequences:** equipment fatigue, impaired phase separation, lower average production, safety risk.

---

## 2. The 3W dataset

Public dataset by Vargas (2019), maintained by Petrobras at
[github.com/petrobras/3W](https://github.com/petrobras/3W). Multivariate time series sampled at
**1 Hz**, from real, simulated (OLGA), and hand-drawn instances.

### 2.1 Variables (parquet columns)

| Variable | Description | Unit | Relevance to slugging |
|----------|-------------|:----:|:---------------------:|
| `P-PDG` | Pressure at the Permanent Downhole Gauge (well bottom) | Pa | **high** |
| `P-TPT` | Pressure at the Temperature/Pressure Transducer (seabed) | Pa | **high** |
| `T-TPT` | Temperature at the TPT | °C | medium |
| `P-MON-CKP` | Pressure upstream of the production choke (surface) | Pa | **high** |
| `T-JUS-CKP` | Temperature downstream of the production choke | °C | medium |
| `P-JUS-CKGL` | Pressure downstream of the gas-lift choke | Pa | low |
| `T-JUS-CKGL` | Temperature downstream of the gas-lift choke | °C | low |
| `QGL` | Gas-lift flow rate | m³/s | low |
| `class` | Observation state label | — | target |

Since the wells are naturally flowing (no active gas lift), the gas-lift variables are expected to be
of low importance — a hypothesis SHAP will test in Phase 7.

### 2.2 Label semantics (`class` column)

- `0` — Normal Operation
- `101–108` — **transient** period of anomaly *k*
- `1–8` — **steady** period of anomaly *k*

For this thesis: `0` (normal), `103` (transient slugging — where prognosis is learned), `3` (steady
slugging). The reference confirmation window for slugging is **~5 hours** (Vargas, 2019), which informs
the choice of look-back size.

---

## 3. The 8-phase roadmap

| Phase | Goal | Deliverable |
|:---:|---|---|
| **0 — Setup** | Reproducible project before touching data | Folder scaffold, `venv`, pinned `requirements.txt`, 3W cloned |
| **1 — EDA** | Understand the data | Plots of slugging oscillation, quality inventory (NaN/frozen), class & well counts |
| **2 — Cleaning** | Clean, normalized series | NaN & frozen handling, per-well `StandardScaler`, `poco_id` column |
| **3 — Windowing** | Turn series into (window → future label) pairs | `X/y` arrays, split **by well**, saved scaler |
| **4 — Baseline** | First performance reference | F1/precision/recall for LSTM & XGBoost |
| **5 — Optimization** | Best config per model | Optuna search with `GroupKFold` |
| **6 — Evaluation** | Real performance on unseen wells | Metrics, PR curve, **lead-time** boxplot |
| **7 — SHAP** | Validate physical coherence | Summary/dependence/force plots + discussion |

### 3.1 Sliding window (Phase 3, the core idea)

- **Look-back (L):** seconds of history the model sees.
- **Horizon (H):** seconds ahead it predicts (**must be > 0** for prognosis).
- **Step (S):** stride between consecutive windows.

Window label: *does slugging (label 3 or 103) occur in `[t, t+H]`?*

Parameters to sweep: `L ∈ {300, 900, 1800, 3600} s`, `H ∈ {60, 300, 600} s`, `S ∈ {30, 60} s`.

---

## 4. Anti-leakage rules (non-negotiable)

1. **Split by well**, never randomly — the same well must not appear in both train and test.
2. **Fit the scaler on training only**, then `transform` the test set.
3. **Causal features only** — no `center=True` rolling, no lookahead into `[t, t+H]`.
4. **Horizon `H > 0`** — otherwise it is detection, not prognosis.
5. **Seed everything** and pin library versions for reproducibility.

See the thesis skill references for the full "common pitfalls" checklist.

---

## 5. Evaluation protocol

Imbalanced binary classification → report **Precision, Recall, F1, confusion matrix, PR curve**, and
the thesis-specific **lead-time** distribution. Compare against the literature (Vargas 2019; Fernandes
Junior 2022) only after normalizing dataset version, library versions, and class subset.
