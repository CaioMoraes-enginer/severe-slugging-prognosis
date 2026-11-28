---
tags: [tcc, metodologia, fase0]
---

# Fase 0 — Preparação do ambiente

> **Data:** 03/07/2026 · **Status:** concluída · **Entrega para:** Cap. 3 (Metodologia — "Materiais e Ferramentas").

## 1. Objetivo
Estabelecer um ambiente de trabalho **reprodutível** e obter o conjunto de dados **antes** de qualquer manipulação, garantindo que todo resultado posterior possa ser reproduzido.

## 2. O que foi feito (passo a passo)
1. **Estrutura de diretórios** padrão de projeto de ciência de dados:
   `data/{raw,interim,processed}`, `notebooks/`, `src/`, `models/`, `results/`, `docs/`.
2. **Ambiente virtual** Python isolado (`venv`, **Python 3.13.4**).
3. **Dependências iniciais** instaladas e **versões travadas** em `requirements.txt`:
   pandas, numpy, pyarrow, scikit-learn, matplotlib, seaborn, jupyter.
   *(TensorFlow/Keras e XGBoost adiados para as fases de modelagem — Fases 4/5.)*
4. **Controle de versão:** repositório Git inicializado, `.gitignore` bloqueando dados brutos, modelos e binários; repositório **privado** no GitHub.
5. **Obtenção dos dados:** clonagem do **3W dataset** (Petrobras) em `data/raw/3W/` via *shallow clone* (`git clone --depth 1`) — traz a versão mais recente sem o histórico, mais leve.

## 3. Justificativa metodológica (→ revisão bibliográfica)
- **Reprodutibilidade / travar versões:** Rolim/Daniel (2024) documentou que **atualizações do scikit-learn alteram os resultados** no mesmo dataset; Tariq et al. (2021) lista a reprodutibilidade e a dependência de dados como limitações centrais de ML. → justifica `requirements.txt` travado e ambiente isolado.
- **Uso do 3W:** Vargas et al. (2019) — primeira base pública e realista de eventos indesejáveis em poços; padrão da área (também usada por Rolim 2024, Fernandes Junior 2022, Silva 2024).
- **Escopo do dataset:** apenas **classe 0 (Operação Normal)** e **classe 3 (Intermitência Severa)** — recorte do objeto de estudo.

## 4. Resultados / números (→ Cap. 4)
- Ambiente reprodutível operacional (venv + requirements travado + Git).
- Inventário inicial do 3W (classes de interesse): **classe 0 = 594 instâncias**; **classe 3 = 106 instâncias**.
- Confirmação da versão: **3W 2.0.0** (27 variáveis + `class`/`state`, formato Parquet, `T-JUS-CKGL` descontinuado).

## 5. Decisões, ressalvas e limitações
- TF/XGBoost fora do ambiente inicial → instalar só quando necessário (mantém o ambiente enxuto e o `requirements` desta fase leve).
- Dados brutos **não versionados** (grandes e reproduzíveis via clone oficial) — anti-poluição do repositório.

## 6. Artefatos gerados
- `requirements.txt`, `.gitignore`, `README.md`, `docs/METODOLOGIA.md`.
- Repositório: `severe-slugging-prognosis` (privado).

## Relacionados
[Fase 1 - EDA e Caracterização](fase-1-eda-e-caracterizacao.md) · [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) · [metodologia_fases](../skills-pt/tcc-slugging/references/metodologia_fases.md) · [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md) · [00 - Dossie Metodologico (indice)](00-indice.md)
