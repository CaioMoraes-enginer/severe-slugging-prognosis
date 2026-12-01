---
tags: [tcc, metodologia, resultados, dossie]
---

# 📓 Dossiê Metodológico — como cada fase foi feita

Registro **detalhado e datado** de como as fases foram executadas, pensado para alimentar diretamente:
- **Capítulo 3 (Metodologia)** — o "como" e o "por quê" de cada decisão.
- **Capítulo 4 (Resultados)** — os números e figuras já prontos.
- **Revisão Bibliográfica (Cap. 2)** — cada método usado aponta a referência que o justifica.

> Este dossiê é o **rascunho técnico**. Ao escrever a monografia, siga o padrão ABNT de [escrita_academica](../skills-pt/tcc-slugging/references/escrita_academica.md) e cite via [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md).

## Fases documentadas
- [Fase 0 - Preparação](fase-0-preparacao.md) — ambiente reprodutível, dados, versionamento
- [Fase 1 - EDA e Caracterização](fase-1-eda-e-caracterizacao.md) — exploração, qualidade, assinatura do slugging, decisões
- [Fase 2 - Limpeza](fase-2-limpeza.md) — tratamento de qualidade, escopo, disponibilidade de variáveis
- [Fase 3 - Janelamento (decisoes de projeto)](fase-3-janelamento.md) — look-back, **seleção das variáveis (triagem das 29 colunas)**, rótulo, anti-vazamento *(decisões travadas; resultados após execução)*
- [Bibliografia da Metodologia - Fase 4](bibliografia-metodologia-fase-4.md) — fontes de acesso aberto para cada etapa (features por janela, XGBoost, LSTM, dummy, F1/PR-AUC, desbalanceamento, anti-vazamento), com página e status de verificação
- [Fase 4 - Baseline (plano fundamentado)](fase-4-baseline-plano.md): cada decisão do dummy, XGBoost e LSTM com a referência e a página
- [Planejamento de experimentos (DOE): opções](plano-doe-opcoes.md): como justificar os parâmetros nossos com experimento planejado (DOE clássico × ajuste em ML × meio-termo)

*(Fase 3 em diante: resultados numéricos a documentar conforme executarmos.)*

## Mapa rápido: o que vai em cada capítulo
| Conteúdo | Vai para |
|----------|----------|
| Estrutura do projeto, ambiente, reprodutibilidade | Cap. 3 (Metodologia) |
| Descrição do 3W, variáveis, seleção de amostras | Cap. 3 + [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) |
| Pré-processamento (limpeza, janelamento) | Cap. 3 |
| Contagens, qualidade, período, amplitude, correlações | Cap. 4 (Resultados/Caracterização) |
| Limitações (1 poço, P-PDG morto, ABER-CKP raro) | Cap. 4 (Discussão) + Cap. 5 |
| Métodos LSTM/XGBoost/SHAP, baselines da literatura | Cap. 2 + [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) |

## Referências-chave por tema (para a revisão)
- **Dataset 3W / benchmark:** Vargas (2019); Rolim/Daniel (2024); Fernandes Junior (2022).
- **ML em O&G / boas práticas:** Tariq et al. (2021).
- **Detecção/prognóstico de slugging (data-driven):** Bayazitova (2024, LSTM/GRU); De Maman (2024, SOM/GTM); Xu (2023, seleção de sinais); Casolo (2022, TDA); Silva et al. (2024, LOF).
- **Física/mitigação do slugging:** Meglio (2012); Theyab (2018); Bøe (1981, via Nair/Sarica 2018); Pedersen (2017); Chen (2025); Alameedy.
Detalhes e "onde citar" em [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md) e [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md).

## Relacionados
[metodologia_fases](../skills-pt/tcc-slugging/references/metodologia_fases.md) · [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) · [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md) · [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md) · [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) · [MOC - Mapa do Conhecimento](../mapa-do-conhecimento.md)
- 🚩 [fase-4-marco-mudanca-de-rota.md](fase-4-marco-mudanca-de-rota.md): **MARCO de 30/11/2026**. O 3W só permite reconhecer o slugging em andamento; o TCC passa a ter duas camadas, detecção precoce (A) e prognóstico do próximo pico (B). Linha do tempo, evidências, opções, bibliografia e lembretes.
- [fase-4-plano-pos-tira-teima.md](fase-4-plano-pos-tira-teima.md): plano depois do tira-teima (30/11/2026): janela com método (10, 30, 45 e 90 min), desenho da camada B e poços normais extras no pipeline oficial; decisões pendentes do Caio.
