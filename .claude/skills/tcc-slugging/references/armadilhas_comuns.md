# Common Pitfalls — Review Guide

Use this reference whenever the user pastes code, proposes an approach, or asks to review experiments. Each pitfall here **has already sunk theses** — literally, or through committee scrutiny. Point them out directly when you detect them.

## 1. Leakage from random splitting (the worst of all)

**Symptom in the code:**
```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
```

**Why it is fatal:** if a well appears in both train and test, the model learns that well's idiosyncrasies (sensor calibration, operating range, specific noise) and finds them again in the test. F1 explodes artificially and does not reflect real generalization.

**Fix:**
```python
from sklearn.model_selection import GroupShuffleSplit
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
idx_train, idx_test = next(gss.split(X, y, groups=well_ids))
```

**How to identify the well:** the `.parquet` file name in the 3W contains the identifier. Extract it before concatenating the windows.

---

## 2. Leakage through the scaler

**Symptom:**
```python
scaler = StandardScaler()
X = scaler.fit_transform(X)  # ❌ BEFORE the split
X_train, X_test = train_test_split(X, ...)
```

**Why it is bad:** the mean and standard deviation computed include test information. The model trains already knowing the test distribution's statistics.

**Fix:**
```python
X_train, X_test = train_test_split(X, ...)  # split first
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)     # fit + transform on train only
X_test = scaler.transform(X_test)           # transform only on test
```

---

## 3. Temporal leakage through the look-back

**Symptom:** when generating train and test windows, the test window starts within the training interval, or vice versa.

**Why it is bad:** the model has already seen, during training, a window that temporally overlaps the test.

**Fix:** split the files/instances into train and test first. **Then** generate windows within each partition, never crossing partition boundaries.

---

## 4. Future label contaminating features

**Symptom:** during Phase 3, a feature computed on the window `[t-L, t]` accidentally uses values from the future interval `[t, t+H]`.

**Typical example:** filters with `pandas.rolling()` centered (`center=True`) — the window looks half backward and half forward.

**Fix:** always `center=False` for causal features. Check every smoothing, interpolation, and aggregation operation.

---

## 5. Wrong metric for an imbalanced problem

**Symptom:** reporting accuracy alone. Slugging is the minority. A model that always predicts "no slugging" is right 95% of the time and is useless.

**Fix:** report Precision, Recall, F1, and the confusion matrix. See `modelos_ml.md`.

---

## 6. Not seeding random generators

**Symptom:** each run gives a different result. Impossible to compare experiments.

**Fix:** seed everything:
```python
import random, numpy as np, tensorflow as tf, os
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)
# For XGBoost: pass random_state=SEED
```

Even so, LSTM on the GPU can have residual non-determinism — report this in the monograph.

---

## 7. Comparing F1 without a confidence interval

**Symptom:** claiming that "LSTM (F1=0.72) is better than XGBoost (F1=0.71)".

**Why it is weak:** a difference of 0.01 may be noise. Without multiple runs (with different seeds) and a confidence interval, the claim is unjustified.

**Fix:** run 5 seeds per configuration, report mean ± standard deviation. Prof. Daniel's thesis already uses this pattern.

---

## 8. Overfitting on the validation set (Phase 5)

**Symptom:** optimizing hyperparameters with Optuna/GridSearch and then reporting performance on the same validation partition.

**Why it is bad:** with 500 Optuna trials, you find the config that overfits to val. It does not generalize.

**Fix:** split into three partitions: **train** → model training, **validation** → hyperparameter choice, **test** → **evaluate only once** at the end. The test **does not** enter any decision loop.

---

## 9. Interpolating frozen data

**Symptom:** the sensor got stuck at X for 30 minutes. The code interpolates because it only looked at NaN.

**Why it is bad:** a frozen value is not NaN, but it is also not real data. Interpolating preserves the fault.

**Fix:** detect freezing via standard deviation in a moving window:
```python
def is_frozen(series, window=60, tol=1e-9):
    return series.rolling(window).std() < tol
```
And decide: discard the whole window or flag it as missing and interpolate.

---

## 10. Comparing with Vargas (2019) without adjustment

**Symptom:** claiming "my F1 = 0.68 beats Vargas (F1 = 0.65)".

**Why it is fragile:** the 3W dataset version changed since 2019. The libraries changed. The classes used may differ. Prof. Daniel's thesis documented exactly these variations.

**Fix:** when comparing, always report: dataset version, library versions, subset of classes used, and discuss why the numbers may differ. If possible, run the Vargas (2019) benchmark on the current dataset version and compare on equal footing.

---

## 11. Confusing prognosis with retroactive detection

**Symptom:** the model predicts the label of the current moment `t` using the window `[t-L, t]`. Since label `3` already holds at `t`, this is detection, not prognosis.

**Why it is bad:** it loses the novelty of the thesis.

**Fix:** the label of the window `[t-L, t]` must be "is there slugging in the future interval `[t, t+H]`?" with `H > 0`. Never `H = 0`.

---

## 12. Using BiLSTM for prognosis

**Symptom:** importing `Bidirectional` in Keras.

**Why it is bad:** BiLSTM processes the sequence in both directions. That assumes access to future values, which **does not exist** in a real prognosis scenario (production). You can train like this, but the model is unusable in practice.

**Fix:** use a causal (unidirectional) LSTM.

---

## 13. Losing the trained `scaler`

**Symptom:** trained the model, saved the model, forgot to save the scaler.

**Why it is bad:** to reproduce the prediction on new data, you must apply exactly the same scaler.

**Fix:** save the scaler together with the model:
```python
import joblib
joblib.dump(scaler, 'models/scaler.pkl')
```

---

## 14. Large batch size with LSTM and insufficient memory

**Symptom:** `OutOfMemoryError` on the GPU.

**Fix:** reduce `batch_size` (32 or 16) before reducing `look_back` — the look-back affects the semantics of the model, the batch does not.

---

## 15. Ignoring execution time in the report

**Symptom:** reporting only F1 and SHAP.

**Why it is bad:** for operational use, inference time matters. An LSTM too slow for real time is impractical.

**Fix:** also report in `results/`: training time, mean inference time per sample, memory usage. This enriches the Ch. 4 discussion.

---

## 16. Not versioning the experiments

**Symptom:** three months later, you don't know which `.pkl` corresponds to which configuration.

**Fix:** save each model with an informative name:
```
models/lstm_lb900_h300_units64_drop02_seed42.keras
results/lstm_lb900_h300_units64_drop02_seed42.json
```
And keep a spreadsheet (or `results/experimentos.csv`) with one row per run: hyperparameters, F1, precision, recall, median lead time, date.

---

## 17. Over-smoothing the results plot

**Symptom:** in the notebook, a plot with a nice, clean curve.

**Committee caution:** "where is the real sensor noise?" Smoothing helps the visualization but can hide problems. Always keep an unsmoothed version in `results/figuras_raw/` for reference.

---

## Checklist before running any experiment

- [ ] Does the train/test split respect `poco_id`?
- [ ] Was the scaler fit only on training?
- [ ] Is the random seed fixed?
- [ ] Is the horizon `H > 0`? (prognosis, not detection)
- [ ] Are the features causal (no `center=True`, no lookahead)?
- [ ] Are the metrics appropriate for imbalance?
- [ ] Will the model and scaler be saved with an informative name?
- [ ] Is the configuration recorded in `results/experimentos.csv`?
