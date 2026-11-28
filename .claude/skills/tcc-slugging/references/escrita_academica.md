# Academic Writing — Technical Portuguese Standard (UNESP/ABNT)

Reference for producing text that goes straight into the monograph. Use it when the user asks to write any part of the thesis. The monograph is written in **Portuguese**, so the examples below are kept in Portuguese on purpose.

## Tone and voice

- **Impersonal third person.** "Foi utilizado", "observa-se", "constata-se", "será apresentado". Never "eu fiz", "nós usamos", "vamos ver".
- **Indeterminate subject with the pronoun `se`** is accepted and recommended: "utilizou-se o algoritmo", "verificou-se a hipótese".
- **Active voice when possible.** "O modelo atingiu F1 de 0,72" > "Um F1 de 0,72 foi atingido pelo modelo".
- **Past tense to describe what was done** (methodology, results). **Present tense for general statements** (contextualization, theoretical background).

## Vocabulary

- Prefer **technical terms established in Portuguese** when they exist: "aprendizado de máquina" > "machine learning" (after the first mention with the equivalence); "conjunto de dados" > "dataset" (for formal text).
- **Foreign terms** in italics on first occurrence: *sliding window*, *look-back*, *lead time*. In subsequent occurrences, no italics.
- **Acronyms:** define on first occurrence in parentheses. E.g., "SHAP (SHapley Additive exPlanations)". In later occurrences, use only the acronym.
- **Do not use** informal contractions or colloquialisms: no "pra", "dá pra", "vai dar", "beleza". No "óbvio", "claramente", "simplesmente".

## Words to avoid (common slip)

| Avoid | Prefer |
|-------|--------|
| "muito bom", "ruim" | "adequado", "insatisfatório", "aquém do esperado" |
| "a gente" | "o autor" or impersonal third person |
| "coisa", "algo" | specify the referent |
| "achou" | "verificou-se", "constatou-se" |
| "vai" (future) | "será", "irá" |
| "porém" mid-sentence | "entretanto", "contudo" (at the start) |
| "então" linking ideas | "portanto", "dessa forma", "assim" |
| "acaba sendo" | "resulta em", "constitui" |
| "meio que" | remove |
| "no fim das contas" | "por fim", "em síntese" |

## Paragraph structure

ABNT standard: each paragraph defends **one central idea**.

Recommended structure:
1. **Topic sentence** — states the idea.
2. **Development** — 2 to 5 sentences with data, examples, references.
3. **Closing or link** — synthesizes or connects to the next paragraph.

A very short paragraph (1-2 sentences) indicates a poorly developed idea. A very long paragraph (more than 10 lines) indicates more than one idea — split it.

## Citations (ABNT standard)

**Indirect citation** (paraphrase — prefer this):
> Segundo Vargas (2019), o 3W dataset foi o primeiro conjunto público com instâncias reais de anomalias em poços de petróleo offshore.

**Citation with author in parentheses:**
> O 3W dataset é o primeiro conjunto público com instâncias reais de anomalias (VARGAS, 2019).

**Short direct citation** (up to 3 lines — in quotes, within the body text):
> Vargas (2019, p. 42) afirma que "o desbalanceamento das classes é o principal desafio para modelos supervisionados neste domínio".

**Long direct citation** (more than 3 lines — 4 cm indent, smaller font, no quotes):
> [Indented block, font size 10, single spacing]

**Multiple authors:**
- Two authors: (SILVA; SOUZA, 2020)
- Three or more: (SILVA et al., 2020) — in in-text citations.
- In the final references, list all authors.

**Multiple works in the same citation:** (VARGAS, 2019; TARIQ et al., 2021).

## Chapter structure (reference)

Follows the standard of Prof. Daniel's thesis (approved by UNESP):

### Pre-textual elements
- Cover
- Title page
- Approval page
- Dedication (optional)
- Acknowledgments
- Epigraph (optional)
- Abstract in Portuguese (Resumo, 250-500 words) + Keywords (3-5)
- Abstract in English + Keywords
- List of illustrations
- List of tables
- List of abbreviations and acronyms
- List of symbols (optional)
- Table of contents

### Textual elements

**Chapter 1 — Introduction**
- 1.1 Justification
- 1.2 Objectives (general and specific)
- 1.3 Organization of the work

**Chapter 2 — Contextual Elements** (or "Literature Review")
- 2.1 Oil exploration
  - 2.1.1 Offshore flowing wells
  - 2.1.2 Well anomalies — focus on Severe Slugging
- 2.2 The 3W database
  - 2.2.1 General structure
  - 2.2.2 Data counts
- 2.3 Machine learning
  - 2.3.1 LSTM (Recurrent Neural Networks)
  - 2.3.2 XGBoost (Gradient Boosting)
  - 2.3.3 SHAP and explainability
  - 2.3.4 Performance metrics

**Chapter 3 — Methodology**
- 3.1 Sample selection
- 3.2 Preprocessing
- 3.3 Temporal windowing (sliding window)
- 3.4 Architecture of the proposed models
- 3.5 Training and validation strategy
- 3.6 Metrics and explainability

**Chapter 4 — Results and Discussion**
- 4.1 Baseline model results
- 4.2 Hyperparameter optimization
- 4.3 Generalization evaluation
- 4.4 Lead time analysis
- 4.5 Explainability with SHAP
- 4.6 Comparison with the literature

**Chapter 5 — Conclusion**
- 5.1 Final considerations
- 5.2 Suggestions for future work

### Post-textual elements
- References
- Appendices (relevant source code)
- Annexes (if any)

## UNESP standard formatting (check the official guide)

- Font: Arial or Times New Roman, size 12.
- Spacing: 1.5 between lines in the body text; single in long citations, footnotes, abstracts.
- Margins: top and left 3 cm; bottom and right 2 cm.
- First-line indent: 1.25 cm or 2 cm (check the UNESP standard in force).
- Page numbering: top right corner, starting from the introduction.

## Objectives — how to write

**General objective** — an infinitive verb at the start:
> Desenvolver um modelo de aprendizado de máquina para o prognóstico de intermitência severa em poços de petróleo offshore.

**Specific objectives** — infinitive verbs, one per line, starting with measurable actions:
> - Analisar o conjunto de dados 3W...
> - Implementar as arquiteturas LSTM e XGBoost...
> - Aplicar a técnica de janelamento deslizante...
> - Comparar o desempenho dos modelos...
> - Interpretar as decisões do melhor modelo via SHAP...

## Abstract (Resumo) — how to structure

A single paragraph (250-500 words) containing, in this order:

1. **Contextualization** (1-2 sentences): the importance of the topic.
2. **Problem** (1 sentence): which gap the work addresses.
3. **Objective** (1 sentence): what was done.
4. **Methodology** (2-3 sentences): dataset, models, main techniques.
5. **Main results** (2-3 sentences): concrete numbers.
6. **Conclusion** (1 sentence): the main implication.

**Keywords:** 3 to 5 terms separated by semicolons, in alphabetical or importance order. E.g.: `Aprendizado de máquina; Detecção de anomalias; Monitoramento de poços de petróleo.`

## Tables and figures (ABNT)

- **Title above** the table/figure.
- **Source below**, left-aligned, smaller font (10 or 11).
- Sequential numbering per chapter: "Tabela 3.1", "Figura 2.5".
- Reference in the text **before** the presentation: "conforme apresentado na Tabela 3.1..."
- If own authorship: `Fonte: Autoria própria.`

## Checklist before submitting a chapter

- [ ] Impersonal third person throughout?
- [ ] Foreign terms in italics on first occurrence?
- [ ] Acronyms defined on first occurrence?
- [ ] Every technical claim has a citation?
- [ ] Tables and figures referenced in the text before they appear?
- [ ] Figure and table titles in ABNT formatting?
- [ ] Paragraphs with one central idea each?
- [ ] No colloquialisms or vague words ("muito", "coisa", "algo")?
- [ ] Grammar reviewed?
