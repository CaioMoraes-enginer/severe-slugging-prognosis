---
name: feedback-docling-para-pdf
description: "Every TCC bibliography PDF is inspected with Docling, read IN FULL for the stage, hunting details (parameters, indices, failed settings)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 09549d95-8c7c-4936-8d20-fddea036b569
  modified: 2026-11-30T17:27:23.307Z
---

**Rule (Caio, 2026-11-30):** from now on, every bibliography PDF used in a TCC stage is inspected with **Docling** (IBM `docling`, installed in `C:\Users\caiol\.venvs\docling`, script pattern in the scratchpad `docling_repasse*.py`), not with pypdf or the plain Read tool. Read the whole relevant text, not keyword hits.

**Why:** pypdf extraction scrambled symbols and tables and I only read keyword hits. The Docling pass of Efron & Tibshirani 1986 found p. 62–63 (resample each group separately), which removed the need for Davison & Hinkley. The Docling pass of Moreno-Torres 2012 found the Y→X condition, the cost-sensitive link (p. 523) and the MARC/MNAR distinction (p. 527). Caio: "eu preciso que vocês saibam no detalhe... às vezes é um índice, às vezes é um parâmetro, às vezes é uma conclusão de um parâmetro que deu errado, que a gente poderia tirar essa conclusão para a gente também."

**How to apply:**
- Run Docling: `DocumentConverter().convert(path, page_range=...)` → markdown with page-break markers, so pages can be cited. Use OCR for scanned PDFs and `page_range` for books.
- Read the stage-relevant text completely.
- Extract the exact parameters and values, table numbers, experimental conditions (data type, metric, software version), and results that went wrong or limitations we can reuse as our own conclusions.
- Record them with page in the fichamento.
- For figures and tables that matter, confirm against the page image.
- Related: [feedback-metodologia-com-referencia](feedback-metodologia-com-referencia.md), [reference-acesso-artigos-unesp](reference-acesso-artigos-unesp.md).
