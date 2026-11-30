---
name: feedback-erros-a-evitar
description: Log of concrete mistakes made on the TCC and the rules to avoid repeating them
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fc351289-3106-4221-9644-f63ed759e6f4
  modified: 2026-11-07T04:11:21.067Z
---

Running log of mistakes actually hit while working on Caio's Severe Slugging thesis, each with root cause and a prevention rule. Follow the protocol in the [aprender-com-erros](../skills-pt/aprender-com-erros/SKILL.md) skill: when a new mistake happens, add an entry here (and mirror to `the repo `docs/estado-do-projeto/` (TCC entries only)`). Re-read before running new code/experiments.

## Code / environment

1. **matplotlib boxplot `labels=` fails.** `Axes.boxplot(labels=...)` raises `TypeError` on matplotlib 3.11.
   - Root cause: the kwarg was renamed to `tick_labels=` (API change; the venv has matplotlib 3.11).
   - Rule: on matplotlib ≥3.9 use `tick_labels=`. When a kwarg errors, suspect a version API change before anything else — this venv is on bleeding-edge versions (numpy 2.5, pandas 3.0, matplotlib 3.11).

2. **`DataFrame.plot(kind="bar", color={dict})` is fragile.** Passing a dict keyed by column can misbehave depending on column order.
   - Rule: build an explicit color **list** ordered by the actual `df.columns` (`[cmap.get(c) for c in df.columns]`).

3. **PDF text couldn't be read (poppler/pdftoppm missing).** The Read tool can't render PDFs here.
   - Rule: extract text with `pypdf` inside the venv (`pip install pypdf`), dump per-PDF `.txt` to scratchpad, then read. Do NOT add pypdf to `requirements.txt` (utility only, not a modeling dep).

## Data

4. **Assumed the OLD 3W schema.** Reference docs described 10 columns incl. `T-JUS-CKGL`; the downloaded 3W actually has **29 columns**, index `timestamp` @1 Hz, `class` AND `state` (Int16), and **no `T-JUS-CKGL`**.
   - Root cause: trusting stale documentation instead of the real data.
   - Rule: **always inspect the real schema** (columns, dtypes, filename patterns, label values) before writing code that depends on them. See [tcc-progress-log](tcc-progress-log.md) for the confirmed schema.

## Interpretation

5. **Reported a negative propagation lag (-226 s).** Cross-correlation lag has a sign; a negative "atraso fundo→superfície" contradicts the physical framing.
   - Rule: sanity-check sign / unit / order of magnitude before presenting a number. Display the magnitude and state the meaning explicitly.

## Code / environment (cont.)

9. **`0.0 or np.nan` falsy trap → wrong "frozen sensor" chart.** In `gerar_relatorio.caracterizar()`, `round(100 * (frozen_fraction(s) or np.nan), 1)` turned every **not-frozen** instance (frozen=0.0, which is falsy in Python) into NaN. The class-mean then skipped those NaNs and averaged only the frozen>0 ones → the f04 chart showed **P-PDG ~100% frozen in class 3** when the truth is **~0.9%** (class 0 P-PDG is genuinely ~92% frozen: dead-at-0 downhole gauge in real normal wells).
   - Root cause: Python `0.0 or X == X`. Fix: `round(100*fz,1) if pd.notna(fz) else np.nan`.
   - Rule: never use `x or default` when `x` can legitimately be `0`/`0.0`/`False`. Caught by verifying a surprising chart against raw data instead of explaining it at face value — do this whenever a number contradicts something already observed (P-PDG had visibly oscillated in the pattern plot).
   - **Domain lesson:** P-PDG is dead-at-0 in most real NORMAL wells but alive in slugging (mostly simulated + WELL-00014) → using P-PDG as a feature risks learning data provenance (real×simulated), a leakage trap. P-PDG only trustworthy where it's alive.

## Interpretation (cont.)

10. **Log-scale boxplot silently dropped a dead sensor → misleading "empty Normal" box.** The f05 "assinatura" boxplot put P-PDG std on a log axis; P-PDG is dead (=0) in ~92% of real Normal wells → std=0 → `log(0)=-inf` → Normal box vanished, falsely implying P-PDG only varies in slugging. Caught by Caio noticing the empty box.
   - Rule: never compare, on a **log axis**, a variable that is **zero/constant in one class** — log erases the zeros. And don't compare a variable that is dead in one class vs alive in the other (provenance artifact). Fix: f05 now uses only the reliable pressures **P-TPT, P-MON-CKP** (alive in both). General lesson: the **level** overlaps between classes; **variability (std)** is what separates.

## EDA figure gotchas (audit 2026-07-04)

12. **Correlação "ecológica" (f13).** Concatenar amostras de vários poços para calcular a correlação mede a **covariação de NÍVEL entre poços**, não a dinâmica temporal dentro da instância — e deu o resultado ERRADO (contradizia a física). Fix: calcular a correlação **por instância** e depois promediar por classe. A versão corrigida revelou o certo: no slugging P-PDG↔P-TPT = 0,95.
   - Regra: nunca concatenar grupos (poços/instâncias) antes de correlacionar/agregar; calcule por unidade e depois agregue.

13. **Eixo/banda que ESCONDE o sinal (f09).** Plotar o espectro numa banda larga (até 120 ciclos/h) com normalização por curva escondeu o pico do slugging (~1,4 c/h), dando a falsa impressão de que o Normal tinha mais potência. Fix: zoom na faixa física do fenômeno (0–10 c/h).
   - Regra: enquadrar o eixo na região onde o sinal vive; desconfiar quando o gráfico "contradiz" a física conhecida.

14. **Lag de correlação cruzada em sinal PERIÓDICO (f12).** Para um sinal ~40 min, o lag da xcorr é ambíguo **módulo o período** (ex.: −226 s ≡ +2174 s) → não afirmar sentido/direção só com isso. Fix: apresentar |defasagem| com ressalva. (Reforça o erro #5.)
   - Regra: em sinal periódico, lag só é interpretável dentro de meia-período e sem afirmar direção.

## Git / accounts

11. **`git push` → "Repository not found" (era conta gh errada).** Há **duas contas** no `gh`: `CaioMoraes-enginer` (dona do repo do TCC) e `loomisdataanalysis` (Lomiens). Quando a conta **ativa** vira `loomisdataanalysis`, o push do repo TCC (privado) responde **404 "not found"** (GitHub esconde repo privado de quem não tem acesso).
   - Fix aplicado: `gh auth switch --user CaioMoraes-enginer` **+** helper local neste repo (`git config --local --add credential."https://github.com".helper "!gh auth git-credential"`) para autenticar via gh (conta ativa) sem tocar no global.
   - Regra: **antes de trabalhar/pushar no TCC, garantir que a conta gh ATIVA é `CaioMoraes-enginer`** (`gh auth status`); ao voltar pro Lomiens, `gh auth switch` para `loomisdataanalysis`. O credential do Windows pode cachear a conta antiga — o helper local via gh resolve.

## Methodology (grounded in bibliography — [tcc-bibliografia](../skills-pt/tcc-bibliografia/SKILL.md))

6. **Don't assume a within-file normal→slugging transition.** Class 3 files are labeled steady `3` only (0/700 have transient `103`). Ian/Daniel's TCC confirms the 3W benchmark **discards classes 3 and 4** for lacking a normal period.
   - Rule: design the slugging **prognosis** across whole instances (normal instances vs slugging instances), not from an intra-file onset. Resolve this before Phase 3 windowing.

7. **Don't compare F1 across 3W/library versions naively.** Ian/Daniel documented that scikit-learn updates and 3W version changes shift results.
   - Rule: when comparing to Vargas/Junior/Silva, always report the 3W version and library versions, and note the task differs (our prognosis vs their detection).

8. **Compared a literature metric over the wrong variable set.** Computed "real missing %" over all 18 sensor columns (→ 64%) and claimed it was "compatible" with Ian's 29.45% — which is measured over the 8 Vargas benchmark variables. Wrong basis, wrong claim. Caught by reading the rendered value.
   - Rule: to compare against a published number, replicate its **exact definition and variable/sample set**. Restricting to the 7 Vargas vars present gave ~32% (genuinely same order of magnitude). Always verify a rendered number before asserting agreement.

## Pré-processamento (cont.)

15. **`Series.interpolate(limit=n)` fabricou dado na borda de gaps longos/congelados (limpeza Fase 2).** Na limpeza, o passo de NaN usava `interpolate(method="time", limit=30, limit_area="inside")` achando que só preencheria gaps de até 30 s. Mas o `limit=n` do pandas preenche os **primeiros n pontos de QUALQUER buraco** — inclusive gaps longos e runs congelados recém-mascarados. Isso fabricou os primeiros ~30 s de cada gap longo/congelado, violando duas regras do dossiê ("gaps longos ficam NaN"; "congelados nunca são interpolados"). Medido: **39.150 pontos = 0,094%** de 41,7 M (pior em P-TPT/T-TPT classe 0 e P-MON-CKP simuladas). Achado numa auditoria que **verificou o dado, não o texto**, antes de janelar.
   - Root cause: semântica do `limit` do pandas ≠ "tamanho máximo do gap a preencher"; `limit` conta pontos preenchidos por buraco, não filtra o buraco pelo comprimento total.
   - Fix (verificado): função `interp_short_gaps()` — interpola tudo `inside` e **restaura NaN onde o run de NaN original > limite**, preenchendo só gaps com comprimento **total ≤ 30 s**. Re-rodado → **199/199 instâncias com padrão de NaN exato, 0 fabricados**, disponibilidade das variáveis inalterada.
   - Regra: para "preencher só gaps curtos", **filtrar pelo comprimento TOTAL do run de NaN** (interpola cheio e re-mascara os longos); nunca confiar no `limit=` do pandas como se fosse tamanho-de-gap. E sempre auditar a saída da limpeza contra a regra escrita antes de consumi-la a jusante.

16. **Estimativa de desbalanceamento apresentada como fato — e estava INVERTIDA.** A Parte 2 do relatório afirmou "~161,8k janelas de slugging, desbalanceamento ~2,4:1 a favor do Normal (~29% positivos)" como característica dos dados. Ao rodar o janelamento REAL (escopo WELL-00014+WELL-00001+sim, pós-limpeza, descartando janelas com NaN, stride 60 s), o quadro **inverteu**: razão Normal:Slugging ≈ **0,11:1** (slugging é ~9× maioria) e **87% do slugging é simulado**.
   - Root cause: a estimativa foi um cálculo de guardanapo sob premissas diferentes (provavelmente as 594 instâncias da classe 0 inteira, sem o corte de escopo, sem descarte de NaN, outro stride) — não o pipeline real.
   - Rule: **não apresentar contagem de amostras / balanço de classes como fato antes de rodar o janelamento no escopo final** (com limpeza + política de NaN + stride reais). Rotular números pré-pipeline como "estimativa grosseira" e reverificar depois de janelar. (Mesma família do erro #8: comparar/afirmar número sem replicar a definição exata.) Impacto de projeto: mudou a estratégia de split (real-no-teste) e o tratamento de desbalanceamento — ver dossiê `Fase 3` §3.5.

17. **Falso alarme: "contestei" o período de ~41 min recomputando com banda errada, sem reproduzir o método original.** Ao gerar uma figura de período pro pôster, recomputei o pico do FFT numa banda larga (até 120-180 min) e obti mediana 70-87 min, e cheguei a dizer que o "41 min" das nossas anotações estava errado. Caio me corrigiu ("olha as anotações"). Ao rodar a **função ORIGINAL** (`dominant_period_s`, banda física 1-60 min, em `gerar_relatorio.py`) sobre os mesmos dados brutos, deu **mediana 41 min (IQR 35-50)**, batendo com tudo. O que eu peguei na banda larga era um **envelope lento (~70 min)**, uma segunda escala de tempo, não a golfada.
   - Root cause: recomputei uma métrica JÁ VALIDADA com um método diferente (banda diferente + dados limpos com gaps) e tratei a divergência como "o original está errado", em vez de primeiro reproduzir o método original.
   - Regra: **antes de contestar um número já estabelecido/validado no projeto, reproduza o método ORIGINAL exatamente** (mesma função, banda, dados). Só depois, se ainda divergir, levantar a bandeira. Uma divergência de método não é prova de que o original errou. (Observação real e legítima: existe um envelope lento ~70 min além da golfada ~41 min = possível "duas escalas de tempo" para explorar no futuro, sem invalidar os 41 min.)

18. **O nº 17 estava errado: os 41 min ERAM a harmônica (tira-teima de 30/11/2026).** A função original reproduzida dá 41,3 min, mas a autocorrelação (independente de faixa) concorda com a FFT larga em 100% dos arquivos do WELL-00014 (≈ 80–89 min); em 55% a FFT estreita é exatamente a metade (harmônica de ciclo em dente de serra); a mediana 41 era puxada pelo simulado. O 'envelope ~70 min' era o próprio ciclo.
   - Regra: **escala/período se confirma com ≥ 2 métodos independentes** (FFT larga + autocorrelação + picos); nunca com faixa que exclui a resposta. Reproduzir o original é obrigatório mas não basta (só prova que foi calculado igual). Corrigir com transparência e errata (CIC).

## TCC (2026-11)

- **28/11/2026 (TCC, bibliografia):** levantei fontes da metodologia misturando documentação de software (scikit-learn, XGBoost), preprint, dissertação e cópia de artigo num site de curso (CMU), e disse que bastava. O Caio ficou muito bravo: TCC não pode ser oferecido com "link duvidoso". **Regra:** bibliografia do TCC = **só artigo revisado por pares ou livro acadêmico**, com DOI e link da editora (doi.org). Preprint só se não houver versão publicada (procurar a publicada: o "preprint" do Turan era um artigo IEEE PC 2021; a dissertação do Fernandes Jr tem artigo de 2024). Documentação e monografias ficam fora da lista principal. Acesso: aberto na editora, PDF na pasta Bibliografias, ou Periódicos CAPES com login UNESP. Nota canônica: repo `docs/dossie-metodologico/bibliografia-metodologia-fase-4.md`.
- **28/11/2026 (TCC, decidir pelo Caio):** apresentei o próximo passo como fato ("já com base no Marins, calcular...") e o Caio cortou: ele está no controle das decisões de metodologia. Na mesma explicação contei errado as estatísticas de oscilação (incluí Q3 − Q1, que não é uma das 9). **Regra:** explicar, mostrar opções com referência e deixar a escolha com ele; e conferir contagens e classificações contra a fonte antes de publicar.
