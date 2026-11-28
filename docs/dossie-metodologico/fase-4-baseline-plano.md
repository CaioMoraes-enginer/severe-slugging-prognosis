---
tags: [tcc, metodologia, fase4, baseline, xgboost, lstm]
---

# Fase 4: Modelos baseline (plano fundamentado)

> **Data:** 28/11/2026 · **Status:** plano aprovado para execução. Toda decisão abaixo sai de uma referência; os fichamentos com página estão em [`../../bibliografia/fichamentos/`](../../bibliografia/fichamentos/).

A Fase 4 treina três modelos sobre as janelas da Fase 3 (30 min, passo de 60 s, 3 sensores) e mede o desempenho na validação real: um **dummy** (piso), o **XGBoost** (sobre estatísticas da janela) e a **LSTM** (sobre a sequência da janela).

## Ordem de execução e fundamento de cada decisão

| # | Decisão | Fundamento |
|---|---|---|
| 1 | **Transformar cada janela em estatísticas** para o XGBoost (o XGBoost recebe uma tabela, não uma sequência) | Marins et al. (2021), seção 3.1; Turan e Jäschke (2021), p. 2; Fernandes Jr. et al. (2024), p. 1 |
| 2 | **Usar as 9 estatísticas de Marins et al. (2021) por sensor**: média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana, 1º e 3º quartis. Com 3 sensores, são **27 features por janela** | Marins et al. (2021), seção 3.1 (as 9 estatísticas, no próprio 3W, a 1 Hz); Turan e Jäschke (2021), p. 2 (os quatro primeiros momentos por janela) |
| 3 | **Baseline dummy** antes de qualquer modelo, como piso de comparação | Pedregosa et al. (2011), p. 2 (biblioteca); uso do dummy no 3W pelo mesmo grupo de pesquisa: Rolim (2024), p. 40 |
| 4 | **XGBoost** como modelo de árvores sobre a tabela de features | Chen e Guestrin (2016), p. 1 e 2; Grinsztajn et al. (2022), p. 1 (árvores seguem estado da arte em dados tabulares de porte médio) |
| 5 | **Sem normalização no XGBoost** (árvores não dependem da escala das entradas) | Hastie et al. (2009), seção 10.7, Tabela 10.1, p. 351 |
| 6 | **Peso maior para a classe minoritária** (`scale_pos_weight` = negativos / positivos), em vez de descartar dados | Johnson e Khoshgoftaar (2019), p. 1 (aprendizagem sensível ao custo) |
| 7 | **Métricas:** precisão, recall e **F1 como principal**, mais **PR-AUC** e matriz de confusão | Vargas et al. (2019), seção 4.1, Regra 4; Sokolova e Lapalme (2009), seção 1; Saito e Rehmsmeier (2015), p. 1 |
| 8 | **Várias sementes**, reportando média e desvio-padrão | Vargas et al. (2019), seção 4.1, Regra 4 |
| 9 | **Avaliação só em instâncias reais e split por instância** (já feito na Fase 3) | Kapoor e Narayanan (2023), L3.2 |
| 10 | **LSTM** sobre a sequência da janela, entrada 3D [amostras, passos de tempo, variáveis] | Hochreiter e Schmidhuber (1997), p. 1 (dependências de mais de 1000 passos); Greff et al. (2017), p. 1 (LSTM padrão); Karim et al. (2018), p. 1; Bayazitova et al. (2024), p. 13 (formato 3D no 3W) |
| 11 | **Normalização da LSTM ajustada só no treino** | Kapoor e Narayanan (2023), L1.2; Rolim (2024), p. 43 |
| 12 | **Ablação do tamanho da janela** (15, 30, 60 min) depois do baseline | Turan e Jäschke (2021), p. 2 e 4 |

## O que mudou em relação ao plano anterior
O plano antigo previa 15 features (média, desvio-padrão, mínimo, máximo e amplitude × 3 sensores), sem referência que fixasse esse conjunto. Passa a valer o conjunto de **Marins et al. (2021)**, aplicado ao próprio 3W e publicado em periódico. Ele já contém média, desvio-padrão, mínimo e máximo; a amplitude é a diferença entre máximo e mínimo, que o artigo descreve como a faixa (*range*) da janela.

## Próximo passo imediato
No `notebooks/04_baseline.ipynb`: (1) função que calcula as 9 estatísticas por sensor em cada janela (27 colunas); (2) dummy; (3) XGBoost; (4) F1, precisão, recall e PR-AUC na validação real.
