---
name: reference-acesso-artigos-unesp
description: "How Claude reads paywalled TCC articles: Caio's UNESP login lives as a session in the built-in browser (ScienceDirect), never as a stored password"
metadata:
  node_type: memory
  type: reference
  originSessionId: 09549d95-8c7c-4936-8d20-fddea036b569
  modified: 2026-11-28T15:55:13.481Z
---

Caio logs in **himself** on ScienceDirect via "Sign in via your institution" → UNESP (CAFe) in the **built-in browser pane** (`mcp__Claude_Browser__*`). The session persists there, so Claude can open Elsevier articles by DOI (`https://doi.org/10.1016/...` → ScienceDirect full text) and read them with `javascript_tool` (`#body` innerText). First set up 2026-11-28; worked for JPSE, IPM (full text).

- Never type or store his password; when the session expires, tell him to log in again in the pane.
- Ask before downloading PDFs to disk; reading on screen is fine.
- Only Elsevier is covered. `cell.com` (Patterns) shows a Cloudflare bot-check (403): don't bypass, read the PMC copy instead. Non-Elsevier paywalled (IEEE, MIT Press, Wiley): use the authors' own version or Google Scholar.
- Bibliography rules: [feedback-erros-a-evitar](feedback-erros-a-evitar.md) (only peer-reviewed articles/books with DOI). Canonical list: repo `docs/dossie-metodologico/bibliografia-metodologia-fase-4.md`.
