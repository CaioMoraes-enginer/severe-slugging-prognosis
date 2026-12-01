---
name: tcc-marco-mudanca-de-rota
description: "MARCO of the TCC (2026-11-30): 3W class 3 has no pre-event period, so the TCC became two layers, A (early detection) and B (prognosis of the next pressure peak); open reminders"
metadata:
  node_type: memory
  type: project
  originSessionId: 09549d95-8c7c-4936-8d20-fddea036b569
  modified: 2026-11-30T19:32:49.858Z
---

**The marco (Caio, 2026-11-30).** Decision taken after the generalization tests showed the validation ceiling.

**Evidence.**
- In raw 3W, real class 3 (severe slugging) has 0 of 32 instances with a normal or transient (pre-event) period. Classes 1, 2, 5, 6, 7, 8 and 9 have it in 100% of instances; class 4 also lacks it.
- Vargas 2019, p. 5: the transient label was designed as the pre-event period for early classification.
- Consequence: with any model (XGBoost or LSTM) we can only **recognize ongoing slugging**, never predict its onset.

**Decision: two layers.**
- **A, early detection.** Recognize slugging from a 30-min window, versus the 5 h window experts use to confirm (Vargas 2019, sec. 2.3, Table 1, p. 4). Window length 5/10/15/30 min becomes a DOE factor.
- **B, prognosis, done NOW with XGBoost.** During slugging, predict the minutes until the next P-TPT pressure peak, always against the naive rule "one period after the last peak". Cycles are very regular: CV 4% in WELL-00014, 129 peaks in 184 h.
- Title keeps "prognóstico". Option C (predict onset from instability or hydrate events) is future work. Option D (change title wording) was rejected.

**New order.** Layer B (XGBoost) → DOE with window (A) → LSTM on both layers → SHAP on both → official test → writing.

**Why:** Caio wants the marco to be a highlighted milestone in the text, backed by evidence, method, figure and analysis, and documented in every place.

**How to apply:** Before any new step, check these open reminders:
1. ✅ RESOLVED 30/11: first hour = 3W 'Desconhecido' in ALL real files; removed (`*_sem1h`), all experiments rerun (`sem_primeira_hora/`); 12-feat new-well recall 0.89→1.00; 30-feat 0.43→0.71. Use `*_sem1h` from now on. In all 32 real slug files the first 60 min are unlabeled (NaN), and the pipeline labeled those windows as slug. Test-1 errors of the 12-feature model all fall there. Decide whether to exclude them (Vargas p. 6) and rerun tests 1 and 2.
2. ✅ RESOLVED 30/11: 41 min was the harmonic; WELL-00014 ≈ 80–89 min. Pending: DOE window levels (Caio). Reconcile Phase 1's ~41 min with the 80–86 min now detected in WELL-00014.
3. ✅ Physics papers fichados (Pedersen 2017, Banjara 2025, Alameedy 2025, Casolo 2022, De Maman 2024, Xu 2023, Chen 2025). Plan in `fase-4-plano-pos-tira-teima.md` with 4 pending Caio decisions. Old: **Physics papers.** Fichar via Docling the slug-physics PDFs already in Bibliografias (markdown is in scratchpad `docling_md/SLUG_*`): Pedersen 2017 IJMF (4 cycle steps), Improved severe slugging modeling 2024, Comprehensive review 2024 (CHERD), Early detection closed-loop slugging (Comput Chem Eng).
4. ✅ Hyndman & Koehler 2006 fichado. Ask Caio for Hyndman & Koehler 2006 (IJF; DOI to confirm).
5. **Figures to generate.** B (forecast vs naive, per file); A (accuracy vs window); XGBoost vs LSTM on both layers.
6. **Per-file metrics.**
7. ❌ Dropped by Caio (30/11): no need to report to Prof. Daniel; extra normal wells DECIDED: they enter the official pipeline.
8. **Test pendencies.** 6-feature version DROPPED (Caio). Threshold calibration not done yet (optional, later). Where bootstrap makes sense: later. No rush: publication around May 2027.

**Where it is documented.**
- `docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md` (full note)
- Guide 2, Parte 6
- Guide 3, sections 3.9 and 4.5–4.11
- Guide 4, MARCO section and open decisions 4–9
- The panel
- Figure: `results/reports/figs/marco_mudanca_de_rota.png` (script `src/figura_marco_rota.py`)

Related: [tcc-progress-log](tcc-progress-log.md), [feedback-documentar-marcos](feedback-documentar-marcos.md), [feedback-metodologia-com-referencia](feedback-metodologia-com-referencia.md).
