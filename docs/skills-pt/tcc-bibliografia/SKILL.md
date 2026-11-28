---
name: tcc-bibliografia
description: Conhecimento consolidado das bibliografias-base do TCC de Severe Slugging (Caio Moraes). Use SEMPRE que precisar citar, comparar com a literatura, justificar uma decisão metodológica, definir baselines de F1, ou entender o estado da arte do 3W. As bases são Tariq et al. (2021) e o TCC do Ian/Prof. Daniel (2024); complementadas por Vargas (2019) e Silva et al. (2024). Ative ao mencionar: baseline, benchmark 3W, F1 de referência, Isolation Forest, One Class SVM, LOF, tsfresh, janela de 180 observações, estado da arte, "quem já fez isso", comparação de resultados, ou ao escrever a Revisão da Literatura (Cap. 2) e a Discussão (Cap. 4). Complementa [tcc-slugging](../tcc-slugging/SKILL.md) (metodologia) e tcc-bibliografia-detalhes em references/.
---

# TCC Bibliografia — o que cada base nos dá

Pasta física dos PDFs: `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\Bibliografias`
(Tariq.pdf, TCC_professor_Daniel.pdf, "A realistic and public dataset..." = Vargas, "DETECTION OF UNEXPECTED EVENTS..." = Silva et al.)

## As 4 obras e o papel de cada uma

### 1. Ian/Prof. Daniel (Rolim, 2024) — BASE metodológica e de baselines
TCC "Detecção de anomalias em poços produtores de petróleo" (UNESP/PRH-34, orientador Prof. Daniel Sampaio). Mesmo dataset, mesmo programa. **É o espelho mais próximo do nosso trabalho.**
- **Abordagem:** detecção **não supervisionada** (Isolation Forest, One Class SVM 4 kernels, Dummy). Segue o benchmark do Vargas.
- **Metodologia:** janela deslizante de **180 observações** (até 15 amostras/instância); período **normal** dividido 60% treino / 40% validação; períodos **anômalos (transiente + estável) só na validação**; nº de rodadas = nº de instâncias; features via **tsfresh** (mediana, média, desvio, variância, máx, mín); descarta variáveis com desvio < 1% ou faltantes > 10%; normaliza por média/desvio do treino.
- **Baselines de F1 (versão atual do 3W):** Isolation Forest **0,697** (com HP) / 0,574 (sem); One Class SVM-RBF **0,546**; Dummy **0,500**. Comparativo: Vargas IF 0,727; Junior IF 0,701.
- **⚠️ Confirmação crítica:** ele **descarta as anomalias 3 e 4** porque "só possuem período estável de anomalia" (sem período normal ≥ 1200 obs). **Isso valida nosso achado:** o slugging (classe 3) não tem transição normal→anomalia dentro do arquivo, então o benchmark padrão o exclui — e é exatamente por isso que nosso **prognóstico** precisa de um desenho próprio.
- **Reprodutibilidade:** documenta que atualizações do scikit-learn e mudanças de versão do 3W alteram os resultados → travar versões e sempre reportar versão do dataset.

### 2. Tariq et al. (2021) — BASE de fundamentação de ML em O&G
Revisão sistemática "A systematic review of data science and ML applications to the oil and gas industry" (J. Petroleum Expl. Prod. Tech., v.11).
- **Serve para:** justificar a abordagem *data-driven*, fundamentar o Cap. 2 (ML aplicado a petróleo), e citar limitações/boas práticas.
- **Taxonomia:** supervisionado / não supervisionado / por reforço; aplicações em exploração, reservatório, perfuração, produção, estimulação.
- **Limitações de ML (citáveis):** overfitting, "coincidência", overtraining, falta de interpretabilidade, viés, e **baixa generalização entre campos** (modelo treinado num campo perde confiabilidade em outro → reforça nosso split por poço).
- **Soluções citadas:** early stopping, razão dados/pesos (ρ), single-shot learning, interpretabilidade (LIME/GAM → paralelo ao nosso SHAP), e **modelos híbridos física+dados (digital twin)**.

### 3. Vargas (2019) — a fonte primária do 3W
Paper "A realistic and public dataset..." (JPSE v.181) + tese de doutorado ("Base de dados e benchmarks para **prognóstico** de anomalias"). Note: a tese já fala em **prognóstico**.
- Define o dataset, sensores, origens (real/simulada/desenhada), rótulos (0 normal, 10x transiente, x estável) e as **janelas temporais de referência** por anomalia (slugging ≈ 5 h).
- Define o **protocolo de benchmark** que Ian e Junior seguem.

### 4. Silva et al. (2024) — teto de detecção recente
"Detection of unexpected events in oil wells using ML with Local Outlier Factor" (Braz. J. Petroleum and Gas, v.18 n.4). Usa **3W 2.0**, todas as 9 anomalias, **F1 médio 0,9511** com LOF (densidade).
- **Cuidado ao comparar:** é detecção (não prognóstico), todas as classes, versão 2.0, F1 médio entre anomalias → **não é comparável diretamente** com nosso F1 de slugging. Serve como contexto de "estado da arte" e como alerta: F1 alto agregado pode esconder desempenho ruim numa classe específica.

## Tabela de baselines para comparar (Cap. 4)

| Trabalho | Método | Tarefa | F1 (referência) |
|----------|--------|--------|-----------------|
| Vargas (2019) | Isolation Forest | detecção (benchmark) | 0,727 |
| Fernandes Junior (2022) | Isolation Forest | detecção | 0,701 |
| Rolim/Daniel (2024) | Isolation Forest | detecção | 0,697 |
| Rolim/Daniel (2024) | One Class SVM-RBF | detecção | 0,546 |
| — | Dummy | referência | 0,500 |
| Silva et al. (2024) | LOF | detecção (9 anomalias, 3W 2.0) | 0,951 (média) |
| **Bayazitova et al. (2024)** | **LSTM/GRU + Alg. Genético** | detecção (3W, 21 poços) | **0,97 (2 GRU)** |

> **+9 papers de slugging (jul/2026)** sintetizados em [metodos_slugging_literatura](../tcc-slugging/references/metodos_slugging_literatura.md) — o que funciona (LSTM/GRU, GTM, seleção de sinais, TDA), o que não (controle robusto, model-based), física da persona (critério de Bøe) e mitigação (choking/gas lift = trabalho futuro).

**Nosso alvo:** como fazemos **prognóstico supervisionado** de slugging (LSTM/XGBoost), o F1 não é diretamente comparável — mas devemos **reportar o F1 e o lead time** e discutir por que a tarefa difere. Superar o Dummy (0,50) e mostrar lead time útil já é resultado válido.

## Como usar
- **Ao escrever afirmação técnica** → ancore numa dessas obras (ver `references/` para citações ABNT completas em [bibliografia](../tcc-slugging/references/bibliografia.md)).
- **Ao decidir metodologia** → confira se a literatura já resolveu (ex.: janela, features, split).
- **Ao comparar resultados** → sempre reportar versão do 3W + versão das bibliotecas (lição do Ian/Daniel).
