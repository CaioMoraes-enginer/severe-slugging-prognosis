# Methodology — Phase Roadmap

> **Current direction (decided 2026-07-04):** the work shifted from "shallow across many wells + normalization + test on unseen wells" to a **deep study of ONE slugging-rich well (WELL-00014)** + distilling a generalizable **"persona" of a slugging-prone well**. See [tcc-caminhos](../../tcc-caminhos/SKILL.md) and the schedule at `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html`.

Each phase has a **concrete deliverable**. When the user asks "what do I do now?", identify the phase and propose the next minimum deliverable.

## The two pillars of the work

1. **Predictive algorithm** — LSTM vs XGBoost for the **prognosis** (H > 0) of Severe Slugging, with lead time, studied in depth on the focus well.
2. **Generalizable persona** — extract the characteristics that define a slugging-prone well (pressure regime, gradients, choke opening `ABER-CKP`, variability) and package them as a **transferable risk fingerprint** for other wells, with **before × after** plots.

**Out of scope (author's decision):** simulating new cases (OLGA) and building/proving mitigation ("zeroing" the slugging) — left as **future work** (a bench-rig proposal).

**Key wells:** WELL-00014 = **focus** (slugging-rich). WELL-00001 = **control** (has both normal operation *and* 1 slugging event → within-well contrast).

---

## Phase 0 — Environment setup ✅

**Goal:** reproducible project before touching data.
**Deliverable:** folder scaffold, `venv`, pinned `requirements.txt`, `.gitignore`, Git + private repo, 3W cloned in `data/raw/3W`.

---

## Phase 1 — EDA / Sample Characterization 🟡

**Goal:** understand the data before touching it; and **pick the key wells**.
**Notebook:** `01_exploracao.ipynb` · **Report:** `00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`

**Actions:** inventory (counts, origin, wells, duration); quality (NaN/frozen across the 29 variables); slugging signature (variability, amplitude, FFT/autocorrelation, spectrum); sensor propagation; real × simulated; variable selection (benchmark rule).

**Phase-closing decisions:** quality-based discards; **prognosis design** (label 103 does not exist in this subset → the target is across instances, not intra-file); **definition of the focus well (WELL-00014) and control (WELL-00001)**.

**Golden rule:** only observe and document — do not clean/filter yet.

---

## Phase 2 — Cleaning ✅ (route executed 2026-07-04)

**Goal:** clean (quality) data ready to window. **Normalization is NOT here** — it is train-only in Phase 3 (avoids leakage).
**Script:** `src/limpeza.py` · **Notebook:** `02_limpeza.ipynb` · **Output:** `data/interim/limpo/` + `results/eda/limpeza_sumario.csv`

**Route (7 steps):** (1) scope = classes 0+3, wells WELL-00014 (focus) + WELL-00001 (control) + all simulated; per-instance separation, no resampling; (2) **P-PDG = 0 → missing** (dead sensor); (3) frozen (identical run ≥ 60 s) → missing; (4) NaN: interpolate only short gaps (< 30 s), long gaps stay NaN; (5) availability **per instance** (var > 50% missing = unavailable); (6) **no normalization**; (7) save clean with `poco_id`/`origem`/`class`.

**Result (199 instances):** reliable core **P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP** (usable ~87–100%); **P-PDG only ~53%** (use only where alive); **ABER-CKP only ~16%** → the choke lever is rare in the 3W (the persona cannot rely on it).

---

## Phase 3 — Windowing (sliding window) — the most important

**Goal:** turn series into (window → future label) pairs for prognosis.
**Notebook:** `03_janelamento.ipynb`

**Concepts:** look-back (L), horizon (H > 0), step (S). Window label `[t-L, t]` = "will there be slugging in `[t, t+H]`?".

**⚠️ Physically coherent look-back:** slugging has a period of **minutes to hours** (not seconds). The look-back must reflect that (Vargas's reference window is ~5 h) — 15–60 s windows are insufficient.

**Validation strategy (new direction):** the model is studied on **WELL-00014** (focus), with a **temporal split** within the well (there aren't many wells for leave-one-well-out); **WELL-00001** is held out as **control** and the **simulated** instances serve as reinforcement/validation. Fit the scaler on training only. Save `X/y` in `data/processed`.

---

## Phase 4 — Baseline Models

**Goal:** first F1 reference.
**Notebooks:** `04_lstm.ipynb`, `05_xgboost.ipynb`

LSTM (3D input, causal/unidirectional, `class_weight` for imbalance); XGBoost (statistical features per window, `scale_pos_weight`). Record F1/precision/recall in `results/baseline.csv`.

---

## Phase 5 — Hyperparameter Optimization

**Goal:** best configuration per model.
**Tool:** Optuna. **Temporal cross-validation within the focus well** (not `GroupKFold` by well, given the single-well focus). Record in `results/otimizacao.csv`.

---

## Phase 6 — Evaluation and Generalization

**Goal:** real, honest performance.
**Metrics:** Precision, Recall, F1, confusion matrix, **Precision-Recall curve**, and **lead time** (the differentiator). **Validation on WELL-00001 (control) and on the simulated instances** — not on "many unseen wells" (they don't exist). When comparing with the literature, always report the 3W version and library versions.

---

## Phase 7 — Explainability (SHAP)

**Goal:** validate physical-operational coherence **and feed the persona**.
Run TreeSHAP (XGBoost) / KernelSHAP (LSTM); expect P-PDG, P-TPT, P-MON-CKP at the top. SHAP is the bridge: it shows the model learned the **physics**, not the well. Figures + discussion for Ch. 4.

---

## Phase 8 — Slugging-Prone Well Persona & Generalization (the differentiator) ⭐

**Goal:** turn the single-well study into a **transferable characteristic**.

**Actions:**
1. Extract the slugging-prone well's characteristics: pressure regime (mean levels), **gradients** (`P-PDG − P-TPT`, `P-TPT − P-MON-CKP` = hydrostatic column), **choke opening `ABER-CKP`**, variability/stability margin.
2. **Normal × slugging contrast within WELL-00001** (same well → controls for identity) — the cleanest persona validation.
3. Build the **risk profile/persona** (fingerprint): "a well with this regime tends to slug".
4. **Before × after plots** — the visual signature (normal × slugging / precursor → event).
5. Argue the **generalization of the characteristic** with physical coherence (SHAP) + WELL-00001 + simulated.

**Honesty:** with 1 real well, the persona is a **validated hypothesis**, not statistical proof. This is the main external-validity limitation — stated openly.

---

## Phase 9 — Writing and Defense

Continuous writing (Ch. 1–5, LaTeX/ABNT — see [escrita_academica](escrita_academica.md)); qualification exam; final monograph; defense (slides + rehearsal); **future work: proposal of an experimental mitigation bench**; final report submission.

---

## Rules that apply in every phase

- **Prognosis, not detection** (H > 0; measure lead time).
- **No leakage** (see [armadilhas_comuns](armadilhas_comuns.md)): scaler on train only; causal features; labels (`class`/`state`) never as a feature.
- **Show the real noise/std** — never smooth to prettify.
- **Anti-overfitting:** early stopping, dropout, fixed seeds, mean ± std across runs.
- **Always report the 3W version and library versions** when comparing with the literature.
