---
name: tcc-repo-and-skills
description: "GitHub repo, key paths, and language convention for Caio's Severe Slugging TCC"
metadata: 
  node_type: memory
  type: project
  originSessionId: fc351289-3106-4221-9644-f63ed759e6f4
  modified: 2026-08-26T00:43:57.164Z
---

Caio's undergraduate thesis (TCC): "Severe Slugging Prognosis in Offshore Oil Wells" (UNESP, PRH-ANP/MCT 34), using LSTM + XGBoost + SHAP on Petrobras's 3W dataset (classes 0 and 3 only), with sliding window for prognosis.

**GitHub repo:** https://github.com/CaioMoraes-enginer/severe-slugging-prognosis (PRIVATE, default branch `master`). GitHub account: `CaioMoraes-enginer`. The repo is the code project at `Projeto\algoritmo`.

**Key paths** (root `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial`):
- LaTeX text: `Texto_TCC\main.tex` — **also now hosted on Latex UNESP (Overleaf Community Edition) at `latex.unesp.br`, project "TCC_Texto_Overleaf"** (uploaded 2026-08 from a clean zip = the `Texto_TCC` sources minus build artifacts). Class **abntex2**; compiles with pdfLaTeX + bibtex (`\bibliography{references}`); local `pacoteBasico.sty`. The monograph writing (Phase 9) happens there; feed chapters from the methodology dossier (`TCC/dossie-metodologico/`).
- Code + 3W dataset: `Projeto\algoritmo` (venv, `data\raw\3W\dataset\{0,3}`) — was once named `tcc-slugging`
- Obsidian vault + skills: `Obsidian_TCC\TCC`

**Language convention (user rule):** Skills under `Obsidian_TCC\TCC\.claude\skills\` are the working copies Claude Code uses and must ALWAYS be in ENGLISH. The Portuguese versions (edited by Caio, shared with his advisor) are the backup, kept in the Obsidian vault OUTSIDE `.claude` (e.g. `TCC\tcc-slugging\`, `TCC\tcc-caminhos\`). Duplication is intentional. When Caio says so, overwrite the `.claude` English copy from the Portuguese backup (translating).

**Why:** Caio maintains skills mirrored PT(Obsidian)/EN(.claude): `tcc-slugging` (project context/methodology hub), `tcc-caminhos` (path map + where-to-read rule), `tcc-bibliografia` (bibliography knowledge + baselines), and `aprender-com-erros` (learn-from-mistakes protocol). See [[tcc-slugging]], [[tcc-caminhos]], [[tcc-bibliografia]], [[aprender-com-erros]].

**Memory mirror:** canonical memory in `.claude\projects\...\memory\` is mirrored (human-readable) to `Obsidian_TCC\TCC\memory\`; keep both in sync on every change.

**Language rule for the REPO (not skills):** the GitHub repo's documentation and code are in **Portuguese** (README.md, docs/METODOLOGIA.md, code comments, report HTML, cronograma). Only the `.claude\skills` copies are English. Don't write repo docs in English. Caio's course is Engenharia **Mecânica** (UNESP/FEG); official title: "Prognóstico de Anomalias em Poços de Petróleo: Uma Abordagem Comparativa entre Deep Learning e Gradient Boosting".

**Official identification (from the PRH plan `Projeto_PRH_Caio_Leandro_de_Moraes.pdf`):** Bolsista **Caio Leandro de Moraes**, matrícula **201322099**; **orientador Prof. Dr. Daniel Julien Barros da Silva Sampaio** (single advisor) — same "Prof. Daniel" who advised the Fernandes Junior/Ian benchmark work cited in [[tcc-bibliografia]]; institution **UNESP/FEG** (Faculdade de Engenharia e Ciências, Câmpus de Guaratinguetá); funder **PRH-ANP/MCT nº 34**; project start jan/2026. The PRH plan (Caio's own writing) is a strong source for the CIC/monograph Intro/Justificativa/Estado-da-arte and carries the full ABNT reference list.
