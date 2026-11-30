---
name: tcc-repo-and-skills
description: "GitHub repo = single source of truth for Caio's Severe Slugging TCC (Obsidian retired 2026-11-28); key paths and skill convention"
metadata:
  node_type: memory
  type: project
  originSessionId: fc351289-3106-4221-9644-f63ed759e6f4
  modified: 2026-11-28T16:03:08.015Z
---

Caio's undergraduate thesis (TCC): "Severe Slugging Prognosis in Offshore Oil Wells" (UNESP, PRH-ANP/MCT 34, apoio FAPESP), LSTM + XGBoost + SHAP on Petrobras's 3W dataset (classes 0 and 3 only), sliding window for prognosis.

**The repo is the single source of truth (Caio's decision, 2026-11-28).** The Obsidian vault `Obsidian_TCC` was retired: all of it was migrated into the repo and the vault was sent to the Recycle Bin. Never write TCC notes to Obsidian again.

**GitHub repo:** https://github.com/CaioMoraes-enginer/severe-slugging-prognosis (**PUBLIC**, branch `master`). Local: `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial\Projeto\algoritmo`. Commits only as Caio, no Claude trailer (feedback-commits-caio-enginer). Because it is public: **never put Lomiens or other private material in it** (the errors mirror is filtered to TCC-only entries).

**Repo layout:**
- `00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md` (root): every methodology decision with value, why, reference and code location; update on every decision.
- `bibliografia/` (root): `referencias.bib` + `fichamentos/` + generator; PDFs stay local in `PRH bolsa\Bibliografias`.
- `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (from `src/gerar_cronograma.py`): "Onde estamos" panel, always complete ([feedback-cronograma-sempre-completo](feedback-cronograma-sempre-completo.md)).
- `docs/README.md` index · `docs/briefing-mestre.md` (Caio's anchor doc) · `docs/dossie-metodologico/` (phase notes 0–3 + `bibliografia-metodologia-fase-4.md`) · `docs/estado-do-projeto/` (mirror of these memory files, TCC-only) · `docs/skills-pt/` (Portuguese skills) · `docs/saga-de-theo.md` · `docs/mapa-do-conhecimento.md`.
- `.claude/skills/` (English skills Claude Code uses: tcc-slugging, tcc-caminhos, tcc-bibliografia, aprender-com-erros, saga-do-tcc). They load when the session runs in the repo folder (`Projeto\algoritmo`).
- Code `src/`, notebooks `notebooks/`, data `data/` (gitignored), 3W at `data/raw/3W/dataset/{0,3}`, windows at `data/processed/janelas_L1800_s60_3feat/`.

**Outside the repo:** LaTeX text `1_Pesquisa_Oficial\Texto_TCC\main.tex` (abntex2, `references.bib`), also on Latex UNESP (Overleaf CE, project TCC_Texto_Overleaf): **https://latex.unesp.br/project/6a8e35c1820a3bcf4ba460b8** (Caio's link, needs UNESP login; this is where the monograph text lives now). PDFs of articles in `PRH bolsa\Bibliografias`.

**Skill language convention:** `.claude/skills` = English working copy; `docs/skills-pt` = Portuguese (Caio edits it). Keep both in sync. Repo docs/code comments/cronograma are in Portuguese.

**Official identification:** Bolsista Caio Leandro de Moraes, Eng. Mecânica UNESP/FEG; orientador Prof. Dr. Daniel Julien Barros da Silva Sampaio; funders PRH-ANP/MCT nº 34 and FAPESP; official title "Prognóstico de Anomalias em Poços de Petróleo: Uma Abordagem Comparativa entre Deep Learning e Gradient Boosting".
