# Modelos de Aprendizado de Máquina — LSTM e XGBoost

Referência para implementação e discussão dos dois modelos propostos. Use quando o usuário estiver na Fase 4 (baseline) ou Fase 5 (otimização).

## Por que estes dois modelos?

Escolha justificada no Projeto PRH (Moraes, 2024):

- **LSTM** — arquitetura de células de memória capaz de capturar dependências temporais de longo prazo. Referência teórica para séries temporais (Goodfellow, Bengio, Courville, 2016).
- **XGBoost** — implementação eficiente de Gradient Boosting. Extremamente competitivo em competições de ML tabular (Pedregosa et al., 2011; Chen; Guestrin, 2016).

A comparação entre uma abordagem **sequencial** (LSTM) e uma abordagem **tabular** (XGBoost) responde a uma pergunta científica interessante: **para prognóstico de slugging, a memória de longo prazo compensa o custo computacional?** Se XGBoost com features estatísticas se aproximar do LSTM, isso é um resultado publicável.

---

## LSTM (Long Short-Term Memory)

### Entrada esperada

Tensor 3D: `(batch_size, look_back, n_features)`.

- `batch_size` — número de amostras processadas por vez (típico: 32, 64, 128).
- `look_back` — comprimento da janela em passos temporais. Para o 3W amostrado a 1 Hz, `look_back=300` significa 5 minutos de histórico.
- `n_features` — 8 (as variáveis de sensor).

**Rótulo:** binário, forma `(batch_size,)` ou `(batch_size, 1)`. Valor 1 se há slugging no horizonte futuro, 0 caso contrário.

### Arquitetura baseline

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

### Treinamento

```python
from tensorflow.keras.callbacks import EarlyStopping
import tensorflow as tf

tf.random.set_seed(42)  # reprodutibilidade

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
    class_weight={0: 1.0, 1: peso_positivo}  # ver desbalanceamento abaixo
)
```

### Cuidados específicos

1. **Ordem temporal preservada.** Não embaralhe as amostras dentro de cada instância. O LSTM depende da ordem para aprender.
2. **`class_weight` para desbalanceamento.** Slugging é minoritário. Calcule `peso_positivo = n_negativos / n_positivos` no treino e passe para o `fit`.
3. **`return_sequences=True`** apenas se você empilhar múltiplas camadas LSTM. A última LSTM deve ter `return_sequences=False` (default) para gerar um vetor único que vai para a densa.
4. **Batch normalization** entre LSTMs pode ajudar, mas cuidado com o modo `training` no eval.
5. **Bidirecional (BiLSTM)** só é válido se você tiver acesso a dados **futuros** na janela — o que **não é o caso** em prognóstico. Não use BiLSTM.

### Espaço de busca para otimização (Fase 5)

| Hiperparâmetro | Valores sugeridos |
|----------------|-------------------|
| Camadas LSTM | 1, 2, 3 |
| Unidades por camada | 32, 64, 128, 256 |
| Dropout | 0.1, 0.2, 0.3, 0.5 |
| Learning rate | 1e-4 a 1e-2 (escala log) |
| Batch size | 32, 64, 128 |
| Look-back | 300, 900, 1800, 3600 |

Use Optuna para busca eficiente. GridSearch é impraticável neste espaço.

---

## XGBoost (Extreme Gradient Boosting)

### Entrada esperada

Matriz 2D: `(n_samples, n_features_derivadas)`.

Como a janela é 3D, é preciso **achatar** ou **resumir**. Recomendado: features estatísticas.

### Feature engineering recomendado

Para cada uma das 8 variáveis de sensor, calcular na janela de `look_back` passos:

- Média
- Desvio padrão
- Mínimo, máximo
- Primeiro valor, último valor
- Slope (coeficiente angular da regressão linear no tempo) — captura tendência
- Skewness, kurtosis — captura assimetria/caudas
- Autocorrelação em lag = período_esperado_slugging (opcional, mas fisicamente motivado)

Isso gera `8 sensores × ~8 features = ~64 features`. Muito mais gerenciável do que `8 × look_back = milhares`.

**Alternativa (não recomendada):** achatar a janela em `look_back * 8` features. Perde interpretabilidade e explode dimensionalidade.

### Modelo baseline

```python
from xgboost import XGBClassifier

model = XGBClassifier(
    objective='binary:logistic',
    eval_metric='logloss',
    random_state=42,
    scale_pos_weight=peso_positivo,  # desbalanceamento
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

### Cuidados específicos

1. **`scale_pos_weight`** para desbalanceamento — mesma lógica do `class_weight` do LSTM.
2. **`early_stopping_rounds`** para evitar overfitting no `n_estimators`.
3. **Não usar `eval_metric='error'`** — logloss ou AUC-PR são mais apropriados aqui.
4. **Feature importance:** XGBoost dá `feature_importances_` "de graça". Use isso como sanity check antes do SHAP.

### Espaço de busca para otimização

| Hiperparâmetro | Faixa |
|----------------|-------|
| `max_depth` | 3 a 10 |
| `n_estimators` | 100 a 1000 |
| `learning_rate` | 0.01 a 0.3 (log) |
| `subsample` | 0.6 a 1.0 |
| `colsample_bytree` | 0.6 a 1.0 |
| `min_child_weight` | 1 a 10 |
| `gamma` | 0 a 5 |

---

## Validação cruzada (para ambos)

**Sempre `GroupKFold` com `groups=poco_id`.** Nunca `KFold` puro.

```python
from sklearn.model_selection import GroupKFold

gkf = GroupKFold(n_splits=5)
for fold, (idx_train, idx_val) in enumerate(gkf.split(X, y, groups=poco_ids)):
    X_tr, X_v = X[idx_train], X[idx_val]
    y_tr, y_v = y[idx_train], y[idx_val]
    # ... treinar e avaliar
```

Isso garante que nenhum poço aparece simultaneamente em treino e validação em cada fold.

---

## Métricas de avaliação

Problema binário desbalanceado. **Nunca reporte apenas acurácia.**

### Métricas obrigatórias

- **Precisão (Precision):** dos alarmes disparados, quantos eram realmente slugging?
- **Revocação (Recall / Sensibilidade):** dos slugging reais, quantos foram detectados?
- **F1-Score:** média harmônica de precisão e revocação. Equilibra os dois.
- **Matriz de confusão:** transparente e obrigatória em qualquer resultado.

### Curvas

- **Precision-Recall (PR):** preferida em problemas desbalanceados.
- **ROC:** pode ser reportada, mas com cuidado — em problemas muito desbalanceados infla a impressão de performance.

### Métrica adicional específica ao TCC

- **Lead time:** para cada verdadeiro positivo, quantos segundos antes do início do slugging (estável, rótulo 3) o modelo previu? Reportar mediana, IQR e boxplot.

Um F1 de 0.7 com lead time mediano de 10 segundos é **pior operacionalmente** que um F1 de 0.6 com lead time mediano de 5 minutos, porque o objetivo é dar tempo de reação.

---

## Salvamento e carregamento

### LSTM

```python
model.save('models/lstm_final.keras')
# depois:
from tensorflow.keras.models import load_model
model = load_model('models/lstm_final.keras')
```

### XGBoost

```python
model.save_model('models/xgboost_final.json')
# depois:
from xgboost import XGBClassifier
model = XGBClassifier()
model.load_model('models/xgboost_final.json')
```

### Scaler (imprescindível)

```python
import joblib
joblib.dump(scaler, 'models/scaler.pkl')
scaler = joblib.load('models/scaler.pkl')
```

---

## Discussão para a monografia

### Vantagens e limitações do LSTM

**Vantagens:**
- Captura dependências temporais nativamente.
- Não requer feature engineering manual.

**Limitações:**
- Custo computacional maior (treino mais lento, especialmente com look-back grande).
- Sensível a inicialização; requer múltiplas execuções para estabilidade.
- Explicabilidade mais complexa (SHAP para deep learning é mais custoso).

### Vantagens e limitações do XGBoost

**Vantagens:**
- Rapidez de treino.
- Robustez a valores ausentes (trata NaN nativamente).
- Feature importance interpretável.
- `TreeExplainer` do SHAP é rápido e exato.

**Limitações:**
- Requer feature engineering para captar temporalidade.
- Pode perder padrões sequenciais complexos.
- Sensível à escolha das features derivadas.

Esta discussão é diretamente aproveitável no **Cap. 4** e **Cap. 5** da monografia.


## Relacionados

[metodologia_fases](metodologia_fases.md) · [armadilhas_comuns](armadilhas_comuns.md) · [dataset_3w](dataset_3w.md) · [metodos_slugging_literatura](metodos_slugging_literatura.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
