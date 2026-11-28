---
tags: [moc, hub, tcc]
---

# 🗺️ MOC — Mapa do Conhecimento do TCC

Hub central que conecta **todas** as notas do projeto (skills, referências, memória e documentos-âncora). É o ponto de partida da rede — a partir daqui você (e o grafo) chega em qualquer lugar.

> Por que este mapa existe: o grafo do Obsidian só liga notas por `wikilinks`. Referências por caminho (`references/x.md`) **não** criam sinapse. Este MOC + os rodapés "Relacionados" de cada nota garantem uma rede totalmente conectada.

## 🎯 Âncoras do projeto
- [00 - Briefing Mestre.md](briefing-mestre.md) — documento âncora (identidade, decisões, direção)
- Plano de Arrancada - Mês 1 — roteiro tático inicial
- [A Saga de Théo](saga-de-theo.md) — 🌊 **overview lúdico** do TCC como história (um capítulo por fase)

## 🧩 Skills (o cérebro operacional)
- [tcc-slugging](skills-pt/tcc-slugging/SKILL.md) — **hub** (contexto, metodologia, princípios)
- [tcc-caminhos](skills-pt/tcc-caminhos/SKILL.md) — mapa de caminhos + regra de leitura
- [tcc-bibliografia](skills-pt/tcc-bibliografia/SKILL.md) — conhecimento das bibliografias + baselines
- [aprender-com-erros](skills-pt/aprender-com-erros/SKILL.md) — protocolo de aprender com os erros
- [saga-do-tcc](skills-pt/saga-do-tcc/SKILL.md) — mantém a [A Saga de Théo](saga-de-theo.md) em dia (ritual de fechamento)

## 📚 Referências (dentro da skill tcc-slugging)
- [dataset_3w](skills-pt/tcc-slugging/references/dataset_3w.md) — o 3W (variáveis, classes, rótulos)
- [severe_slugging](skills-pt/tcc-slugging/references/severe_slugging.md) — física do fenômeno
- [modelos_ml](skills-pt/tcc-slugging/references/modelos_ml.md) — LSTM e XGBoost
- [metodologia_fases](skills-pt/tcc-slugging/references/metodologia_fases.md) — roteiro das fases (passo a passo)
- [armadilhas_comuns](skills-pt/tcc-slugging/references/armadilhas_comuns.md) — o que evitar (vazamento, etc.)
- [escrita_academica](skills-pt/tcc-slugging/references/escrita_academica.md) — padrão ABNT/UNESP
- [bibliografia](skills-pt/tcc-slugging/references/bibliografia.md) — citações ABNT
- [metodos_slugging_literatura](skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) — 9 papers: o que funciona e o que não

## 🧠 Memória (acompanhamento vivo)
- MEMORY — índice
- [tcc-progress-log](estado-do-projeto/tcc-progress-log.md) — progresso fase a fase
- [tcc-repo-and-skills](estado-do-projeto/tcc-repo-and-skills.md) — repo, caminhos, convenções
- [feedback-log-phase-progress](estado-do-projeto/feedback-log-phase-progress.md) — ritual de atualização
- [feedback-erros-a-evitar](estado-do-projeto/feedback-erros-a-evitar.md) — banco de erros

## 📓 Dossiê metodológico (rascunho de Cap. 3 e 4)
- [00 - Dossie Metodologico (indice)](dossie-metodologico/00-indice.md) — como cada fase foi feita, com números e referências
- [Fase 0 - Preparação](dossie-metodologico/fase-0-preparacao.md) · [Fase 1 - EDA e Caracterização](dossie-metodologico/fase-1-eda-e-caracterizacao.md) · [Fase 2 - Limpeza](dossie-metodologico/fase-2-limpeza.md) · [Fase 3 - Janelamento (decisoes de projeto)](dossie-metodologico/fase-3-janelamento.md)

## 🕸️ Como a rede se conecta
- **Skills** = pastas com `SKILL.md` → linkadas por caminho: `nome`.
- **Referências e memória** = basenames únicos → `[dataset_3w](skills-pt/tcc-slugging/references/dataset_3w.md)`, `[tcc-progress-log](estado-do-projeto/tcc-progress-log.md)`, etc.
- **Cada nota** tem um rodapé **"Relacionados"** com wikilinks para as vizinhas → forma a teia.
