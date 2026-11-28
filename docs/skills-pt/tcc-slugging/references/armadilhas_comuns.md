# Armadilhas Comuns — Guia de Revisão

Use esta referência sempre que o usuário colar código, propor uma abordagem ou pedir para revisar experimentos. Cada armadilha aqui **já derrubou TCCs** — literalmente ou por questionamento da banca. Aponte-as diretamente quando detectá-las.

## 1. Vazamento por divisão aleatória (o pior de todos)

**Sintoma no código:**
```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
```

**Por que é fatal:** se um poço aparece no treino e no teste, o modelo aprende as idiossincrasias daquele poço (calibração de sensor, faixa operacional, ruído específico) e reencontra no teste. F1 explode artificialmente e não reflete generalização real.

**Correção:**
```python
from sklearn.model_selection import GroupShuffleSplit
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
idx_train, idx_test = next(gss.split(X, y, groups=poco_ids))
```

**Como identificar o poço:** o nome do arquivo `.parquet` no 3W contém o identificador. Extrair antes de concatenar as janelas.

---

## 2. Vazamento pelo scaler

**Sintoma:**
```python
scaler = StandardScaler()
X = scaler.fit_transform(X)  # ❌ ANTES da divisão
X_train, X_test = train_test_split(X, ...)
```

**Por que é ruim:** média e desvio padrão calculados incluem informação do teste. O modelo treina já sabendo estatísticas da distribuição de teste.

**Correção:**
```python
X_train, X_test = train_test_split(X, ...)  # dividir primeiro
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)     # fit + transform só no treino
X_test = scaler.transform(X_test)           # apenas transform no teste
```

---

## 3. Vazamento temporal pelo look-back

**Sintoma:** ao gerar janelas de treino e teste, a janela de teste começa dentro do intervalo de treino, ou vice-versa.

**Por que é ruim:** o modelo já viu no treino uma janela que se sobrepõe temporalmente ao teste.

**Correção:** dividir primeiro os arquivos/instâncias em treino e teste. **Depois** gerar janelas dentro de cada partição, nunca cruzando fronteiras entre partições.

---

## 4. Rótulo futuro contaminando features

**Sintoma:** durante a Fase 3, uma feature calculada na janela `[t-L, t]` usa acidentalmente valores do intervalo futuro `[t, t+H]`.

**Exemplo típico:** filtros com `pandas.rolling()` centered (`center=True`) — a janela olha metade para trás e metade para frente.

**Correção:** sempre `center=False` para features causais. Verificar toda operação de suavização, interpolação, agregação.

---

## 5. Métrica errada para problema desbalanceado

**Sintoma:** reportar apenas acurácia. Slugging é minoritário. Um modelo que sempre prediz "não slugging" acerta 95% das vezes e é inútil.

**Correção:** reportar Precisão, Recall, F1 e matriz de confusão. Ver `modelos_ml.md`.

---

## 6. Não semear geradores aleatórios

**Sintoma:** cada execução dá resultado diferente. Impossível comparar experimentos.

**Correção:** semear tudo:
```python
import random, numpy as np, tensorflow as tf, os
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)
# Para XGBoost: passar random_state=SEED
```

Mesmo assim, LSTM na GPU pode ter não-determinismo residual — reportar isso na monografia.

---

## 7. Comparar F1 sem intervalo de confiança

**Sintoma:** afirmar que "LSTM (F1=0.72) é melhor que XGBoost (F1=0.71)".

**Por que é fraco:** uma diferença de 0.01 pode ser ruído. Sem múltiplas execuções (com sementes diferentes) e intervalo de confiança, a afirmação é injustificada.

**Correção:** rodar 5 sementes por configuração, reportar média ± desvio padrão. O TCC do Prof. Daniel já usa esse padrão.

---

## 8. Overfitting no conjunto de validação (Fase 5)

**Sintoma:** otimizar hiperparâmetros com Optuna/GridSearch e depois reportar performance na mesma partição de validação.

**Por que é ruim:** com 500 tentativas de Optuna, você encontra a config que sobreajusta ao val. Não generaliza.

**Correção:** separar em três partições: **treino** → treino do modelo, **validação** → escolha de hiperparâmetros, **teste** → **avaliar apenas uma vez** ao final. O teste **não** entra em loop de decisão.

---

## 9. Interpolação de dados congelados

**Sintoma:** sensor travou em X por 30 minutos. O código interpola porque só olhou NaN.

**Por que é ruim:** valor congelado não é NaN, mas também não é dado real. Interpolar preserva o defeito.

**Correção:** detectar congelamento via desvio padrão em janela móvel:
```python
def eh_congelado(serie, janela=60, tol=1e-9):
    return serie.rolling(janela).std() < tol
```
E decidir: descartar a janela inteira ou marcar como missing e interpolar.

---

## 10. Comparar com Vargas (2019) sem ajuste

**Sintoma:** afirmar "meu F1 = 0.68 supera Vargas (F1 = 0.65)".

**Por que é frágil:** a versão do 3W dataset mudou desde 2019. As bibliotecas mudaram. As classes usadas podem diferir. O TCC do Prof. Daniel documentou justamente essas variações.

**Correção:** ao comparar, sempre reportar: versão do dataset, versão das bibliotecas, subconjunto de classes usado, e discutir por que os números podem diferir. Se possível, rodar o benchmark de Vargas (2019) na versão atual do dataset e comparar em pé de igualdade.

---

## 11. Confundir prognóstico com detecção retroativa

**Sintoma:** o modelo prevê o rótulo do próprio momento `t` usando a janela `[t-L, t]`. Como o rótulo `3` já vale em `t`, isso é detecção, não prognóstico.

**Por que é ruim:** perde o diferencial do TCC.

**Correção:** o rótulo da janela `[t-L, t]` deve ser "há slugging no intervalo futuro `[t, t+H]`?" com `H > 0`. Nunca `H = 0`.

---

## 12. Usar BiLSTM para prognóstico

**Sintoma:** import `Bidirectional` no Keras.

**Por que é ruim:** BiLSTM processa a sequência nos dois sentidos. Isso pressupõe acesso a valores futuros, o que **não existe** em cenário de prognóstico real (produção). Você pode treinar assim, mas o modelo é inutilizável na prática.

**Correção:** usar LSTM causal (unidirecional).

---

## 13. Perder o `scaler` treinado

**Sintoma:** treinou o modelo, salvou o modelo, esqueceu de salvar o scaler.

**Por que é ruim:** para reproduzir a predição em novos dados, você precisa aplicar exatamente o mesmo scaler.

**Correção:** salvar o scaler junto com o modelo:
```python
import joblib
joblib.dump(scaler, 'models/scaler.pkl')
```

---

## 14. Batch size grande com LSTM e memória insuficiente

**Sintoma:** `OutOfMemoryError` na GPU.

**Correção:** reduzir `batch_size` (32 ou 16) antes de reduzir `look_back` — o look-back afeta a semântica do modelo, o batch não.

---

## 15. Ignorar o tempo de execução no relatório

**Sintoma:** reportar apenas F1 e SHAP.

**Por que é ruim:** para uso operacional, tempo de inferência importa. LSTM lento demais para tempo real é impraticável.

**Correção:** reportar em `results/` também: tempo de treino, tempo médio de inferência por amostra, uso de memória. Isso enriquece a discussão do Cap. 4.

---

## 16. Não versionar os experimentos

**Sintoma:** três meses depois, você não sabe qual `.pkl` corresponde a qual configuração.

**Correção:** salvar cada modelo com nome informativo:
```
models/lstm_lb900_h300_units64_drop02_seed42.keras
results/lstm_lb900_h300_units64_drop02_seed42.json
```
E manter uma planilha (ou `results/experimentos.csv`) com uma linha por execução: hiperparâmetros, F1, precisão, revocação, lead time mediano, data.

---

## 17. Suavizar demais o gráfico de resultados

**Sintoma:** no notebook, um gráfico com curva bonita e limpa.

**Cuidado da banca:** "onde está o ruído real dos sensores?" Suavizar ajuda a visualização mas pode esconder problemas. Sempre mantenha uma versão sem suavização em `results/figuras_raw/` para referência.

---

## Checklist antes de rodar qualquer experimento

- [ ] Divisão treino/teste respeita `poco_id`?
- [ ] Scaler foi ajustado apenas no treino?
- [ ] Semente aleatória fixada?
- [ ] Horizonte `H > 0`? (prognóstico, não detecção)
- [ ] Features causais (sem `center=True`, sem lookahead)?
- [ ] Métricas apropriadas para desbalanceamento?
- [ ] Modelo e scaler serão salvos com nome informativo?
- [ ] Configuração registrada em `results/experimentos.csv`?


## Relacionados

[modelos_ml](modelos_ml.md) · [metodologia_fases](metodologia_fases.md) · [dataset_3w](dataset_3w.md) · [metodos_slugging_literatura](metodos_slugging_literatura.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
