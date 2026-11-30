---
tags: [tcc, metodologia, resultados, fase1]
---

# Fase 1 — Análise Exploratória e Caracterização de Amostra

> **Data:** 03–04/07/2026 · **Status:** concluída · **Entrega para:** Cap. 3 (seleção de amostras) e principalmente **Cap. 4 (Caracterização/Resultados)**.

## 1. Objetivo
Compreender o comportamento dos dados (classes 0 e 3) **antes** de qualquer limpeza, caracterizar a assinatura física do slugging, avaliar a qualidade dos sensores e **selecionar os poços-chave** do estudo. Regra: apenas observar e documentar.

## 2. Ferramentas e artefatos
- `src/eda_utils.py` (carregamento, inventário), `src/gerar_eda.py`, `src/gerar_relatorio.py`.
- Notebook `notebooks/01_exploracao.ipynb`.
- **Relatório de caracterização:** `00_GUIAS_DO_TCC/2_discussoes_e_resultados.html` (Partes 1–3, 21 figuras + tabelas).
- Tabelas: `results/eda/inventario_instancias.csv`, `caracterizacao_instancias.csv`, `qualidade_por_variavel.csv`.

## 3. O que foi feito (análises)
1. **Inventário:** contagem por classe/origem, nº de poços, duração das instâncias.
2. **Qualidade:** % de NaN e de valores congelados por variável (nas 29 colunas).
3. **Assinatura do slugging:** desvio-padrão (variabilidade), amplitude pico-a-pico, distribuição de valores.
4. **Ritmo (análise espectral):** período dominante via **FFT**; **autocorrelação**; densidade espectral (espectro).
5. **Propagação:** defasagem entre sensores por correlação cruzada.
6. **Correlação entre sensores** (calculada por instância e promediada).
7. **Real × Simulado:** período e amplitude por origem.
8. **Seleção de variáveis:** regra do benchmark (descartar se NaN > 10% ou coef. de variação < 1%).

## 4. Resultados / achados (→ Cap. 4)
### 4.1 Composição da amostra
- **Classe 0 (Normal):** 594 instâncias reais, **9 poços distintos**, duração mediana ~6 h.
- **Classe 3 (Slugging):** 106 instâncias = **32 reais** (poços WELL-00001 e WELL-00014) + **74 simuladas** (OLGA), duração ~6 h (real) e ~16 h (simulada).
- **Desbalanceamento (nível de janela):** ao janelar (look-back 15 min, passo 30 s), ~387 mil janelas normais × ~162 mil de slugging → razão **~2,4 : 1** (desbalanceamento **leve**).

### 4.2 Assinatura física
- **Variabilidade:** o desvio-padrão das pressões P-TPT e P-MON-CKP é **~1 ordem de grandeza maior** no slugging que no normal.
- **Amplitude:** o "tranco" de pressão (pico-a-pico) é **~10–100× maior** no slugging.
- **Ritmo:** período dominante mediano **~41 min** (real ~45 min, simulado ~40 min); confirmado pela **autocorrelação** (1º pico ~38 min) e pelo **espectro** (pico nítido do slugging, ausente no normal).
- **Correlação (por instância):** no slugging **P-PDG ↔ P-TPT ≈ 0,95** (fundo e leito oscilam juntos), fraca no normal → coerência física do acoplamento de pressão.
- **Propagação:** defasagem de magnitude ~200 s entre P-PDG (fundo) e P-MON-CKP (superfície) — coerente com a onda de pressão viajando pelo poço.

### 4.3 Qualidade dos dados
- **NaN (classe 0):** P-MON-CKP ~45%, T-JUS-CKP ~49%, P-PDG ~23%; classe 3 quase sem NaN.
- **Congelamento:** **P-PDG congelado (=0) em ~92% das gravações normais reais** — medidor de fundo desligado (troca exige puxar a coluna de produção). *(Comparável ao reportado por Rolim/Daniel: ~29% faltantes / ~10% congelados nas variáveis-padrão do Vargas.)*

## 5. Métodos utilizados e referências (→ revisão bibliográfica)
- **Janelamento deslizante / caracterização temporal:** Vargas (2019) define janelas de referência (~5 h para slugging); Han, Kamber & Pei (2011) — mineração de séries temporais.
- **Análise espectral (FFT/autocorrelação):** ferramenta padrão para identificar periodicidade; o slugging é fenômeno periódico (Meglio et al., 2012; Theyab, 2018).
- **Seleção de sinais/variáveis:** Xu et al. (2023) — critérios de seleção de sinais para identificação de padrões; regra de descarte adaptada de Rolim/Daniel (2024).
- **Gradientes de pressão (motivação):** critério de Bøe (1981, via Nair & Sarica, 2018) — o slugging depende do balanço entre a pressão hidrostática na base do riser e a compressão do gás → fundamenta usar `P-PDG − P-TPT` como atributo.
- **Feature engineering avançada (menção/alternativa):** Casolo (2022) — Análise Topológica de Dados sobre sinais de pressão.

## 6. Decisões metodológicas fechadas
- **Poço-foco:** **WELL-00014** (rico em slugging). **Poço-controle:** **WELL-00001** (tem operação normal *e* 1 evento de slugging → contraste dentro do mesmo poço).
- **Desenho do prognóstico:** o rótulo transiente **103 não existe** nesta amostra → o alvo é definido **entre instâncias** (normais × slugging), não pela transição intra-arquivo.
- **Look-back:** escala de **minutos a horas** (não segundos), coerente com o período ~41 min.
- **Variáveis-núcleo confiáveis:** P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP. **P-PDG** só onde vivo.

## 7. Limitações identificadas (→ Cap. 4 Discussão / Cap. 5)
- **~97% do slugging real vem de um único poço (WELL-00014)** → limitação de **validade externa**; a generalização é tratada como **persona/característica** (Fase 8), não como prova estatística entre muitos poços. Restrição intrínseca do 3W (mesmo a versão 2.0.0, 2025, mantém 32 instâncias reais de slugging).
- **Confound real × simulado:** normal é 100% real, slugging é ~70% simulado → algumas separações (amplitude, "sensor vivo") podem refletir procedência, não física. Mitigação: validar no WELL-00001 (intra-poço) e coerência via SHAP.

## 8. Nota de rigor (auditoria das figuras)
Auditoria dos 21 gráficos corrigiu 4: espectro (zoom na faixa física), detector (escala log), propagação (magnitude do lag + ressalva de ambiguidade em sinal periódico) e correlação (por instância, não concatenando poços). *(Lições registradas em [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md) e no banco de erros.)*

## Relacionados
[Fase 0 - Preparação](fase-0-preparacao.md) · [Fase 2 - Limpeza](fase-2-limpeza.md) · [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) · [severe_slugging](../skills-pt/tcc-slugging/references/severe_slugging.md) · [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) · [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md) · [00 - Dossie Metodologico (indice)](00-indice.md)

> ⚠️ **CORREÇÃO (30/11/2026):** o período de cerca de 41 min citado nesta nota era a **harmônica** do ciclo real. A FFT usada tinha teto de 60 min e não enxergava o ciclo de cerca de 85 min do WELL-00014. Pela autocorrelação e pelos picos no tempo, o período real do WELL-00014 é de cerca de 80 a 89 min, e o do simulado, de cerca de 48 a 53 min. Por isso, a justificativa "30 min cobrem cerca de 2/3 do ciclo" não vale mais: a janela vira fator do DOE. Ver `fase-4-marco-mudanca-de-rota.md`, seção 8.1.
