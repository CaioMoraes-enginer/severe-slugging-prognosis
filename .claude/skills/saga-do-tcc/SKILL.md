---
name: saga-do-tcc
description: Keep the ludic "story" overview of Caio Moraes's Severe Slugging thesis up to date. The saga retells the whole TCC as the journey of a character (Théo, o Vigia do Abismo), one chapter per phase. Use ALWAYS at the end of a work session / when a phase or milestone of the TCC is completed, as part of the closing ritual — write the next piece of the story so the file stays in sync with real progress. Activate when finishing a phase, when the user says "atualiza a saga / a história / a jornada do Théo", or right after updating [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md). Complements [feedback-log-phase-progress](../../../docs/estado-do-projeto/feedback-log-phase-progress.md) (the update ritual) and mirrors real facts from [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md).
---

# Saga do TCC — keeping the story in sync

Purpose: Caio wants a **fast, creative, spoon-fed overview** of the thesis told as a **character's journey**. Each project phase = one **chapter** of a book. This skill tells you how to extend that story faithfully whenever we finish a piece of work — never contradicting the real progress.

**The file to update (Portuguese, ludic):** `docs/saga-de-theo.md` (in the repo, the single source of truth).

## The narrative bible (keep it consistent — never rename these)

- **Théo, o Vigia do Abismo** = the hero. His gift is to **foresee**, not to fight → maps to the **prognosis algorithm** we build.
- **Golfão, o Leviatã** = the beast that **breathes every ~41 min**; its fury = **severe slugging**.
- **O Abismo Azul** = the offshore well · **A Plataforma** = the operation we protect.
- **O Grande Arquivo** = the **3W dataset** (~700 pergaminhos). Only **Calmaria (class 0)** and **Fúria (class 3)** matter.
- **O Covil** = **WELL-00014** (~97% of real slugging) · **A Vila-Controle** = **WELL-00001** (1 slugging → "antes × depois") · **Os Simulacros** = simulated (OLGA) data.
- **Sentidos fiéis** = P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP · **O Olho do Fundo** = **P-PDG** (dead-at-0 trap) · **A Comporta** = **ABER-CKP** (rare, ~16% → foreshadows future-work mitigation).
- **Mitigation is a future hero's tale** (out of scope) — Théo only warns.

## Chapter ↔ phase map

Prólogo (world) · Cap.0 = Setup · Cap.1 = EDA/Caracterização · Cap.2 = Limpeza · **Cap.3 = Janelamento** · Cap.4 = Baseline (LSTM vs XGBoost, "Os Dois Aprendizes") · Cap.5 = Otimização ("O Refino") · Cap.6 = Avaliação + lead time ("A Antecipação") · Cap.7 = SHAP ("O Raio-X da Verdade") · Cap.8 = Persona/generalização ("O Retrato Falado") · Cap.9 = Escrita/Defesa ("A Crônica Final") · Epílogo = Trabalho futuro/mitigação ("O Próximo Herói").

## How to update (the ritual)

Do this **at the end of a work session or when a phase/milestone closes**, right after updating [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md) (so the facts are fresh):

1. **Find the chapter for the phase we just advanced.** If it was a teaser (`…(começa amanhã…)`), rewrite it into a **completed** chapter (mark it ✅). If it's a brand-new phase, add a new chapter in order — **never delete or rewrite finished chapters** (the saga is incremental, like the report).
2. **Write the story beat** (2–5 short paragraphs or a small list): what Théo did, in-world, ludic and warm. A touch of humor is welcome (Caio likes it). Keep it easy — no jargon inside the story part.
3. **Add the `🔍 Na vida real:` line** right after — the plain-language translation to what we actually did, **with the real numbers/decisions** taken from [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md) / the dossier. This is the "mastigado" bridge.
4. **Set the next cliffhanger.** Turn the next phase's chapter into a teaser that ends with **reticências (…)** — "Amanhã, Théo vai …" — describing what the character will do next, without spoiling results we don't have yet.
5. **Update the progress meter** at the top ("📖 Onde Théo está agora:" — which chapters are written ✅, which one we're entering ✍️).
6. **Mirror & link:** the canonical ludic file is `docs/saga-de-theo.md` in the repo. Keep this skill (EN in `.claude/skills/`) and its Portuguese version (`docs/skills-pt/saga-do-tcc/SKILL.md`) in sync, per the project's PT/EN convention. Make sure the saga stays linked in `docs/mapa-do-conhecimento.md` and its "Relacionados" footer.

## Rules (do not break)

- **Faithful to reality.** Never invent findings, numbers, or results for the sake of the story. Every 🔍 line must match [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md) / the dossier. If a phase isn't done, it stays a `…` teaser — no fake victories.
- **Incremental.** Only add / promote-teaser-to-done. Never erase written chapters (same rule as the incremental report in [feedback-log-phase-progress](../../../docs/estado-do-projeto/feedback-log-phase-progress.md)).
- **Ludic but honest.** Keep Théo's honesty as a trait — small mistakes we caught (e.g. the "névoa de 30 s" cleaning deviation) can appear as honest diary notes, not hidden.
- **Scope guard.** Théo *foresees*; he never *slays*. Mitigation always stays in the Epílogo as the next hero's job.
- **Language:** the saga file is **Portuguese** (Caio reads it); this skill's working copy is **English**, with a Portuguese backup mirror — same convention as the other TCC skills.

## Where this fits
This is one more step in the closing ritual alongside: (1) [tcc-progress-log](../../../docs/estado-do-projeto/tcc-progress-log.md), (2) memory mirror, (3) `cronograma.html`, (4) commit — now also (5) **update A Saga de Théo**. See [feedback-log-phase-progress](../../../docs/estado-do-projeto/feedback-log-phase-progress.md). Related: [tcc-slugging](../tcc-slugging/SKILL.md), [tcc-caminhos](../tcc-caminhos/SKILL.md).
