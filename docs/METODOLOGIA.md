# Metodologia e Referência do Dataset

Este documento detalha a metodologia e o 3W dataset do TCC *Prognóstico de Severe Slugging em Poços de
Petróleo Offshore*. É autocontido, de modo que o repositório possa ser entendido sem material externo.

---

## 1. O fenômeno físico: Severe Slugging

O Severe Slugging (intermitência severa) é uma instabilidade hidráulica do escoamento multifásico. O
líquido se acumula na base do riser submarino e bloqueia a passagem do gás; o gás se comprime atrás do
bloqueio até que sua pressão vença a coluna hidrostática de líquido, produzindo uma ejeção violenta e de
alta pressão. O ciclo é **periódico** e **auto-sustentado**.

**Assinatura nos sensores:** oscilação periódica em todas as variáveis de pressão, com defasagem de fase
entre sensores em pontos diferentes (fundo do poço → leito marinho → superfície).

**Consequências:** fadiga de equipamentos, prejuízo à separação de fases, queda da produção média e risco
de segurança.

---

## 2. O 3W dataset

Base pública de Vargas (2019), mantida pela Petrobras em
[github.com/petrobras/3W](https://github.com/petrobras/3W). Séries temporais multivariadas amostradas a
**1 Hz**, de instâncias reais, simuladas (OLGA) e desenhadas à mão.

### 2.1 Variáveis (colunas dos parquets)

| Variável | Descrição | Unidade | Relevância p/ slugging |
|----------|-----------|:-------:|:----------------------:|
| `P-PDG` | Pressão no Permanent Downhole Gauge (fundo do poço) | Pa | **alta** |
| `P-TPT` | Pressão no Temperature/Pressure Transducer (leito marinho) | Pa | **alta** |
| `T-TPT` | Temperatura no TPT | °C | média |
| `P-MON-CKP` | Pressão a montante da choke de produção (superfície) | Pa | **alta** |
| `T-JUS-CKP` | Temperatura a jusante da choke de produção | °C | média |
| `P-JUS-CKGL` | Pressão a jusante da choke de gas lift | Pa | baixa |
| `QGL` | Vazão de gas lift | m³/s | baixa |
| `class` | Rótulo do estado da observação | — | alvo |

Como os poços operam por elevação natural (sem gas lift ativo), espera-se que as variáveis de gas lift
tenham baixa importância — hipótese que o SHAP vai testar na Fase 7.

> **Nota sobre o schema atual:** a versão baixada do 3W traz 29 colunas (não as 10 do artigo original) e
> não contém `T-JUS-CKGL`. As variáveis mais confiáveis para o slugging (quase sem NaN na classe 3) são
> `P-PDG`, `P-TPT`, `P-MON-CKP`, `T-TPT` e `T-JUS-CKP`.

### 2.2 Semântica dos rótulos (coluna `class`)

- `0` — Operação Normal
- `101–108` — período **transiente** da anomalia *k*
- `1–8` — período **estável** da anomalia *k*

Para este TCC: `0` (normal), `103` (transiente de slugging) e `3` (slugging estável). A janela de
confirmação de referência para o slugging é de **~5 horas** (Vargas, 2019), o que orienta a escolha do
tamanho do *look-back*.

> **Observação metodológica importante:** na versão atual do 3W, as instâncias da classe 3 estão rotuladas
> apenas como estável (`3`) — o transiente `103` não aparece nesta amostra. Ou seja, não há transição
> normal→slugging dentro do mesmo arquivo, e o prognóstico é formulado **entre instâncias inteiras**
> (normais × slugging), e não pela virada intra-arquivo. Essa é a decisão de desenho central da Fase 3.

---

## 3. Roteiro das 8 fases

| Fase | Objetivo | Entregável |
|:---:|---|---|
| **0 — Preparação** | Projeto reprodutível antes de tocar no dado | Estrutura de pastas, `venv`, `requirements.txt` travado, 3W clonado |
| **1 — EDA** | Entender o dado | Gráficos da oscilação, inventário de qualidade (NaN/congelados), contagem de classes e poços |
| **2 — Limpeza** | Séries limpas e normalizadas | Tratamento de NaN e congelados, `StandardScaler` por poço, coluna `poco_id` |
| **3 — Janelamento** | Transformar séries em pares (janela → rótulo futuro) | Arrays `X/y`, divididos **por poço**, scaler salvo |
| **4 — Baseline** | Primeira referência de desempenho | F1/precisão/recall para LSTM e XGBoost |
| **5 — Otimização** | Melhor config por modelo | Busca com Optuna + `GroupKFold` |
| **6 — Avaliação** | Desempenho real em poços inéditos | Métricas, curva PR, boxplot de **lead time** |
| **7 — SHAP** | Validar a coerência física | Summary/dependence/force plots + discussão |

### 3.1 Janela deslizante (Fase 3, a ideia central)

- **Look-back (L):** segundos de histórico que o modelo enxerga.
- **Horizonte (H):** segundos à frente que ele prevê (**deve ser > 0** para prognóstico).
- **Passo (S):** avanço entre janelas consecutivas.

Rótulo da janela: *ocorre slugging (rótulo 3 ou 103) em `[t, t+H]`?*

Parâmetros a varrer: `L ∈ {300, 900, 1800, 3600} s`, `H ∈ {60, 300, 600} s`, `S ∈ {30, 60} s`.

---

## 4. Regras anti-vazamento (inegociáveis)

1. **Dividir por poço**, nunca aleatoriamente — o mesmo poço não pode aparecer no treino e no teste.
2. **Ajustar o scaler só no treino**, depois `transform` no teste.
3. **Somente features causais** — sem `rolling(center=True)`, sem espiar `[t, t+H]`.
4. **Horizonte `H > 0`** — caso contrário é detecção, não prognóstico.
5. **Semear tudo** e travar as versões das bibliotecas para reprodutibilidade.

Ver as referências das skills do TCC para o checklist completo de "armadilhas comuns".

---

## 5. Protocolo de avaliação

Classificação binária desbalanceada → reportar **Precisão, Recall, F1, matriz de confusão, curva PR** e a
distribuição de **lead time** específica do trabalho. Comparar com a literatura (Vargas 2019; Fernandes
Junior 2022) somente após normalizar a versão do dataset, as versões das bibliotecas e o subconjunto de
classes.
