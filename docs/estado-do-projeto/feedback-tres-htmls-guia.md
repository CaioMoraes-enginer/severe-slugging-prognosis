---
name: feedback-tres-htmls-guia
description: The TCC has 3 HTML guides that must always be updated: progress panel, discussions/results report, and the text roadmap (roteiro)
metadata:
  type: feedback
---

Caio (2026-11-30) wants three HTML guides in the repo, always current:
1. **Progress panel** `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (`src/gerar_cronograma.py`): where we are, always complete ([feedback-cronograma-sempre-completo](feedback-cronograma-sempre-completo.md)).
2. **Discussions/results report** `00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`: every result, discussion, conclusion, change or continuation of route goes there as a new dated Part (incremental, never delete), **with the reference of each claim**. New parts live in `src/relatorio_partes.py` (Parte 4 = 17/07–30/11/2026), hooked into `src/gerar_relatorio.py`; to avoid rerunning the heavy pipeline, also patch the existing HTML (insert before the footer).
3. **Text roadmap** `00_GUIAS_DO_TCC/3_roteiro_do_texto.html` (`src/gerar_roteiro.py`): chapter → section → paragraph with the TOPIC and the citation keys (Overleaf `references.bib` keys) + status (escrito / a escrever / aguarda resultado) + notes on wrong citations. **Never write his paragraphs**: only topic + what to cite; he reads the reference and writes. Keep it in sync when methodology/results/text change. **It also says which FIGURE goes in each paragraph** (dict FIGURAS in gerar_roteiro.py, keyed by topic prefix). Figures live in `results/reports/figs/` with intuitive theme-prefixed names (dados_, qualidade_, assinatura_, ritmo_, origem_, sensores_, metodo_, ilustracao_, logo_), renamed 2026-11-30, index in `results/reports/figs/LEIA-ME.md` (old→new names). New figures must follow the same naming and be added to FIGURAS.

**Why:** he resumes the work by these pages, and every claim in the thesis must have a source he can cite.

**How to apply:** after any result or decision: add it to the report part (with reference), update the roteiro (topics/status), regenerate the cronograma, commit as Caio. Related: [feedback-metodologia-com-referencia](feedback-metodologia-com-referencia.md), [tcc-progress-log](tcc-progress-log.md).
