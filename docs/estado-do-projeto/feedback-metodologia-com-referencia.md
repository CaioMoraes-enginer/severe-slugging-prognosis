---
name: feedback-metodologia-com-referencia
description: Every TCC methodology decision must come from a peer-reviewed reference recorded in the repo; never propose a step from intuition
metadata:
  type: feedback
---

Caio (2026-11-28, emphatic): "metodologia científica não se discute". Every decision of the TCC methodology (features, model, metric, split, normalization, next step) must be backed by a peer-reviewed article or academic book, and that backing must live in the repo.

**Why:** I proposed "15 features per window" (mean/std/min/max/amplitude) with no source; when checked, the literature (Marins et al. 2021, §3.1, on the same 3W) uses 9 specific statistics, so the plan changed. He wants to be able to defend every choice to the board.

**His framing (2026-11-28):** each decision becomes an affirmation in the thesis; the board will ask "who said that?". Aim for three rungs: who said it (reference), who tested it (published experiment), who tested it again (independent replication). "I asked Claude/ChatGPT" is never a basis, so my own suggestions must always arrive with their sources.

**How to apply:**
- Before proposing a step, find the reference first; state it with section/page. If none exists, say so and search; never "I think".
- **Every decision goes into `00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md` at the repo root** (Caio's single "why of everything" doc, 2026-11-28): decision/value, why, reference (📚 with page / 📊 own data / ⚠️ pending), where in code. Keep its "⚠️ ainda precisa de referência" list honest.
- Record it in the repo: `bibliografia/referencias.bib` + `bibliografia/fichamentos/<key>.md` (generator script kept in session scratchpad; edit fichamentos directly if needed) and the phase plan in `docs/dossie-metodologico/` (e.g. `fase-4-baseline-plano.md`, decision → reference table).
- PDFs stay local in `PRH bolsa\Bibliografias` (public repo + copyright); only OA/our notes go to Git. Downloads of OA PDFs via curl are fine; Elsevier PDF download hits a CAPTCHA in the browser pane (never solve it): ask Caio to download those.
- Rules on what counts as a source: [feedback-erros-a-evitar](feedback-erros-a-evitar.md) (28/11 bibliography entry). Access: [reference-acesso-artigos-unesp](reference-acesso-artigos-unesp.md).
