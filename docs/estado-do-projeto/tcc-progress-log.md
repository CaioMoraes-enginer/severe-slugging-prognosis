---
name: tcc-progress-log
description: "Phase-by-phase progress log of Caio's TCC — update at the end of each phase"
metadata: 
  node_type: memory
  type: project
  originSessionId: fc351289-3106-4221-9644-f63ed759e6f4
  modified: 2026-11-28T16:03:37.235Z
---

Progress log for the 8-phase roadmap (see [tcc-repo-and-skills](tcc-repo-and-skills.md) for repo/paths). Update at the end of each phase per [feedback-log-phase-progress](feedback-log-phase-progress.md).

## ⭐ PROJECT DIRECTION (decided 2026-07-04) — read first

The thesis pivoted from the "simple" approach (many wells + normalization + test on unseen wells) to a **deep single-well study + generalizable characteristic ("persona")**:
- **Focus well:** WELL-00014 (data-rich slugging, ~97% of real slugging). **Control well:** WELL-00001 (has BOTH normal and 1 slugging → within-well contrast).
- **Two pillars:** (1) the **predictive algorithm** (LSTM vs XGBoost, prognosis + lead time); (2) distill a generalizable **"persona" of a slugging-prone well** — a transferable risk *fingerprint* (pressure regime, gradients, `ABER-CKP`/choke opening, variability), argued via SHAP physical coherence + WELL-00001 + simulated instances. Deliver **"antes × depois" (before/after) graphics** of the signature.
- **Explicitly OUT of scope (user decision):** OLGA/simulating new cases, building/proving a mitigation ("zerar"). Mitigation/bench experiment = **future work** for someone else.
- **Honest framing:** with 1 real slugging well the persona is a *validated hypothesis*, not proof; that's the main external-validity limitation (see report Parte 2). Even 3W 2.0.0 (2025, 42 wells) still has only 32 real slugging instances — field-wide constraint, defensible.
- **Cronograma updated (commit `bd7d404`):** now 10 phases (0–9), 51 subetapas. New **Phase 8 = "Persona do Poço Propenso & Generalização"**; Escrita = Phase 9 (+ future-work bench). Reframed away from leave-one-well-out/unseen-wells language.
- **Base docs ALIGNED (2026-07-04):** rewrote `metodologia_fases.md` (PT Obsidian + EN .claude) to the new 10-phase direction; updated `tcc-slugging/SKILL.md` profile + principle #2 (PT + EN); added a "🔀 Atualização de direção" block to `00 - Briefing Mestre.md.md` and fixed its conflicting bullets (objective, validation decision, look-back → minutes–hours). The step-by-step base of truth = `results/cronograma.html` + `metodologia_fases.md`.

## 🔎 Key EDA findings feeding cleaning (Phase 2) — growing list

Caio is exploring the report graph-by-graph and accumulating conclusions in the report's **"P2.4 — Observações da exploração"** (a living list) so Phase 2 cleaning uses the right routes (cleaning wrong = bad final result).
- **P-PDG is a leakage trap:** dead/frozen at 0 in ~92% of real NORMAL recordings (downhole gauge left off — replacement needs pulling the production column), but alive in slugging (mostly simulated + WELL-00014, ~1% frozen). Using P-PDG teaches the model real-vs-simulated, not physics. → Phase 2: detect frozen (rolling std ~0), treat P-PDG=0 as **missing** (don't interpolate as real), don't use P-PDG where it's dead (e.g. WELL-00001).
- **Missing (NaN):** class 0 has high NaN in P-MON-CKP (~45%) and T-JUS-CKP (~49%); class 3 almost none. The class asymmetry is itself a provenance-confound to watch.
- **Reliable variables in BOTH classes:** P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP.

## 📚 Literature brain — 9 slugging papers synthesized (2026-07-04)

Read 9 papers (in `Downloads`) → new skill reference **`metodos_slugging_literatura.md`** (PT Obsidian + EN .claude), linked from tcc-slugging SKILL guide + tcc-bibliografia. Key:
- **Works (data-driven):** Bayazitova (2024) LSTM+**GRU**+Genetic-Algorithm on 3W → **F1 0.97** (2 stacked GRU) — validates LSTM, suggests trying GRU + GA. De Maman (2024) unsupervised **GTM>SOM** early detection. Xu (2023) **signal selection** + PCA + early liquid-accumulation stage (90% @37.2s). Casolo (2022) **TDA** (Takens+persistent homology) on pressure → topological features.
- **Doesn't work well:** model-based needs unavailable data (Pedersen 2017 → justifies data-driven); anti-slug control lacks robustness + cuts production (→ mitigation = future work); **PDG is literature's best anti-slug signal but is dead in 3W real wells** (our finding — tension to state).
- **Persona physics:** **Bøe (1981) criterion** (riser-base pressure-rise vs pipeline gas-compression) physically grounds our **gradient features** (P-PDG−P-TPT). Prone regime = low flow / declining pressure (late-life).
- **Mitigation (future work):** controlled choking (→ our ABER-CKP), gas lift, flow conditioners, foam lift, intelligent control/IoT.
- **Caveat:** literature's high F1 (0.97/0.95) is aggregate detection across all classes — not directly comparable to our slugging prognosis.

## 🔍 Graph audit + cleaning route (2026-07-04, end of day) — Phase 1 closing

Full sweep of all 21 figs with Caio. **Approved:** f10 autocorr (1st peak ~38 min, independently confirms ~41 min FFT period), f14 crescendo (say it's SIMULATED), **f16 amplitude real≈simulated within class 3 (~10^6.42 vs ~10^6.47) → legitimizes simulated as reinforcement**, f15/f20/f21 ok.
**Flagged — fix before reuse (4 figs):**
- **f09 espectro:** per-curve max-normalization + full band hides the slugging peak (Normal sits ABOVE slugging); fix = zoom 0–10 cycles/h.
- **f11 detector:** class 0 invisible (squeezed near 0); fix = log-x or density.
- **f12 propagação:** median −226 s with "fundo→superfície" title; for a ~40 min periodic signal the xcorr lag is **ambiguous modulo the period** (−226 s ≡ +2174 s) → present as |defasagem| with caveat, no direction claim (error #5 recurring in a fig).
- **f13 correlação:** concatenates samples across 15 wells → ecological-correlation trap (measures across-well level co-variation, not within-instance dynamics); the fig even contradicts its caption (P-PDG↔P-TPT 0.69 normal vs 0.49 slugging). Fix = per-instance corr then average per class.

**Phase 2 cleaning route (REVISED final, start next session):**
1. **Scope:** classes 0+3 only; wells WELL-00014 (focus) + WELL-00001 (control) + all simulated; keep **per-instance file separation** (never concatenate wells — f13 lesson) and **no resampling** (keep 1 Hz).
2. **Core vars:** P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP (+ ABER-CKP as context). **Availability is PER-INSTANCE:** if a var is ~100% missing in an instance (e.g. P-MON-CKP/T-JUS-CKP in many class-0 wells), mark it unavailable for that instance — do NOT interpolate a fully-missing variable.
3. **P-PDG:** treat 0/frozen as **missing** (dead sensor, not data); usable only where alive (WELL-00014, simulated). Never a default feature.
4. **NaN:** interpolate only short gaps (<30 s, linear/time); longer gaps stay NaN (windowing will skip them in Phase 3); never interpolate frozen stretches.
5. **Frozen:** detect rolling std <1e-9 over 60 s → mark as missing; log per-instance frozen % for the report.
6. **Normalization: NOT here** — per-well scaling is fit train-only in Phase 3 (leakage rule).
7. **Output:** clean parquets in `data/interim/limpo/` keeping columns + added `poco_id`, `origem` (REAL/SIMULADO) and `class`; plus a cleaning summary CSV (what was dropped/marked, per instance) for the report.
**Tomorrow's checklist (in order):** (a) fix the 4 flagged figs (f09 zoom, f11 log-x, f12 |lag|+caveat, f13 per-instance corr) + add P2.4 obs; (b) create `02_limpeza.ipynb` + `src/limpeza.py` implementing the route above; (c) run on the scoped instances, generate cleaning summary; (d) log Phase 2 progress in memory + cronograma + commit.

## ✅ Phase 1 figs fixed + Phase 2 (Cleaning) DONE (2026-07-04, autonomous run)

**4 flagged figs corrected** (`gerar_relatorio.py`, report regenerated): f09 zoom 0–10 cycles/h (slugging peak at ~1.4 c/h ≈ 43 min now visible; confirms the period); f11 → log boxplot (Normal was invisible); f12 → |lag| magnitude with periodicity caveat (no direction claim); f13 → **per-instance** correlation (not concatenated). f13 fix flipped the story correctly: **within slugging, P-PDG↔P-TPT = 0.95** (bottom/seabed oscillate together), weak in normal → grounds the P-PDG−P-TPT gradient. Added P2.4 obs #6.

**Phase 2 Cleaning executed** — `src/limpeza.py` + `notebooks/02_limpeza.ipynb`, output `data/interim/limpo/` (199 clean parquets) + `results/eda/limpeza_sumario.csv`. Route: P-PDG=0/frozen→missing, NaN only short gaps <30 s, per-instance availability, **NO normalization** (Phase 3, train-only). **Key result — variable availability after cleaning:** P-MON-CKP & T-JUS-CKP 100%, P-TPT 97%, T-TPT 87% → **reliable core**; **P-PDG only 53%** (use only where alive); **ABER-CKP only 16% → the choke lever the persona wanted is RARELY recorded in the 3W** (persona can't lean on it; note for Phase 8 + future-work framing). Scope realized: class0 REAL 93 (WELL-00001), class3 REAL 32 (WELL-00014+WELL-00001), class3 SIM 74.

**NEXT = Phase 3 (Windowing):** look-back ~15/30/60 min, H>0, split WELL-00014 focus + WELL-00001 control + simulated, scaler fit train-only, save X/y to `data/processed`. Read the clean data from `data/interim/limpo/`.

## 🔧 Phase 2 cleaning — audited & corrected (2026-07-17)

Before starting Phase 3, audited the cleaning **against the real data** (recomputed availability from `limpeza_sumario.csv`; all numbers matched the dossier; structure sound: DatetimeIndex, labels, metadata). Found **one real deviation** and fixed it; plus a modeling caution for Phase 3.
- **Bug (error #15):** the NaN step used `interpolate(method="time", limit=30, limit_area="inside")`. pandas' `limit=n` fills the **first n points of ANY gap** (incl. long gaps and just-masked frozen runs) → fabricated the first ~30 s of every long/frozen stretch, violating the documented rules ("long gaps stay NaN"; "frozen never interpolated"). Magnitude: **39,150 pts = 0.094%** of 41.7 M (worst: P-TPT/T-TPT class 0, P-MON-CKP simulated). No fake slugging signature, no provenance leak.
- **Fix (verified):** new `interp_short_gaps()` in `src/limpeza.py` — interpolate `inside` then restore NaN where the original NaN-run > 30 s, so only gaps whose **total length ≤ 30 s** are filled. Re-ran the 199 parquets → **199/199 exact NaN pattern, 0 fabricated**; **variable availability unchanged** (P-MON-CKP/T-JUS-CKP 100%, P-TPT 97%, T-TPT 87%, P-PDG 53%, ABER-CKP 16%). Logged in [feedback-erros-a-evitar](feedback-erros-a-evitar.md) #15 + dossier `Fase 2 - Limpeza` §8.
- **⚠️ Phase 3 caution (not a bug, a data property):** variable **availability correlates with class** (P-PDG 0%×99%, ABER-CKP 0%×29%, T-TPT 72%×100% for class 0×3). Presence itself leaks provenance → **safe input core = P-MON-CKP, T-JUS-CKP, P-TPT** (all ≥93% both classes); **T-TPT only in ablation**; **P-PDG & ABER-CKP not as raw features**. Also confirmed: dropping instances that lack a feature would be class-biased → prefer the always-available core over dropping.
- **Phase 3 windowing decisions proposed (pending Caio's OK):** look-back 30 min, stride ~10 s, label = instance-level (no label 103 → no intra-file onset), split **by instance** stratified by (class, origem), scaler fit train-only, output to `data/processed`. New saga chapter for Phase 3 is the "Janelamento" teaser. Also created a ludic story overview `A Saga de Théo.md` + skill `saga-do-tcc` (2026-07-17). **Full design rationale for Phase 3 (look-back=30min why, stride, the 29-column variable-selection triage with aggregate NA% per class, why only P-MON-CKP/T-JUS-CKP/P-TPT survive the anti-leakage filter, label & split) saved for the Methodology chapter in dossier `Fase 3 - Janelamento (decisoes de projeto)`** — user asked to preserve all this reasoning + the "why" of each choice for the monograph text.

## ✅ Phase 3 — Windowing — DONE (2026-07-17)

`src/janelamento.py` → `data/processed/janelas_L1800_s60_3feat/` (X/y `.npy` + `meta_*.csv` + `manifesto.json`). Params: **look-back 1800 (30 min), stride 60 s, features [P-MON-CKP, P-TPT, T-JUS-CKP], label per instance (class 3→1, 0→0), seed 42.** Arrays UNSCALED (scaler is Phase-4 train-only), float32, **0 NaN** (verified).
- **Two discoveries in the dry-run (verified in data):** (1) **slugging is the MAJORITY** window class (~0.11:1 Normal:Slug, i.e. ~9× more slugging) — opposite of the earlier Parte-2 estimate; driven by long simulated instances + normal windows lost to frozen P-TPT. (2) **87% of slugging windows are SIMULATED** (only ~13% real, WELL-00014). (3) requiring P-TPT cuts normal windows 27,726→8,128 (−70%).
- **Split = "real-no-teste" (honest):** val + test are **100% REAL** (WELL-00014 slug + WELL-00001 normal, split by instance 70/15/15); **all simulated + the 1 WELL-00001 slug → train** (augmentation/pre-train). Result: **train 79,021 (93.6% pos)**, **val 2,918 (53.8% pos, all real)**, **test 2,873 (43.4% pos, all real)**. Headline metric will be on real data.
- **Registered ablations for Phase 4:** (a) **normalization 3-arm** — global (default/hypothesis-best) × per-instance (shape-vs-amplitude) × per-well (pre-registered to fail: 1 normal well + lumped SIMULATED → ill-posed; "a negative result is still a result" per user, for the defense argument); (b) **2-feature `{P-MON-CKP,T-JUS-CKP}` × 3-feature `{+P-TPT}`** (recovers normal windows vs more physics). Imbalance handled at model level (class weight/threshold + PR-AUC), never by dropping slugging.
- **Heads-up:** `data/processed` (~1.8 GB, X_train 1.7 GB) is gitignored but lives under OneDrive → syncs. Full rationale saved in dossier `Fase 3 - Janelamento (decisoes de projeto)` §3.5/§5/§6.

**NEXT = Phase 4 (Baseline):** install TensorFlow + XGBoost; build LSTM (sequence) + XGBoost (window features) + dummy baseline; run the normalization ablation + 2×3-feature ablation; metrics F1 + PR-AUC + precision/recall over multiple seeds. Read arrays from `data/processed/janelas_L1800_s60_3feat/`.

## 🧾 Side work + Phase 4 kickoff (2026-08-25)

**Phase 4 started (paused mid-way):** created `notebooks/04_baseline.ipynb`. Installed **xgboost** in the venv (this IS a modeling dep → should be added to `requirements.txt`; TensorFlow still not installed). Loaded the arrays, extracted **15 window features** (mean/std/min/max/amplitude × 3 vars) with `features_janela()`, and prepared (not yet run) the **dummy baseline** + **XGBoost** (scale_pos_weight = neg/pos, threshold 0.5) + a reusable `avalia()` metrics helper (F1, precisão, recall, PR-AUC, matriz). **Immediate next action:** run those cells to get the first real F1/PR-AUC on the real val set, then LSTM. Teaching note: trees are scale-invariant → XGBoost skips the scaler; the scaler ablation matters for the LSTM.

**CIC 2026 (parallel, out of core cronograma):** built and delivered the **resumo** (DOCX from the official CIC template, with figures + PRH-ANP logo footer) and the **pôster** (PPTX 90×120 cm, spec-compliant: título ~66, autores/seções 60, texto 42; 4 framed images with "fonte: autoria própria"; symmetric columns; cut whole sentences to fit, never images). New poster figures in `results/reports/figs/`: `figura1_cic` (assinatura std P-TPT/P-MON-CKP), `figura2_metodo` (sliding window on real signal), `figura_periodo` (period histogram, median 41 min), `figura_fluxograma` (pipeline flowchart), `prh_extraida_1_Im1.jpg` (PRH logo extracted from the PRH plan PDF). Built the poster via a **PIL-Calibri preview** (renders an image I can actually see) since PPTX can't be rendered here — this is the reliable way to lay out posters. Utility installs (NOT modeling deps, keep out of requirements): python-docx, python-pptx, pymupdf, pillow.

**TCC text on Overleaf:** the LaTeX monograph (`Texto_TCC/main.tex`, class **abntex2**, bibtex `references.bib`, local `pacoteBasico.sty`) was uploaded to **Latex UNESP** (Overleaf CE, `latex.unesp.br`) as project **TCC_Texto_Overleaf** from a clean zip (sources minus build artifacts). This is now the home for Phase 9 writing; feed chapters from `TCC/dossie-metodologico/`.

**New standing rules this session (see feedback memories):** no em-dashes/hyphen-connectors in prose written for Caio ([feedback-estilo-texto](feedback-estilo-texto.md)); every code block fully line-commented ([feedback-codigo-comentado](feedback-codigo-comentado.md)); error #17 logged (period ~41 min is legit — narrow FFT band 1–60 min + autocorrelation; a wider band picks a slower ~70 min envelope; reproduce the ORIGINAL method before contesting a validated number).

**Core state unchanged:** Fases 0–3 done; **Fase 4 (baseline) is the next core step**. Cronograma refreshed (56%, foco → Fase 4). This side work does NOT alter the core cronograma scope (core pipeline only).

## ✅ Phase 4 step 1: 30 features (2026-11-30)

`src/features_janela.py` (every line commented, Caio's rule for TCC code: blocks + max comments, not clean code) + notebook 04 blocks 1–6 (his original loading cell kept). 10 stats × 3 sensors = 30 features (Marins' 9 + amplitude), Marins conventions. Verified: hand example [2,4,4,5,9] and SciPy in float64. **Finding:** windows are float32; computing skew/kurt in float32 loses digits (up to ~2% kurtosis error) → compute in float64 (recorded in 00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md). Output `data/processed/features_L1800_s60_30feat/features_{train,val,test}.parquet` (+ y + meta columns) + manifesto.json; 0 NaN; ~34 s total. Val P-TPT std median 15 kPa (normal) vs 505 kPa (slug). Run notebooks with `venv/Scripts/python.exe -m nbconvert --execute --inplace` (not `-m jupyter nbconvert`, which silently did nothing). NEXT: dummy + XGBoost (reference config), then DOE design.

## 🧪 Generalization tests (2026-11-30, night) — Phase 4
Hyperparams = Probst 2019 AUC optimal defaults (Caio chose B). Step 1 dummy: val F1-slug 0.70, PR-AUC 0.538. Step 2 XGBoost 30 & 12 on val = **1.000 both** (ceiling: val is class=well) → bootstrap paused. Caio: use case = BOTH new wells and monitoring same wells. New folder `testes/` (one subfolder per test, README + fully commented script + resultados.csv + figure; index `testes/README.md`). Order: T1, T3, then T2, T5 (temporal), T4 (8 extra normal wells excluded in Phase 2 by scope — 501 files — 'ampliação', take to Prof. Daniel). **T1 (new well, no well cue):** train minus the single WELL-00001 slug file; test = that file (330 win) + 13 val normal files of WELL-00001 → 30 feat recall 0.43 / ROC 0.944; **12 feat recall 0.89 / ROC 0.99**, 0 false alarms both; 12-feat errors only in first 40 min of the file. **T3 (Leinonen source prediction, slug windows only, grouped 5-fold):** real vs simulated distinguishable with both sets (bal. acc 0.97–0.98); 30-feat uses T-JUS-CKP level (~85% gain); in oscillation, simulated P-MON-CKP barely oscillates (std 23 vs 334 kPa real) → OLGA ≠ real (cf. Marins p. 8). Data reality: only 2 real wells (WELL-00001: 91 normal + 1 slug; WELL-00014: 31 slug); simulated class 3 has NO normal. New refs (32 total, all via Docling): Roberts 2017 Ecography, Leinonen 2024 CBM, Saeb 2017 GigaScience; also Probst/Johnson/Hastie/Cawley/Efron/Moreno-Torres re-read in full with Docling. New rules saved: Docling for all bibliography PDFs; explain next 3 steps before asking a decision.

## ✅ Open decisions closed by Caio (2026-11-30, later) — Phase 4
Caio asked me to list the questions he had to answer; answered via AskUserQuestion: (1) **tie-break margin = one-standard-error rule** (Hastie, Tibshirani & Friedman 2009, §7.10 p. 244, also p. 61): 12-feature model becomes main if its validation F1 is within 1 SE of the 30-feature F1; SE comes from repeated runs that must vary the DATA, not just the XGBoost seed — **how to vary is the new open item (define with the DOE, before running XGBoost)**. Benavoli et al. 2017 JMLR p. 12 (ROPE 0.01, defined for accuracy) considered, NOT adopted, NOT added to bibliography (PDF stays local). (2) **LSTM in two versions side by side**: raw signal vs window mean subtracted. (3) **No other dataset**: future work. Also: Geirhos PDF (Nature final) obtained by Caio → `Bibliografias/Geirhos_2020_shortcut_learning_NatMachIntell.pdf`; citations switched from arXiv sections to journal pages (§4.1→p. 667, §4.2→p. 668, §6.1→p. 668–669, §6.2→p. 669–670; abstract p. 665). Within-WELL-00001 evidence downgraded to illustrative case study (330 overlapping windows from 1 file ≈ 6 h ≈ ~12 independent windows). Recorded: guide 4 rows, guide 2 P5.6, roteiro 4.5 (+Hastie2009ESL), cronograma, Hastie fichamento.

## 🔎 Atalho de nível medido + decisão (2026-11-30) — Phase 4
Single-feature AUC on the 30 features (`src/figura_atalho_nivel.py` → `results/atalho_auc_por_feature.csv` + fig `atalho_auc_nivel_vs_oscilacao.png`). **In val and test, class = well** (normal only WELL-00001, slug only WELL-00014). Temperature level (T-JUS-CKP mean/Q1) separates val/test with AUC 1.000 but train only ~0.55 (simulated slug is hot, 82 °C); val normal WELL-00001 sits at 83 °C / 9.7 MPa (like simulated regime) vs train/test 69.5 °C / 14.1 MPa. P-TPT std/amplitude AUC 0.97–1.00 in all three sets AND within WELL-00001 (0.97; only 1 slug file, 330 windows, train) where temp level drops to 0.64–0.73 → slugging is a pressure effect; temperature = well identity. WELL-00001 temp NOT frozen (0/92 files, window amplitude 0.6–1.0 °C). Train 84% simulated, 93.6% slug. **Caio decided (my recommendation, he chose): options 1+4** = XGBoost 30 vs 12-feature ablation side by side + declare limitation class=well + **tie-break criterion fixed beforehand** (ablation becomes main model in Phase 6 if close on validation; test used once). **Margin of "close" still open** (decide before running XGBoost). Noted for Phase 5: LSTM sees level too → ablation = subtract window mean. Alternative datasets raised, nothing verified (Cranfield lab, own riser simulation, train-simulated/test-real inside 3W). New refs (bibliography now 27): Geirhos et al. 2020 Nat Mach Intell (§4.1, 4.2, 6.1, 6.2; read via arXiv/ar5iv, paywalled at Nature) and Cawley & Talbot 2010 JMLR (p. 2079, 2080, 2095, 2103; PDF in Bibliografias). Recorded as guide 2 Parte 5, guide 4 rows, roteiro §4.4 + limitations, panel 54% (35/65). Caio was anxious about a "bad result"; reassured with data: oscillation alone already ~0.97+.

## 📐 DOE in the plan (2026-11-28)

Classical DOE source settled: **Montgomery & Runger, Estatística aplicada e probabilidade para engenheiros, 7. ed., Rio de Janeiro: LTC, 2021** (Minha Biblioteca, ISBN 978-85-216-3743-1; Caio logs in via UNESP in the built-in browser; content is in a cross-origin iframe, so read by screenshots). Read ch. 14 p. 283-287: screening vs optimization (p. 284), main effects/interactions (p. 285), **factorial is the only way to find interactions; one-factor-at-a-time can mislead (p. 287)** → our one-at-a-time ablations are weak for data/window factors. Cronograma Phase 4 got 4 DOE subtasks (bibliography done; choose design; screening matrix with XGBoost; ANOVA → fix our parameters). Initial guesses (not decided) in `plano-doe-opcoes.md` §7: option 3 hybrid, fractional factorial with XGBoost on factors A–E, ablation for F–G, seeds as replicates, Demšar for final comparison. Caio: "vamos perder um tempo com essa análise" (expected to take time).

## 🧪 DOE bibliography + options (2026-11-28)

Caio wants our own parameters (window, stride, frozen/interp thresholds, split…) justified by a planned experiment (DOE), with a classical-statistics DOE source + an ML-tuning source and a middle ground. Added & verified: **Lujan-Moreno, Howard, Rojas & Montgomery 2018** (ESWA 109:195-205, Elsevier; fractional factorial screening + ANOVA → full factorial → RSM on random forest; §2.1 randomization/replication/blocking apply to computer experiments) = the bridge; Bergstra & Bengio 2012 (random > grid, few params matter, p.1); Probst et al. 2019 (tunability/weight of hyperparameters, p.2); Demšar 2006 (Wilcoxon/Friedman, p.1, 8; caveat: multiple datasets); Bartz et al. 2023 (OA Springer book; response surface p.31, sensitivity p.92). 24 refs in `bibliografia/`. Options doc (nothing decided): `docs/dossie-metodologico/plano-doe-opcoes.md` (factors A–G, levels, Option 1 classical / 2 ML / 3 hybrid). **Pending:** Montgomery *Design and Analysis of Experiments* book (FEG library / Minha Biblioteca; Caio mentioned "aquele livro que eu peguei" — ask which), Lujan-Moreno PDF (Elsevier CAPTCHA → Caio downloads), Caio picks option/factors/levels.

## 🧬 Heritage from Ian's TCC + DECISOES.md (2026-11-28)

`DECISOES.md` at repo root = single "why of everything" doc (every decision, value, reason, reference 📚/📊/⚠️, code location) + list of decisions still lacking a reference + open decisions. Ian Rolim's TCC (2024, same advisor, `TCC_professor_Daniel.pdf`) checked page by page: **no SHAP, no LSTM, no XGBoost** in it (only IF, OC-SVM, Dummy); what we inherited: 3W + Vargas benchmark (p. 7-8, 42), F1 main metric (p. 44), Dummy (p. 40), sliding windows of 180 obs (p. 43), train-only normalization (p. 43), feature extraction (p. 44). **Key framing:** Ian DISCARDED classes 3 and 4 (p. 42, no normal period) → this TCC fills exactly that gap (severe slugging = class 3). Ian used micro-averaged F1 (p. 46, so F1=precision=recall); Sokolova p. 430: micro favors bigger classes → **open decision for Caio: binary F1 of slugging vs macro vs micro**. Added `rolim2024` (support) and `lundberg2017` (SHAP) fichamentos (19 refs).

## 🧭 Phase 4 feature decisions by Caio (2026-11-28)

Caio is in control of methodology decisions (he said so explicitly): explain and list options, never decide for him. After the didactic page `docs/explicacoes/fase4-as-9-estatisticas.html` (math + flow + real windows), he decided: (1) **30 features** = Marins' 9 + amplitude (max−min) per sensor; (2) **ablation** XGBoost with only oscillation/shape (std, skew, kurt, amplitude ×3 = 12) to measure the "well level" shortcut (val normal=WELL-00001, slug=WELL-00014); (3) **Marins conventions** (std N−1, moment skew/kurt with −3, linear quartiles); (4) **z-score+PCA only exploratory** (distributions), maybe out of the final text. His "more windows on the boat" view: grounded with Hastie Table 10.1 (trees handle irrelevant inputs) + Grinsztajn p.1, caveat = spurious correlation (Kapoor). Congress feedback: 3 evaluators asked if the work is "theoretical"; suggested answer: applied/experimental study on real historical well data (3W 2.0: 1,119 real instances, p. 11), field deployment is future work. Fixed my error on the page: of Marins' 9, 6 are level and 3 oscillation/shape (I had wrongly counted the IQR, which is not one of the 9).

## 📚 Bibliography in the repo + grounded Phase 4 plan (2026-11-28)

- New repo folder `bibliografia/`: `referencias.bib` (17 refs) + `fichamentos/<key>.md` (ABNT, DOI, access, local PDF, what it supports with page) + README (PDFs stay local in `PRH bolsa\Bibliografias` because the repo is public and many are paywalled).
- Downloaded 10 OA PDFs to `Bibliografias` (Chen 2016, Grinsztajn 2022, Greff 2017, Karim 2018, Pedregosa 2011, Saito 2015, Johnson 2019, Fernandes Jr 2024, Turan 2021, Vargas 2026) and verified claims with page numbers. Caio then downloaded the last 5 (Marins, Sokolova, Kapoor, Hastie ESL, Hochreiter); copied to `Bibliografias` with standard names. **All 17 references verified with page** (Hastie §10.7 Table 10.1 p. 351: trees insensitive to monotone input transforms → no scaler for XGBoost; Hochreiter p. 1: >1000-step lags). Cronograma 32/57 = 56%; bibliography subtask done. NEXT: notebook 04, 27 features (Marins 9 stats × 3 sensors) → dummy → XGBoost.
- **Plan change grounded in literature:** XGBoost features = the **9 statistics of Marins et al. (2021) §3.1 per sensor** (mean, std, skewness, kurtosis, min, max, median, Q1, Q3) → 27 features, replacing my unsourced 15-feature idea. Full decision→reference table: `docs/dossie-metodologico/fase-4-baseline-plano.md`.

## 🗂️ Obsidian retired → repo is the single source (2026-11-28)

Caio's decision: everything lives in the GitHub repo. Migrated all 47 vault files into `Projeto/algoritmo`: `docs/briefing-mestre.md`, `docs/saga-de-theo.md`, `docs/mapa-do-conhecimento.md`, `docs/dossie-metodologico/` (fases 0–3 + bibliografia), `docs/skills-pt/` (PT skills), `.claude/skills/` (EN skills), `docs/estado-do-projeto/` (TCC memory mirror, errors filtered to TCC-only because the repo is PUBLIC), `docs/README.md` index. Wikilinks converted to relative Markdown links. `tcc-caminhos` skill rewritten for the new layout. Dossier Fase 3: 30-min look-back now backed by Vargas 2019 §2.1 (periodicity 30/45/60 min) + ready sentence for the monograph; stride corrected to 60 s. Vault `Obsidian_TCC` sent to the Recycle Bin (recoverable). Bibliography for Phase 4 verified: Vargas 2019, Marins 2021, Sokolova 2009, Kapoor 2023 read in full via Caio's UNESP session ([reference-acesso-artigos-unesp](reference-acesso-artigos-unesp.md)).

## 📍 Resume point (2026-11-28)

- **CIC 2026 oral deck delivered (Nov 2026):** 11-slide pitch-style PPTX on the official 2ª-fase template (`Downloads\Apresentacao_CIC2026.pptx`), sections Introdução/Objetivo/Metodologia/Resultados/Conclusão, AI-generated pixel-art figures (sensors, slugging cycle), FAPESP + PRH as funders. Caio wants **technical/formal wording** on slides (no slang like "trapaça", "bola de cristal").
- **Correction:** `notebooks/04_baseline.ipynb` actually has **only the loading cell** (loads X/y train+val). The `features_janela()` / `avalia()` / dummy / XGBoost cells were NOT saved there; Caio builds them manually (line-commented code, step by step).
- xgboost 3.3.0 in venv and now in `requirements.txt`; TensorFlow still not installed.
- Cronograma updated: Phase 4 "em andamento" (31/56 = 55%).
- **NEXT:** in notebook 04: (1) 15 features per window, (2) dummy baseline, (3) XGBoost → F1/PR-AUC on real val; then TensorFlow + LSTM.
- Dossier `Fase 3` §2 still says stride ~10 s but execution used **60 s** (stale line; offered to fix).

**Methodological dossier (2026-07-04):** detailed write-up of how each phase was done, for Caio's monograph Ch. 3 (Methodology) + Ch. 4 (Results) + literature review. Lives in the Obsidian vault at `TCC/dossie-metodologico/` (index + `Fase 0/1/2` notes, PT, with bibliography wikilinks). Linked from the MOC. When new phases finish, add a `Fase N` note there too.

## Phase 0 — Setup — ✅ COMPLETE (2026-07-03)

**What / how:**
- Created project scaffold at `Projeto\algoritmo` (renamed from `tcc-slugging`): `data/{raw,interim,processed}`, `notebooks`, `src`, `models`, `results`, `docs`.
- `venv` with **Python 3.13.4**; installed pandas, numpy, pyarrow, scikit-learn, matplotlib, seaborn, jupyter. **TensorFlow and XGBoost intentionally NOT installed yet** (later phases).
- Pinned `requirements.txt` (113 deps), `.gitignore` (ignores venv, data/{raw,interim,processed}, models, *.pkl/*.h5/*.parquet), English README + `docs/METHODOLOGY.md`.
- Cloned 3W dataset (**shallow, --depth 1**) into `algoritmo\data\raw\3W`; classes live in `data\raw\3W\dataset\{0..8}`.
- **Inventory:** class 0 (Normal) = **594** .parquet; class 3 (Severe Slugging) = **106** .parquet. (Only 0 and 3 are used.)
- Git repo pushed private: https://github.com/CaioMoraes-enginer/severe-slugging-prognosis (branch `master`, 2 commits).
- Also: translated the `.claude/skills` copies to English (Obsidian keeps Portuguese backup).

## Phase 1 — EDA — 🟡 GROUNDWORK DONE (2026-07-03); behavioral analysis pending (Caio does it in the notebook)

**What / how:** Built the EDA toolkit and generated data + plots so Caio can do the behavioral analysis. Committed + pushed (commit `1623144`).
- `src/eda_utils.py` — loaders, filename→(origin,well) parser, `build_inventory()`, `summarize()`, plot helpers.
- `src/gerar_eda.py` — generates CSVs + PNGs (run with `python src/gerar_eda.py` from project root, inside venv).
- `notebooks/01_exploracao.ipynb` — the notebook Caio opens to finish the analysis (has the 6 EDA questions to fill in).
- Outputs in `results/eda/`: `inventario_instancias.csv`, `resumo_por_classe_origem.csv`, `resumo_na_por_variavel.csv`, and `figuras/01..05*.png`.

**Key findings (current downloaded 3W version):**
- **Schema changed vs. old refs:** parquet has **29 columns** (not 10), index `timestamp` @1 Hz, plus `class` AND `state` (Int16); `<NA>` = unlabeled. `T-JUS-CKGL` no longer present.
- **Reliable core vars for slugging** (≈0.1% NaN in class 3, present in 106/106): `P-PDG`, `P-TPT`, `P-MON-CKP`, `T-TPT`, `T-JUS-CKP`. Class 0 has high NaN: P-MON-CKP 44.8%, T-JUS-CKP 49.3%, P-PDG 23.3%.
- **Counts:** class 0 = 594 REAL, **9 wells** (WELL-00001..08, 00019), mean 5.69 h. Class 3 = **32 REAL** (wells WELL-00001, WELL-00014) + **74 SIMULATED** (mean 16 h). Only 2 real wells have slugging → limits leave-one-well-out on real data.
- **⚠️ CRITICAL for prognosis:** **0 of 700** instances contain the transient label `103`. Class-3 files are all steady `3`; class-0 all `0`/NA. There is **no within-file normal→slugging onset** in this subset → the sliding-window "predict future slugging" framing must be reconsidered in Phase 3 (e.g., predict onset across whole-instance labels, or source transitions differently). Flag this to Caio.
- Normal (class 0) `P-TPT` looks quantized/stepwise → likely frozen-sensor artifacts (Phase 2 concern).

**Deep characterization report (2026-07-03):** `src/gerar_relatorio.py` → self-contained HTML at `results/reports/relatorio_caracterizacao.html` (child-friendly PT, 14 figures embedded base64, also in `results/reports/figs/`). Per-instance metrics saved to `results/eda/caracterizacao_instancias.csv`. Committed `2c0da34`, pushed.
- **Quantitative findings:** dominant slugging period **≈41 min** (via FFT); pressure oscillation amplitude & std far higher than normal (the "signature"); sensor propagation lag P-PDG→P-MON-CKP **≈226 s** (cross-correlation); a **5-min rolling-window CV already separates** normal vs slugging (validates sliding-window). Class 0 has notable missing/frozen data in P-MON-CKP & T-JUS-CKP.

**Bibliography grounding (2026-07-03):** read the 4 base PDFs in `PRH bolsa\Bibliografias` (see [tcc-bibliografia](../skills-pt/tcc-bibliografia/SKILL.md)). Key: Ian/Prof. Daniel (2024) uses the same 3W with Isolation Forest/OC-SVM/Dummy — **F1 baselines** IF 0.697, OC-SVM-RBF 0.546, Dummy 0.500 (Vargas IF 0.727; Junior IF 0.701); 180-obs window; tsfresh features; **discards classes 3 & 4** for lacking a normal period (confirms our label-103 finding). Silva et al. (2024) LOF on 3W 2.0, F1 0.951 avg (detection, all classes — not directly comparable). Tariq (2021) = ML-in-O&G review (generalization/overfitting/interpretability lessons). Report HTML now has section 9 (literature) + section 10 (progress log). Committed `19fa9fe`, pushed. **Note:** installed `pypdf` in venv for PDF text extraction (NOT in requirements.txt).

**New skills created (2026-07-03, PT in Obsidian + EN in .claude/skills):** [tcc-bibliografia](../skills-pt/tcc-bibliografia/SKILL.md) (bibliography knowledge) and [aprender-com-erros](../skills-pt/aprender-com-erros/SKILL.md) (learn-from-mistakes protocol). New error memory: [feedback-erros-a-evitar](feedback-erros-a-evitar.md).

**Deepened characterization report (2026-07-03, commit `64d2b10`):** added sections 10-14 to the HTML + figs f15-f21 + `results/eda/qualidade_por_variavel.csv`. Findings: slugging period **real ~45 min vs simulated ~40 min** (anchor look-back on real); real-data missing **~32%** / frozen **~17%** over the 7 Vargas vars present (≈ Ian's 29.45%/9.80%); benchmark variable-selection rule → **reliable class-3 vars: P-TPT (98%), P-PDG (90%), T-JUS-CKP (88%), P-MON-CKP (63%), T-TPT (56%)**; FFT ~41min peak confirmed (not a band artifact); both 3-min and 5-min detector windows separate normal vs slugging. Section 14 = ready-to-paste conclusions for the data-exploration write-up.

**Schedule dashboard (2026-07-03):** created `src/gerar_cronograma.py` → `results/cronograma.html` — data-driven roadmap panel (8 phases + subetapas, status done/doing/todo, overall progress, current focus). **Overall progress: 31% (14/45 subetapas).** Update it every deep-analysis milestone per [feedback-log-phase-progress](feedback-log-phase-progress.md).

**Report Parte 2 (2026-07-04, commit `6911af0`):** the caracterizacao report is **incremental** — never delete Part 1, only append dated Parts (in `montar_html`). Added P2.1 sample adequacy/overfitting (sliding window → **~161.8k slugging windows**, mild imbalance **~2.4:1 / 29% positives** — the count chart shows *instances*, not training samples), P2.2 why duration varies (real ~6h extraction vs simulated OLGA ~16h; longer instances dominate + within-instance autocorrelation → overfitting risk), P2.3 **slugging frequency per well (table)**. **CRITICAL finding: ~97% of real slugging comes from a SINGLE well (WELL-00014)**; WELL-00001 has 1 instance, others none → effectively 1 real slugging well = the key external-validity limitation. Mitigations: simulated data as diversity/pre-train, physical data augmentation, test on unseen well + report limitation. User principle: **std/noise is real — show it, never smooth to prettify**; avoid overfitting (split by well, early stopping, dropout, seeds, CI over runs).

**Overall status snapshot:** Phase 0 done; Phase 1 (EDA/characterization) mostly done — remaining: Caio's behavioral analysis in `01_exploracao.ipynb`, discard decisions, and the prognosis-design decision (label 103). Phases 2–8 not started.

**Next:** Caio fills the behavioral analysis in `01_exploracao.ipynb`; then decide discards and move to Phase 2 (Cleaning). Revisit the label-103 issue (prognosis design across whole instances) before Phase 3 windowing.

## Phases 2–8 — ⬜ not started

Cleaning → Windowing (most important, split by well) → Baseline (LSTM/XGBoost) → Optimization → Evaluation+lead-time → SHAP → Writing/Defense.
