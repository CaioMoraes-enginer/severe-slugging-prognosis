---
name: feedback-codigo-comentado
description: Standing rule — every code block sent to Caio must have EVERY line commented
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 09549d95-8c7c-4936-8d20-fddea036b569
---

When sending ANY code block to Caio (TCC or otherwise), comment **absolutely every line** — not just the tricky ones. Each line gets an inline comment (in Portuguese) explaining what it does and, where relevant, the reasoning.

**Why:** Caio is building the project **manually** in VS Code to learn, not to copy-paste. Line-by-line comments let him understand the logic behind each statement and retain it. He asked for this explicitly (2026-07-18).

**How to apply:** every line of every code snippet carries a comment. Keep comments concise and aligned. Prefer inline (`# ...`) comments; for a line whose "why" needs more, add a short comment above it. Language of the comments = Portuguese (his repo/working language). Complements the mentoring style used in [tcc-slugging](../skills-pt/tcc-slugging/SKILL.md).

**Reforço (Caio, 01/12/2026):** "sempre scripts bem comentados... comentários para divisão de blocos e todas as linhas com explicação do que faz". Vale para TODO script do repositório (src/, testes/, bibliografia/), não só para blocos enviados no chat. Antes de cada commit, fazer a verificação automática: toda linha de código não vazia (fora de docstring) tem `#` com explicação, inclusive a PRIMEIRA linha de comandos que continuam na linha de baixo.
