---
name: tcc-bibliografia
description: Consolidated knowledge of the base bibliography for Caio Moraes's Severe Slugging thesis. Use ALWAYS when you need to cite, compare with the literature, justify a methodological decision, define F1 baselines, or understand the state of the art of the 3W. The bases are Tariq et al. (2021) and the thesis by Ian/Prof. Daniel (2024); complemented by Vargas (2019) and Silva et al. (2024). Activate when mentioning: baseline, 3W benchmark, reference F1, Isolation Forest, One Class SVM, LOF, tsfresh, 180-observation window, state of the art, "who has done this", results comparison, or when writing the Literature Review (Ch. 2) and Discussion (Ch. 4). Complements [tcc-slugging](../tcc-slugging/SKILL.md) (methodology).
---

# TCC Bibliography — what each base gives us

Physical PDF folder: `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\Bibliografias`
(Tariq.pdf, TCC_professor_Daniel.pdf, "A realistic and public dataset..." = Vargas, "DETECTION OF UNEXPECTED EVENTS..." = Silva et al.)

## The 4 works and the role of each

### 1. Ian/Prof. Daniel (Rolim, 2024) — methodological & baseline BASE
Thesis "Anomaly detection in oil producing wells" (UNESP/PRH-34, advisor Prof. Daniel Sampaio). Same dataset, same program. **The closest mirror of our work.**
- **Approach:** unsupervised **detection** (Isolation Forest, One Class SVM 4 kernels, Dummy). Follows Vargas's benchmark.
- **Methodology:** sliding window of **180 observations** (up to 15 samples/instance); the **normal** period split 60% train / 40% validation; **anomalous periods (transient + steady) used only for validation**; number of rounds = number of instances; features via **tsfresh** (median, mean, std, variance, max, min); discards variables with std < 1% or missing > 10%; normalizes by train mean/std.
- **F1 baselines (current 3W version):** Isolation Forest **0.697** (with HP) / 0.574 (without); One Class SVM-RBF **0.546**; Dummy **0.500**. Comparison: Vargas IF 0.727; Junior IF 0.701.
- **⚠️ Critical confirmation:** he **discards anomalies 3 and 4** because "they only have a steady anomaly period" (no normal period ≥ 1200 obs). **This validates our finding:** slugging (class 3) has no within-file normal→anomaly transition, so the standard benchmark excludes it — which is exactly why our **prognosis** needs its own design.
- **Reproducibility:** documents that scikit-learn updates and 3W version changes alter results → pin versions and always report the dataset version.

### 2. Tariq et al. (2021) — ML-in-O&G foundation BASE
Systematic review "A systematic review of data science and ML applications to the oil and gas industry" (J. Petroleum Expl. Prod. Tech., v.11).
- **Use for:** justifying the *data-driven* approach, grounding Ch. 2 (ML applied to petroleum), and citing limitations/best practices.
- **Taxonomy:** supervised / unsupervised / reinforcement; applications in exploration, reservoir, drilling, production, stimulation.
- **ML limitations (citable):** overfitting, "coincidence", overtraining, lack of interpretability, bias, and **poor generalization across fields** (a model trained on one field loses reliability on another → reinforces our split-by-well).
- **Solutions cited:** early stopping, data/weights ratio (ρ), single-shot learning, interpretability (LIME/GAM → parallel to our SHAP), and **hybrid physics+data models (digital twin)**.

### 3. Vargas (2019) — the primary 3W source
Paper "A realistic and public dataset..." (JPSE v.181) + doctoral thesis ("Database and benchmarks for **prognosis** of anomalies"). Note: the thesis already speaks of **prognosis**.
- Defines the dataset, sensors, origins (real/simulated/hand-drawn), labels (0 normal, 10x transient, x steady), and the **reference time windows** per anomaly (slugging ≈ 5 h).
- Defines the **benchmark protocol** that Ian and Junior follow.

### 4. Silva et al. (2024) — recent detection ceiling
"Detection of unexpected events in oil wells using ML with Local Outlier Factor" (Braz. J. Petroleum and Gas, v.18 n.4). Uses **3W 2.0**, all 9 anomalies, **average F1 0.9511** with LOF (density-based).
- **Careful when comparing:** it is detection (not prognosis), all classes, version 2.0, F1 averaged across anomalies → **not directly comparable** with our slugging F1. Serves as "state of the art" context and as a warning: a high aggregate F1 can hide poor performance on a specific class.

## Baselines table for comparison (Ch. 4)

| Work | Method | Task | F1 (reference) |
|------|--------|------|----------------|
| Vargas (2019) | Isolation Forest | detection (benchmark) | 0.727 |
| Fernandes Junior (2022) | Isolation Forest | detection | 0.701 |
| Rolim/Daniel (2024) | Isolation Forest | detection | 0.697 |
| Rolim/Daniel (2024) | One Class SVM-RBF | detection | 0.546 |
| — | Dummy | reference | 0.500 |
| Silva et al. (2024) | LOF | detection (9 anomalies, 3W 2.0) | 0.951 (avg) |
| **Bayazitova et al. (2024)** | **LSTM/GRU + Genetic Algorithm** | detection (3W, 21 wells) | **0.97 (2 GRU)** |

> **+9 slugging papers (Jul/2026)** synthesized in [metodos_slugging_literatura](../tcc-slugging/references/metodos_slugging_literatura.md) — what works (LSTM/GRU, GTM, signal selection, TDA), what doesn't (robust control, model-based), persona physics (Bøe criterion) and mitigation (choking/gas lift = future work).

**Our target:** since we do **supervised prognosis** of slugging (LSTM/XGBoost), F1 is not directly comparable — but we must **report F1 and lead time** and discuss why the task differs. Beating the Dummy (0.50) and showing a useful lead time is already a valid result.

## How to use
- **When writing a technical claim** → anchor it in one of these works (see `references/` for full ABNT citations in [bibliografia](../tcc-slugging/references/bibliografia.md)).
- **When deciding methodology** → check whether the literature already solved it (e.g., window, features, split).
- **When comparing results** → always report the 3W version + library versions (lesson from Ian/Daniel).
