---
name: feedback-metodo-na-revisao
description: TCC - every named method used (bootstrap, one-SE rule, PR-AUC...) must be explained and referenced in the literature review (cap. 2) before the methodology uses it
metadata:
  type: feedback
---

Caio (02/12/2026): a strong literature review is what makes the work coherent. Any method with a proper name used in a test or decision (e.g. bootstrap, regra do um erro-padrão, separação × limiar) must have a paragraph in chapter 2 of the roteiro (`src/gerar_roteiro.py`) explaining it with reference and page. The chain in the text is: review explains the method → methodology says how it was applied → results show the figure → conclusion/premise follows from the method.

**Why:** he wants each decision traceable to the bibliography, never "eu acho".
**How to apply:** when a new method enters the pipeline, add the review paragraph (cap. 2) + method paragraph (cap. 3) + result paragraph (cap. 4) in the same session. Related: [feedback-metodologia-com-referencia](feedback-metodologia-com-referencia.md), [feedback-figuras-explicativas](feedback-figuras-explicativas.md).
