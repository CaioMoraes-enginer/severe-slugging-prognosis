---
name: feedback-log-phase-progress
description: Standing rule — log every completed TCC phase to memory so a fresh session can resume
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fc351289-3106-4221-9644-f63ed759e6f4
  modified: 2026-11-28T16:03:26.525Z
---

Whenever we finish/advance a phase of Caio's TCC (the 8-phase roadmap), I must record in memory WHAT we did and HOW, so that if Caio opens a new session the fresh context can consult it and pick up exactly where we left off.

**Why:** Caio works across multiple sessions and does not want to re-explain progress each time; the automatic memory is what carries continuity between sessions.

**How to apply:** Update [tcc-progress-log](tcc-progress-log.md) at the end of each phase (or major milestone) — mark the phase complete, list the deliverables produced, the key decisions/parameters chosen, files created, and what the next phase is. Keep it concrete (paths, notebook names, numbers) so a new session can act without re-deriving. Convert relative dates to absolute. See [tcc-repo-and-skills](tcc-repo-and-skills.md) for repo/paths.

**Memory mirror = the repo (since 2026-11-28; Obsidian retired):** canonical memory Claude auto-loads lives at `C:\Users\caiol\.claude\projects\C--Users-caiol-OneDrive-Desktop-PRH-bolsa-1-Pesquisa-Oficial-Projeto\memory\`. Its TCC files are mirrored into the repo at `algoritmo/docs/estado-do-projeto/` (TCC-only: the repo is PUBLIC, so the errors file is filtered and nothing from Lomiens goes there). Whenever a TCC memory file changes, copy it there and commit. Methodology rationale goes to `docs/dossie-metodologico/`. See [tcc-repo-and-skills](tcc-repo-and-skills.md).

**Schedule panel (keep in sync too):** After each completed deep analysis / phase milestone, also regenerate the schedule dashboard `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` by editing the `PHASES` statuses in `src/gerar_cronograma.py` (status: done|doing|todo) and running it, plus updating `FOCO_ATUAL`/`META_IMEDIATA`. So the full update ritual is: (1) update [tcc-progress-log](tcc-progress-log.md), (2) sync memory mirror into the repo `docs/estado-do-projeto/`, (3) update the cronograma, (4) commit/push.

**Keep the BASE DOCS aligned (user decision, 2026-07-04):** when the project direction/step-by-step changes, update ALL tracking base docs so they never drift: (1) `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (via `gerar_cronograma.py`); (2) `metodologia_fases.md` (PT in repo `docs/skills-pt/tcc-slugging/references/` + EN in repo `.claude/skills/tcc-slugging/references/`); (3) `tcc-slugging/SKILL.md` (PT + EN); (4) `docs/briefing-mestre.md` (Caio's anchor doc — ADD a dated "Atualização de direção" block + fix conflicting bullets; do NOT clobber his weekly state/meeting sections); (5) memory. The step-by-step base of truth = cronograma + metodologia_fases.

**Report is INCREMENTAL (user decision, 2026-07-04):** the caracterizacao report (`00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`, built by `src/gerar_relatorio.py`) must NEVER have content deleted. When new questions/analyses come up, append a new dated "PARTE N" block in `montar_html` (before the footer) — only add, never remove. Also: **always show real std/noise; never smooth plots to prettify** (overfitting-awareness principle).

**Cronograma SCOPE (user decision, 2026-07-04):** the panel tracks only the **core technical pipeline** (Fases 0–8) as **milestones — NO dates/months**. Do NOT add the official PRH 13-etapa month timeline / Gantt (Caio just really started the core now, the proposal's monthly schedule is outdated). **Bibliographic review (Etapa 1) is OUT of scope** — Caio does it externally; don't track it as a subetapa. Keep it lean and core-focused.
