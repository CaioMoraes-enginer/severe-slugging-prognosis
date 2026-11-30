---
name: tcc-caminhos
description: Mapa de caminhos e regra de ONDE LER no TCC do Caio Leandro de Moraes (Prognóstico de Severe Slugging). Usar sempre que precisar localizar ou ler algo do projeto: texto LaTeX, código, dataset 3W, dossiê metodológico ou o roteiro. É o "GPS" dos arquivos; complementa a skill tcc-slugging.
---

# Caminhos do TCC — mapa e regra de leitura

> **Desde 28/11/2026 o repositório do GitHub é a fonte única de tudo.** O cofre do Obsidian foi aposentado e todo o conteúdo dele está no repo.
> Repo: `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial\Projeto\algoritmo`
> GitHub: https://github.com/CaioMoraes-enginer/severe-slugging-prognosis (público, branch `master`)

## Regra de leitura
- **"Onde estamos / o que vem agora"** → `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (painel "Onde estamos", gerado por `src/gerar_cronograma.py`).
- **"Por que / como foi decidido"** → `docs/dossie-metodologico/` (uma nota por fase + bibliografia).
- **"Regras e histórico do trabalho"** → `docs/estado-do-projeto/` (espelho da memória do Claude: progresso, regras, erros a evitar).
- **"Código / dados / resultados"** → `src/`, `notebooks/`, `data/`, `results/`.
- **Texto da monografia** → `Texto_TCC` (fora do repo) e Overleaf (Latex UNESP, projeto TCC_Texto_Overleaf).

## Mapa do repo
| Caminho | O que é |
|---|---|
| `docs/README.md` | Índice de toda a documentação |
| `docs/briefing-mestre.md` | Documento-âncora do Caio |
| `docs/dossie-metodologico/` | Dossiê metodológico: fases 0 a 3 + bibliografia (artigos revisados por pares) |
| `docs/estado-do-projeto/` | Espelho da memória (progresso, regras, erros) |
| `docs/skills-pt/` | Versão em português das skills (editada pelo Caio) |
| `docs/saga-de-theo.md`, `docs/mapa-do-conhecimento.md` | História lúdica do TCC e mapa do conhecimento |
| `.claude/skills/` | Skills em inglês que o Claude Code usa |
| `src/`, `notebooks/` | Scripts e notebooks (01 exploração, 02 limpeza, 04 baseline) |
| `data/raw/3W/dataset/{0,3}` | Dataset 3W (classes 0 e 3); `data/` fica fora do git |
| `data/processed/janelas_L1800_s60_3feat/` | Janelas da Fase 3 |
| `00_GUIAS_DO_TCC/` | **Os 4 guias (comece por aqui):** 1 progresso, 2 discussões e resultados, 3 roteiro do texto, 4 decisões e justificativas |
| `results/` | CSVs da EDA e figuras (`results/reports/figs/`, índice no LEIA-ME.md) |

## Onde salvar coisa nova
Texto → `Texto_TCC`/Overleaf · código → `src/` · análises → `notebooks/` · decisões e porquês → `docs/dossie-metodologico/` · regras/progresso → memória + `docs/estado-do-projeto/`. Sempre commit e push (como Caio).
