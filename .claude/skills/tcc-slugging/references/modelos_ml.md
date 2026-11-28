# Machine Learning Models — LSTM and XGBoost

Reference for implementing and discussing the two proposed models. Use it when the user is in Phase 4 (baseline) or Phase 5 (optimization).

## Why these two models?

Choice justified in the PRH Project (Moraes, 2024):

- **LSTM** — a memory-cell architecture able to capture long-term temporal dependencies. Theoretical reference for time series (Goodfellow, Bengio, Courville, 2016).
- **XGBoost** — an efficient implementation of Gradient Boosting. Extremely competitive in tabular ML competitions (Pedregosa et al., 2011; Chen; Guestrin, 2016).

The comparison between a **sequential** approach (LSTM) and a **tabular** approach (XGBoost) answers an interesting scientific question: **for slugging prognosis, does long-term memory pay off its computational cost?** If XGBoost with statistical features gets close to the LSTM, that is a publishable result.

---

## LSTM (Long Short-Term Memory)

### Expected input

3D tensor: `(batch_size, look_back, n_features)`.

- `batch_size` — number of samples processed at once (typical: 32, 64, 128).
- `look_back` — window length in time steps. For the 3W sampled at 1 Hz, `look_back=300` means 5 minutes of history.
- `n_features` — 8 (the sensor variables).

**Label:** binary, shape `(batch_size,)` or `(batch_size, 1)`. Value 1 if there is slugging in the future horizon, 0 otherwise.

### Baseline architecture

```python
from tensorflow.keras import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

model = Sequential([
    LSTM(64, input_shape=(look_back, n_features)),
    Dropout(0.2),
    Dense(1, activation='sigmoid')
])
model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)
```

### Training

```python
from tensorflow.keras.callbacks import EarlyStopping
import tensorflow as tf

tf.random.set_seed(42)  # reproducibility

es = EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True
)

model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=50,
    batch_size=64,
    callbacks=[es],
    class_weight={0: 1.0, 1: positive_weight}  # see imbalance below
)
```

### Specific cautions

1. **Preserve temporal order.** Do not shuffle the samples within each instance. The LSTM relies on order to learn.
2. **`class_weight` for imbalance.** Slugging is the minority. Compute `positive_weight = n_negatives / n_positives` on the training set and pass it to `fit`.
3. **`return_sequences=True`** only if you stack multiple LSTM layers. The last LSTM must have `return_sequences=False` (default) to produce a single vector that goes to the dense layer.
4. **Batch normalization** between LSTMs can help, but watch the `training` mode at eval time.
5. **Bidirectional (BiLSTM)** is only valid if you have access to **future** data in the window — which is **not** the case in prognosis. Do not use BiLSTM.

### Search space for optimization (Phase 5)

| Hyperparameter | Suggested values |
|----------------|------------------|
| LSTM layers | 1, 2, 3 |
| Units per layer | 32, 64, 128, 256 |
| Dropout | 0.1, 0.2, 0.3, 0.5 |
| Learning rate | 1e-4 to 1e-2 (log scale) |
| Batch size | 32, 64, 128 |
| Look-back | 300, 900, 1800, 3600 |

Use Optuna for efficient search. GridSearch is impractical in this space.

---

## XGBoost (Extreme Gradient Boosting)

### Expected input

2D matrix: `(n_samples, n_derived_features)`.

Since the window is 3D, you must **flatten** or **summarize** it. Recommended: statistical features.

### Recommended feature engineering

For each of the 8 sensor variables, compute over the `look_back`-step window:

- Mean
- Standard deviation
- Minimum, maximum
- First value, last value
- Slope (angular coefficient of the linear regression over time) — captures trend
- Skewness, kurtosis — capture asymmetry/tails
- Autocorrelation at lag = expected_slugging_period (optional, but physically motivated)

This yields `8 sensors × ~8 features = ~64 features`. Much more manageable than `8 × look_back = thousands`.

**Alternative (not recommended):** flatten the window into `look_back * 8` features. Loses interpretability and explodes dimensionality.

### Baseline model

```python
from xgboost import XGBClassifier

model = XGBClassifier(
    objective='binary:logistic',
    eval_metric='logloss',
    random_state=42,
    scale_pos_weight=positive_weight,  # imbalance
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1
)

model.fit(
    X_train, y_train,
    eval_set=[(X_val, y_val)],
    early_stopping_rounds=20,
    verbose=False
)
```

### Specific cautions

1. **`scale_pos_weight`** for imbalance — same logic as the LSTM's `class_weight`.
2. **`early_stopping_rounds`** to avoid overfitting on `n_estimators`.
3. **Do not use `eval_metric='error'`** — logloss or AUC-PR are more appropriate here.
4. **Feature importance:** XGBoost gives `feature_importances_` "for free". Use it as a sanity check before SHAP.

### Search space for optimization

| Hyperparameter | Range |
|----------------|-------|
| `max_depth` | 3 to 10 |
| `n_estimators` | 100 to 1000 |
| `learning_rate` | 0.01 to 0.3 (log) |
| `subsample` | 0.6 to 1.0 |
| `colsample_bytree` | 0.6 to 1.0 |
| `min_child_weight` | 1 to 10 |
| `gamma` | 0 to 5 |

---

## Cross-validation (for both)

**Always `GroupKFold` with `groups=poco_id`.** Never plain `KFold`.

```python
from sklearn.model_selection import GroupKFold

gkf = GroupKFold(n_splits=5)
for fold, (idx_train, idx_val) in enumerate(gkf.split(X, y, groups=well_ids)):
    X_tr, X_v = X[idx_train], X[idx_val]
    y_tr, y_v = y[idx_train], y[idx_val]
    # ... train and evaluate
```

This guarantees that no well appears simultaneously in training and validation within each fold.

---

## Evaluation metrics

Imbalanced binary problem. **Never report accuracy alone.**

### Mandatory metrics

- **Precision:** of the fired alarms, how many were really slugging?
- **Recall (Sensitivity):** of the real sluggings, how many were detected?
- **F1-Score:** harmonic mean of precision and recall. Balances the two.
- **Confusion matrix:** transparent and mandatory in any result.

### Curves

- **Precision-Recall (PR):** preferred in imbalanced problems.
- **ROC:** may be reported, but with care — in highly imbalanced problems it inflates the impression of performance.

### Metric specific to this thesis

- **Lead time:** for each true positive, how many seconds before the start of slugging (steady, label 3) did the model predict? Report median, IQR, and boxplot.

An F1 of 0.7 with a median lead time of 10 seconds is **operationally worse** than an F1 of 0.6 with a median lead time of 5 minutes, because the goal is to allow reaction time.

---

## Saving and loading

### LSTM

```python
model.save('models/lstm_final.keras')
# later:
from tensorflow.keras.models import load_model
model = load_model('models/lstm_final.keras')
```

### XGBoost

```python
model.save_model('models/xgboost_final.json')
# later:
from xgboost import XGBClassifier
model = XGBClassifier()
model.load_model('models/xgboost_final.json')
```

### Scaler (indispensable)

```python
import joblib
joblib.dump(scaler, 'models/scaler.pkl')
scaler = joblib.load('models/scaler.pkl')
```

---

## Discussion for the monograph

### Advantages and limitations of the LSTM

**Advantages:**
- Captures temporal dependencies natively.
- Requires no manual feature engineering.

**Limitations:**
- Higher computational cost (slower training, especially with a large look-back).
- Sensitive to initialization; requires multiple runs for stability.
- More complex explainability (SHAP for deep learning is more costly).

### Advantages and limitations of XGBoost

**Advantages:**
- Fast training.
- Robust to missing values (handles NaN natively).
- Interpretable feature importance.
- SHAP's `TreeExplainer` is fast and exact.

**Limitations:**
- Requires feature engineering to capture temporality.
- May miss complex sequential patterns.
- Sensitive to the choice of derived features.

This discussion is directly usable in **Ch. 4** and **Ch. 5** of the monograph.
