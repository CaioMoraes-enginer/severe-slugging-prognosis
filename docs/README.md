# Documentação do TCC

Este repositório é a **fonte única** de tudo do TCC *Prognóstico de Severe Slugging em Poços de Petróleo Offshore* (Caio Leandro de Moraes, UNESP/FEG, orientador Prof. Dr. Daniel Julien Barros da Silva Sampaio, apoio PRH-ANP/MCT nº 34 e FAPESP). Desde 28/11/2026 não há mais cofre do Obsidian: o que estava lá foi trazido para cá.

## Por onde começar
1. **Onde estamos e o que vem agora:** [`../00_GUIAS_DO_TCC/1_onde_estamos_progresso.html`](../00_GUIAS_DO_TCC/1_onde_estamos_progresso.html) (painel "Onde estamos", gerado por `src/gerar_cronograma.py`).
2. **Documento-âncora:** [briefing-mestre.md](briefing-mestre.md).
3. **Por que cada decisão foi tomada (resumo de tudo):** [`../00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md`](../00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md). Detalhe por fase: [dossie-metodologico/00-indice.md](dossie-metodologico/00-indice.md).

4. **Texto da monografia (LaTeX, abntex2):** Overleaf do Latex UNESP, https://latex.unesp.br/project/6a8e35c1820a3bcf4ba460b8 (precisa do login da UNESP).

## Conteúdo
| Pasta / arquivo | O que tem |
|---|---|
| [dossie-metodologico/](dossie-metodologico/) | Raciocínio de cada fase (0 preparação, 1 EDA, 2 limpeza, 3 janelamento, 4 plano e 🚩 marco da mudança de rota) e a [bibliografia da metodologia](dossie-metodologico/bibliografia-metodologia-fase-4.md), só com artigos revisados por pares e livros |
| [../bibliografia/](../bibliografia/) | BibTeX e um fichamento por referência (citação ABNT, DOI, PDF local, o que sustenta e a página) |
| [explicacoes/](explicacoes/) | Explicações didáticas em HTML, como [as 9 estatísticas por janela](explicacoes/fase4-as-9-estatisticas.html) (matemática, fluxo e exemplo com dados reais) |
| [estado-do-projeto/](estado-do-projeto/) | Espelho da memória de trabalho: [log de progresso](estado-do-projeto/tcc-progress-log.md), regras combinadas e [erros a evitar](estado-do-projeto/feedback-erros-a-evitar.md) |
| [METODOLOGIA.md](METODOLOGIA.md) | Visão geral da metodologia |
| [skills-pt/](skills-pt/) | Skills em português (contexto do projeto, caminhos, bibliografia, aprender com erros, saga); a cópia em inglês usada pelo Claude Code fica em [`../.claude/skills/`](../.claude/skills/) |
| [saga-de-theo.md](saga-de-theo.md) | O TCC contado como a jornada de um personagem |
| [mapa-do-conhecimento.md](mapa-do-conhecimento.md) | Mapa das notas e de como se ligam |

## Regras de manutenção
- Toda sessão de trabalho termina com o painel "Onde estamos" completo, o log de progresso atualizado e commit/push.
- Decisão nova de metodologia vai para o dossiê da fase correspondente, com o porquê e a referência.
- O repositório é público: nada de material privado ou de outros projetos aqui.
