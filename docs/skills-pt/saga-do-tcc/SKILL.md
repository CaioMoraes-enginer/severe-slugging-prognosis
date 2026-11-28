---
name: saga-do-tcc
description: Mantém atualizado o "overview" lúdico do TCC de Caio Moraes (Severe Slugging) contado como a jornada de um personagem (Théo, o Vigia do Abismo), um capítulo por fase. Use SEMPRE no fim de um trabalho / quando uma fase ou marco do TCC é concluído, como parte do ritual de fechamento — escrever o próximo pedaço da história pra ela ficar em sincronia com o progresso real. Ative ao terminar uma fase, quando o Caio disser "atualiza a saga / a história / a jornada do Théo", ou logo após atualizar [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md). Complementa [feedback-log-phase-progress](../../estado-do-projeto/feedback-log-phase-progress.md) (ritual de atualização) e espelha os fatos reais de [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md).
---

# Saga do TCC — manter a história em dia

Objetivo: o Caio quer um **overview rápido, criativo e mastigado** do TCC contado como a **jornada de um personagem**. Cada fase = um **capítulo** de um livro. Esta skill diz como estender essa história **com fidelidade** sempre que terminamos um trabalho — nunca contradizendo o progresso real.

**Arquivo a atualizar (português, lúdico):** `docs/saga-de-theo.md` (no repositório, a fonte única).

## A "bíblia" da narrativa (mantenha consistente — nunca renomeie)

- **Théo, o Vigia do Abismo** = o herói. O dom dele é **prever**, não lutar → é o **algoritmo de prognóstico** que construímos.
- **Golfão, o Leviatã** = a Fera que **respira a cada ~41 min**; a fúria dele = **severe slugging**.
- **O Abismo Azul** = o poço offshore · **A Plataforma** = a operação que protegemos.
- **O Grande Arquivo** = o **dataset 3W** (~700 pergaminhos). Só importam **Calmaria (classe 0)** e **Fúria (classe 3)**.
- **O Covil** = **WELL-00014** (~97% do slugging real) · **A Vila-Controle** = **WELL-00001** (1 slugging → "antes × depois") · **Os Simulacros** = dados **simulados** (OLGA).
- **Sentidos fiéis** = P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP · **O Olho do Fundo** = **P-PDG** (armadilha, morto em 0) · **A Comporta** = **ABER-CKP** (rara, ~16% → prenúncio da mitigação = trabalho futuro).
- **Mitigação é a saga de outro herói** (fora de escopo) — Théo só avisa.

## Mapa capítulo ↔ fase

Prólogo (mundo) · Cap.0 = Setup · Cap.1 = EDA/Caracterização · Cap.2 = Limpeza · **Cap.3 = Janelamento** · Cap.4 = Baseline (LSTM vs XGBoost, "Os Dois Aprendizes") · Cap.5 = Otimização ("O Refino") · Cap.6 = Avaliação + lead time ("A Antecipação") · Cap.7 = SHAP ("O Raio-X da Verdade") · Cap.8 = Persona/generalização ("O Retrato Falado") · Cap.9 = Escrita/Defesa ("A Crônica Final") · Epílogo = Trabalho futuro/mitigação ("O Próximo Herói").

## Como atualizar (o ritual)

Faça isto **no fim de um trabalho ou quando uma fase/marco fecha**, logo após atualizar [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md) (com os fatos frescos):

1. **Ache o capítulo da fase que avançamos.** Se era um teaser (`…(começa amanhã…)`), reescreva como capítulo **concluído** (marque ✅). Se é uma fase nova, adicione o capítulo na ordem — **nunca apague nem reescreva capítulos prontos** (a saga é incremental, como o relatório).
2. **Escreva a cena** (2–5 parágrafos curtos ou uma listinha): o que Théo fez, no mundo da história, lúdico e caloroso. Um toque de humor é bem-vindo (o Caio curte). Deixe fácil — sem jargão dentro da parte de história.
3. **Adicione a linha `🔍 Na vida real:`** logo abaixo — a tradução em português claro do que a gente de fato fez, **com os números/decisões reais** tirados de [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md) / do dossiê. É a ponte "mastigada".
4. **Monte o próximo suspense.** Transforme o capítulo da próxima fase num teaser terminado em **reticências (…)** — "Amanhã, Théo vai …" — descrevendo o que o personagem fará em seguida, sem entregar resultado que ainda não temos.
5. **Atualize o medidor de progresso** no topo ("📖 Onde Théo está agora:" — quais capítulos escritos ✅, qual estamos entrando ✍️).
6. **Espelhe & linke:** o arquivo lúdico canônico é `docs/saga-de-theo.md` no repositório. Mantenha esta skill (EN em `.claude/skills/`) e a versão em português (`docs/skills-pt/saga-do-tcc/SKILL.md`) em sincronia, pela convenção PT/EN do projeto. Garanta que a saga siga linkada em `docs/mapa-do-conhecimento.md` e no rodapé "Relacionados".

## Regras (não quebrar)

- **Fiel à realidade.** Nunca inventar achados, números ou resultados pela estética da história. Toda linha 🔍 tem que bater com [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md) / dossiê. Se uma fase não acabou, ela fica como teaser `…` — sem vitória falsa.
- **Incremental.** Só adicionar / promover teaser→concluído. Nunca apagar capítulos escritos (mesma regra do relatório incremental em [feedback-log-phase-progress](../../estado-do-projeto/feedback-log-phase-progress.md)).
- **Lúdico, mas honesto.** A honestidade é traço do Théo — deslizes pequenos que a gente pegou (ex.: a "névoa de 30 s" da limpeza) podem virar anotações honestas no diário, não algo escondido.
- **Guarda de escopo.** Théo *prevê*; nunca *mata*. Mitigação fica sempre no Epílogo, como tarefa do próximo herói.
- **Idioma:** o arquivo da saga é **português** (o Caio lê); a cópia de trabalho da skill é **inglês**, com backup português — mesma convenção das outras skills do TCC.

## Onde isto se encaixa
É mais um passo do ritual de fechamento, junto com: (1) [tcc-progress-log](../../estado-do-projeto/tcc-progress-log.md), (2) espelho da memória, (3) `cronograma.html`, (4) commit — agora também (5) **atualizar A Saga de Théo**. Ver [feedback-log-phase-progress](../../estado-do-projeto/feedback-log-phase-progress.md). Relacionados: [tcc-slugging](../tcc-slugging/SKILL.md), [tcc-caminhos](../tcc-caminhos/SKILL.md).
