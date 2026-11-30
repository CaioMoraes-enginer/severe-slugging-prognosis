# Metodologia — Roteiro das Fases

> **Direção atual (decidida em 04/07/2026):** o trabalho deixou de ser "raso em vários poços + normalização + teste em poços inéditos" e passou a ser um **estudo profundo de UM poço rico em slugging (WELL-00014)** + a destilação de uma **"persona" generalizável do poço propenso**. Ver [tcc-caminhos](../../tcc-caminhos/SKILL.md) e o cronograma em `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html`.

Cada fase tem um **entregável concreto**. Quando o usuário perguntar "o que faço agora?", identifique a fase e proponha o próximo entregável mínimo.

## Os dois pilares do trabalho

1. **Algoritmo preditivo** — LSTM vs XGBoost para o **prognóstico** (H > 0) de Severe Slugging, com lead time, estudado a fundo no poço-foco.
2. **Persona generalizável** — extrair as características que definem o poço propenso (regime de pressão, gradientes, abertura de choke `ABER-CKP`, variabilidade) e empacotá-las como um **fingerprint de risco transferível** a outros poços, com gráficos **antes × depois**.

**Fora de escopo (decisão do autor):** simular novos casos (OLGA) e construir/provar a mitigação ("zerar" o slugging) — isso fica como **trabalho futuro** (proposta de bancada).

**Poços-chave:** WELL-00014 = **foco** (rico em slugging). WELL-00001 = **controle** (tem operação normal *e* 1 evento de slugging → contraste dentro do mesmo poço).

---

## Fase 0 — Preparação do ambiente ✅

**Objetivo:** projeto reprodutível antes de encostar em dado.
**Entregável:** estrutura de pastas, `venv`, `requirements.txt` travado, `.gitignore`, Git + repositório privado, 3W clonado em `data/raw/3W`.

---

## Fase 1 — EDA / Caracterização de Amostra 🟡

**Objetivo:** entender o dado antes de tocá-lo; e **escolher os poços-chave**.
**Notebook:** `01_exploracao.ipynb` · **Relatório:** `00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`

**Ações:** inventário (contagem, origem, poços, duração); qualidade (NaN/congelados nas 29 variáveis); assinatura do slugging (variabilidade, amplitude, FFT/autocorrelação, espectro); propagação entre sensores; real × simulado; seleção de variáveis (regra do benchmark).

**Decisões que fecham a fase:** descartes por qualidade; **desenho do prognóstico** (o rótulo 103 não existe nesta amostra → o alvo é entre instâncias, não intra-arquivo); **definição do poço-foco (WELL-00014) e do controle (WELL-00001)**.

**Regra de ouro:** só observar e documentar — não limpar/filtrar ainda.

---

## Fase 2 — Limpeza ✅ (rota executada em 04/07/2026)

**Objetivo:** dado limpo (qualidade), pronto para janelar. **A normalização NÃO é aqui** — é *train-only* na Fase 3 (evita vazamento).
**Script:** `src/limpeza.py` · **Notebook:** `02_limpeza.ipynb` · **Saída:** `data/interim/limpo/` + `results/eda/limpeza_sumario.csv`

**Rota (7 passos):** (1) escopo = classes 0+3, poços WELL-00014 (foco) + WELL-00001 (controle) + todas as simuladas; separação por instância, sem reamostrar; (2) **P-PDG = 0 → ausente** (sensor morto); (3) congelados (run idêntico ≥ 60 s) → ausente; (4) NaN: interpolar só gaps curtos (< 30 s), gaps longos ficam NaN; (5) disponibilidade **por instância** (var > 50% ausente = indisponível); (6) **sem normalização**; (7) salvar limpo com `poco_id`/`origem`/`class`.

**Resultado (199 instâncias):** núcleo confiável **P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP** (usáveis ~87–100%); **P-PDG só ~53%** (usar só onde vivo); **ABER-CKP só ~16%** → a alavanca da choke é rara no 3W (a persona não pode depender dela).

---

## Fase 3 — Janelamento (sliding window) — a mais importante

**Objetivo:** transformar séries em pares (janela → rótulo futuro) para prognóstico.
**Notebook:** `03_janelamento.ipynb`

**Conceitos:** look-back (L), horizonte (H > 0), passo (S). Rótulo da janela `[t-L, t]` = "haverá slugging em `[t, t+H]`?".

**⚠️ Look-back coerente com a física:** o slugging tem período de **minutos a horas** (não segundos). O look-back deve refletir isso (a janela de referência do Vargas é ~5 h) — janelas de 15–60 s são insuficientes.

**Estratégia de validação (nova direção):** o modelo é estudado no **WELL-00014** (foco), com **split temporal** dentro do poço (não há muitos poços para leave-one-well-out); o **WELL-00001** é reservado como **controle** e as instâncias **simuladas** como reforço/validação. Fit do scaler só no treino. Salvar `X/y` em `data/processed`.

---

## Fase 4 — Modelos Baseline

**Objetivo:** primeira referência de F1.
**Notebooks:** `04_lstm.ipynb`, `05_xgboost.ipynb`

LSTM (entrada 3D, causal/unidirecional, `class_weight` para desbalanceamento); XGBoost (features estatísticas por janela, `scale_pos_weight`). Registrar F1/precisão/recall em `results/baseline.csv`.

---

## Fase 5 — Otimização de Hiperparâmetros

**Objetivo:** melhor configuração por modelo.
**Ferramenta:** Optuna. **Validação cruzada temporal dentro do poço-foco** (não `GroupKFold` por poço, dado o foco em 1 poço). Registrar em `results/otimizacao.csv`.

---

## Fase 6 — Avaliação e Generalização

**Objetivo:** desempenho real e honesto.
**Métricas:** Precisão, Recall, F1, matriz de confusão, **curva Precision-Recall**, e o **lead time** (diferencial). **Validação no WELL-00001 (controle) e nas simuladas** — não em "muitos poços inéditos" (não existem). Comparar com a literatura sempre reportando versão do 3W e das bibliotecas.

---

## Fase 7 — Explicabilidade (SHAP)

**Objetivo:** validar coerência físico-operacional **e alimentar a persona**.
Rodar TreeSHAP (XGBoost) / KernelSHAP (LSTM); esperar P-PDG, P-TPT, P-MON-CKP no topo. O SHAP é a ponte: mostra que o modelo aprendeu a **física**, não o poço. Figuras + discussão para o Cap. 4.

---

## Fase 8 — Persona do Poço Propenso & Generalização (o diferencial) ⭐

**Objetivo:** transformar o estudo de 1 poço numa **característica transferível**.

**Ações:**
1. Extrair as características do poço propenso: regime de pressão (níveis médios), **gradientes** (`P-PDG − P-TPT`, `P-TPT − P-MON-CKP` = coluna hidrostática), **abertura de choke `ABER-CKP`**, variabilidade/margem de estabilidade.
2. **Contraste normal × slugging no WELL-00001** (mesmo poço → controla a identidade) — validação mais limpa da persona.
3. Montar o **perfil/persona de risco** (fingerprint): "um poço com este regime tende a golfar".
4. **Gráficos antes × depois** — a assinatura visual (normal × slugging / precursor → evento).
5. Argumentar a **generalização da característica** com coerência física (SHAP) + WELL-00001 + simuladas.

**Honestidade:** com 1 poço real, a persona é **hipótese validada**, não prova estatística. É a principal limitação de validade externa — declarada abertamente.

---

## Fase 9 — Escrita e Defesa

Redação contínua (Cap. 1–5, LaTeX/ABNT — ver [escrita_academica](escrita_academica.md)); exame de qualificação; monografia final; defesa (slides + ensaio); **trabalho futuro: proposta de bancada experimental de mitigação**; entrega do relatório final.

---

## Regras que valem em todas as fases

- **Prognóstico, não detecção** (H > 0; medir lead time).
- **Sem vazamento** (ver [armadilhas_comuns](armadilhas_comuns.md)): scaler só no treino; features causais; rótulos (`class`/`state`) nunca como feature.
- **Mostrar o ruído/desvio-padrão real** — nunca suavizar para "enfeitar".
- **Anti-overfitting:** early stopping, dropout, sementes fixas, média ± desvio entre execuções.
- **Reportar sempre a versão do 3W e das bibliotecas** ao comparar com a literatura.


## Relacionados

[dataset_3w](dataset_3w.md) · [modelos_ml](modelos_ml.md) · [metodos_slugging_literatura](metodos_slugging_literatura.md) · [escrita_academica](escrita_academica.md) · [armadilhas_comuns](armadilhas_comuns.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
