---
tags: [tcc, metodologia, resultados, fase2]
---

# Fase 2 — Limpeza dos dados

> **Data:** 04/07/2026 · **Status:** concluída (com **correção auditada em 17/07/2026**, ver §8) · **Entrega para:** Cap. 3 (Pré-processamento) e Cap. 4 (disponibilidade de variáveis).

## 1. Objetivo
Tratar os problemas de qualidade (dados faltantes e congelados) e definir o escopo de instâncias, produzindo um conjunto **limpo** pronto para o janelamento. **A normalização não ocorre aqui** — é feita *train-only* na Fase 3 para evitar vazamento.

## 2. Ferramentas e artefatos
- `src/limpeza.py` · Notebook `notebooks/02_limpeza.ipynb`.
- Saída: `data/interim/limpo/` (**199 parquets limpos**) + `results/eda/limpeza_sumario.csv`.

## 3. Rota executada (7 passos, com parâmetros)
1. **Escopo:** classes 0 e 3; poços **WELL-00014** (foco) + **WELL-00001** (controle) + **todas as simuladas**. Mantida a **separação por instância** (nunca concatenar poços) e **sem reamostragem** (1 Hz preservado).
2. **P-PDG = 0 → ausente:** o valor zero indica sensor de fundo desligado (dado inexistente), não pressão nula.
3. **Detecção de congelados:** sequências (*runs*) de valor idêntico **≥ 60 amostras (60 s)** marcadas como ausentes (`FROZEN_RUN = 60`).
4. **Tratamento de NaN:** interpolação **temporal** apenas para gaps curtos (**< 30 s**, `INTERP_LIMIT = 30`); gaps longos permanecem NaN (serão evitados no janelamento). **Congelados nunca são interpolados.**
5. **Disponibilidade por instância:** uma variável com **> 50% ausente** após a limpeza (`AVAIL_MAX_NA = 50`) é marcada como **indisponível naquela instância** (não se interpola variável majoritariamente ausente).
6. **Sem normalização** (adiada para a Fase 3, ajustada só no treino).
7. **Saída:** parquet limpo por instância, com colunas + `poco_id`, `origem` (REAL/SIMULADO) e `class`.

## 4. Resultados / números (→ Cap. 4)
**Escopo realizado (199 instâncias):** classe 0 REAL = 93 (WELL-00001); classe 3 REAL = 32 (WELL-00014 + WELL-00001); classe 3 SIMULADO = 74.

**Disponibilidade das variáveis após a limpeza (% de instâncias em que ficaram usáveis):**

| Variável | Disponível | Leitura |
|----------|:---:|---|
| P-MON-CKP | 100% | núcleo confiável |
| T-JUS-CKP | 100% | núcleo confiável |
| P-TPT | 97% | núcleo confiável |
| T-TPT | 87% | núcleo confiável |
| **P-PDG** | **53%** | usar só onde vivo (WELL-00014/simuladas) |
| **ABER-CKP** | **16%** | **choke raramente registrada no 3W** |

## 5. Justificativa metodológica (→ revisão bibliográfica)
- **Dados faltantes e congelados são característicos do 3W real:** Vargas (2019) descreve NaN e valores congelados; Rolim/Daniel (2024) quantifica (~29,45% faltantes / ~9,80% congelados) e descarta variáveis com desvio < 1% ou faltantes > 10% — **regra adotada aqui** (adaptada por instância).
- **Tratamento de valores ausentes/pré-processamento:** Han, Kamber & Pei (2011); Tariq et al. (2021) sobre a etapa de preparação de dados.
- **Não interpolar sensor congelado:** o valor "existe" mas é falso; interpolá-lo preservaria o defeito (boa prática de qualidade de dados).
- **Normalização adiada (anti-vazamento):** o scaler deve ser ajustado apenas no treino (ver [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md)); por isso a normalização fica na Fase 3.

## 6. Achado relevante (→ Cap. 4 Discussão / Fase 8)
🚩 **`ABER-CKP` (abertura da choke) está disponível em apenas ~16% das instâncias.** Como a choke é a alavanca de mitigação central na literatura (Chen 2025; Pedersen 2017), esperava-se usá-la como atributo da persona — mas ela é **rara no 3W**. Consequência: a persona **não pode depender** dessa variável; a discussão de mitigação fica reforçada como **trabalho futuro** (bancada), não como parte modelável aqui.

## 7. Limitações
- Escopo restrito a WELL-00014 + WELL-00001 + simuladas (coerente com a direção de estudo profundo de 1 poço) — o conjunto de *Normal* real vem de um único poço (WELL-00001, 93 instâncias).

## 8. Correção auditada da interpolação (17/07/2026)

Numa auditoria da Fase 2 (antes de iniciar o janelamento), verificando **no dado** e não no texto, encontramos **um desvio** entre o código e a regra documentada:

- **O que estava errado:** o passo 4 usava `Series.interpolate(method="time", limit=30, limit_area="inside")`. O parâmetro `limit=n` do pandas preenche os **primeiros n pontos de QUALQUER buraco** — inclusive gaps longos e trechos **congelados** (que acabaram de virar NaN). Resultado: os primeiros **~30 s** de cada gap longo / run congelado eram **fabricados** (rampa temporal), violando duas regras do próprio dossiê: *"gaps longos permanecem NaN"* e *"congelados nunca são interpolados"*.
- **Magnitude (medida nas 199 instâncias):** **39.150 pontos fabricados = 0,094%** de 41,7 M pontos-variável. Concentração: P-TPT classe 0 (21.210), T-TPT classe 0 (8.490), P-MON-CKP simuladas (5.670; uma série até 4,76%). Sem assinatura falsa de slugging e sem vazamento real×simulado — desvio pequeno, mas contradizia o texto que vai para o Cap. 3.
- **Correção:** nova função `interp_short_gaps()` em `src/limpeza.py` — interpola tudo `inside` e **restaura NaN onde o run de NaN original > 30 s**, preenchendo **apenas gaps cujo comprimento total ≤ 30 s**. Congelados e gaps longos ficam inteiramente NaN.
- **Verificação:** re-rodada a limpeza (199 parquets) e conferido ponto a ponto contra a regra correta → **199/199 instâncias com padrão de NaN exato, 0 pontos fabricados**. **Disponibilidade das variáveis inalterada** (P-MON-CKP/T-JUS-CKP 100%, P-TPT 97%, T-TPT 87%, P-PDG 53%, ABER-CKP 16%) — nenhuma variável mudou de status.
- **Registrado no banco de erros** ([feedback-erros-a-evitar](../estado-do-projeto/feedback-erros-a-evitar.md), erro #15) e no [tcc-progress-log](../estado-do-projeto/tcc-progress-log.md).

> **Alerta metodológico correlato (não é bug, é propriedade do dado — para a Fase 3):** a **disponibilidade da variável é correlacionada com a classe** (P-PDG 0%×99%; ABER-CKP 0%×29%; T-TPT 72%×100% entre classe 0 e 3). A própria *presença* da variável já denuncia a classe → mesma armadilha de proveniência do P-PDG. Núcleo seguro (disponível nas duas classes): **P-MON-CKP, T-JUS-CKP, P-TPT**; **T-TPT com cautela**; **P-PDG e ABER-CKP não usar como atributo cru**.

## Relacionados
[Fase 1 - EDA e Caracterização](fase-1-eda-e-caracterizacao.md) · [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) · [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md) · [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) · [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md) · [00 - Dossie Metodologico (indice)](00-indice.md)
