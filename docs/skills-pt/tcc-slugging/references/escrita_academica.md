# Escrita Acadêmica — Padrão Português Técnico (UNESP/ABNT)

Referência para produzir texto que vai direto para a monografia. Use quando o usuário pedir para escrever qualquer trecho do TCC.

## Tom e voz

- **Terceira pessoa impessoal.** "Foi utilizado", "observa-se", "constata-se", "será apresentado". Nunca "eu fiz", "nós usamos", "vamos ver".
- **Sujeito indeterminado com pronome se** é aceito e recomendado: "utilizou-se o algoritmo", "verificou-se a hipótese".
- **Voz ativa quando possível.** "O modelo atingiu F1 de 0,72" > "Um F1 de 0,72 foi atingido pelo modelo".
- **Passado para descrever o que foi feito** (metodologia, resultados). **Presente para afirmações gerais** (contextualização, referencial teórico).

## Vocabulário

- Prefira **termos técnicos consolidados em português** quando existirem: "aprendizado de máquina" > "machine learning" (após primeira menção com equivalência); "conjunto de dados" > "dataset" (para textos formais).
- **Estrangeirismos** em itálico na primeira ocorrência: *sliding window*, *look-back*, *lead time*. Em ocorrências subsequentes, sem itálico.
- **Siglas:** defina na primeira ocorrência entre parênteses. Ex: "SHAP (SHapley Additive exPlanations)". Nas ocorrências seguintes, use apenas a sigla.
- **Não use** contrações informais nem coloquialismos: sem "pra", "dá pra", "vai dar", "beleza". Sem "óbvio", "claramente", "simplesmente".

## Palavras a evitar (deslize comum)

| Evitar | Preferir |
|--------|----------|
| "muito bom", "ruim" | "adequado", "insatisfatório", "aquém do esperado" |
| "a gente" | "o autor" ou terceira pessoa impessoal |
| "coisa", "algo" | especificar o referente |
| "achou" | "verificou-se", "constatou-se" |
| "vai" (futuro) | "será", "irá" |
| "porém" no meio de frase | "entretanto", "contudo" (início) |
| "então" ligando ideias | "portanto", "dessa forma", "assim" |
| "acaba sendo" | "resulta em", "constitui" |
| "meio que" | remover |
| "no fim das contas" | "por fim", "em síntese" |

## Estrutura de parágrafo

Padrão ABNT: cada parágrafo defende **uma ideia central**.

Estrutura recomendada:
1. **Frase-tópico** — enuncia a ideia.
2. **Desenvolvimento** — 2 a 5 frases com dados, exemplos, referências.
3. **Fechamento ou ligação** — sintetiza ou conecta ao próximo parágrafo.

Parágrafo muito curto (1-2 frases) indica ideia mal desenvolvida. Parágrafo muito longo (mais de 10 linhas) indica que há mais de uma ideia — dividir.

## Citações (padrão ABNT)

**Citação indireta** (paráfrase — preferir):
> Segundo Vargas (2019), o 3W dataset foi o primeiro conjunto público com instâncias reais de anomalias em poços de petróleo offshore.

**Citação com autor entre parênteses:**
> O 3W dataset é o primeiro conjunto público com instâncias reais de anomalias (VARGAS, 2019).

**Citação direta curta** (até 3 linhas — entre aspas, no corpo do texto):
> Vargas (2019, p. 42) afirma que "o desbalanceamento das classes é o principal desafio para modelos supervisionados neste domínio".

**Citação direta longa** (mais de 3 linhas — recuo de 4 cm, fonte menor, sem aspas):
> [Bloco recuado, fonte 10, espaçamento simples]

**Múltiplos autores:**
- Dois autores: (SILVA; SOUZA, 2020)
- Três ou mais: (SILVA et al., 2020) — nas citações no corpo do texto.
- Nas referências finais, listar todos os autores.

**Múltiplas obras na mesma citação:** (VARGAS, 2019; TARIQ et al., 2021).

## Estrutura de capítulos (referência)

Segue o padrão da monografia do TCC do Prof. Daniel (aprovada pela UNESP):

### Elementos pré-textuais
- Capa
- Folha de rosto
- Folha de aprovação
- Dedicatória (opcional)
- Agradecimentos
- Epígrafe (opcional)
- Resumo (250-500 palavras) + Palavras-chave (3-5)
- Abstract + Keywords
- Lista de ilustrações
- Lista de tabelas
- Lista de abreviaturas e siglas
- Lista de símbolos (opcional)
- Sumário

### Elementos textuais

**Capítulo 1 — Introdução**
- 1.1 Justificativa
- 1.2 Objetivos (geral e específicos)
- 1.3 Organização do trabalho

**Capítulo 2 — Elementos Contextuais** (ou "Revisão da Literatura")
- 2.1 Exploração de petróleo
  - 2.1.1 Poços marítimos surgentes
  - 2.1.2 Anomalias em poços — foco em Severe Slugging
- 2.2 O banco de dados 3W
  - 2.2.1 Estrutura geral
  - 2.2.2 Quantitativo de dados
- 2.3 Aprendizado de máquina
  - 2.3.1 LSTM (Redes Neurais Recorrentes)
  - 2.3.2 XGBoost (Gradient Boosting)
  - 2.3.3 SHAP e explicabilidade
  - 2.3.4 Métricas de desempenho

**Capítulo 3 — Metodologia**
- 3.1 Seleção das amostras
- 3.2 Pré-processamento
- 3.3 Janelamento temporal (sliding window)
- 3.4 Arquitetura dos modelos propostos
- 3.5 Estratégia de treinamento e validação
- 3.6 Métricas e explicabilidade

**Capítulo 4 — Resultados e Discussão**
- 4.1 Resultados dos modelos baseline
- 4.2 Otimização de hiperparâmetros
- 4.3 Avaliação de generalização
- 4.4 Análise de lead time
- 4.5 Explicabilidade com SHAP
- 4.6 Comparação com a literatura

**Capítulo 5 — Conclusão**
- 5.1 Considerações finais
- 5.2 Sugestões de trabalhos futuros

### Elementos pós-textuais
- Referências
- Apêndices (código-fonte relevante)
- Anexos (se houver)

## Formatação padrão UNESP (verificar guia oficial)

- Fonte: Arial ou Times New Roman, tamanho 12.
- Espaçamento: 1,5 entre linhas no corpo do texto; simples em citações longas, notas de rodapé, resumos.
- Margens: superior e esquerda 3 cm; inferior e direita 2 cm.
- Recuo de primeira linha: 1,25 cm ou 2 cm (verificar padrão UNESP em vigor).
- Numeração de páginas: canto superior direito, a partir da introdução.

## Objetivos — como redigir

**Objetivo geral** — um verbo no infinitivo no início:
> Desenvolver um modelo de aprendizado de máquina para o prognóstico de intermitência severa em poços de petróleo offshore.

**Objetivos específicos** — verbos no infinitivo, um por linha, começam com ações mensuráveis:
> - Analisar o conjunto de dados 3W...
> - Implementar as arquiteturas LSTM e XGBoost...
> - Aplicar a técnica de janelamento deslizante...
> - Comparar o desempenho dos modelos...
> - Interpretar as decisões do melhor modelo via SHAP...

## Resumo — como estruturar

Um único parágrafo (250-500 palavras) contendo, nesta ordem:

1. **Contextualização** (1-2 frases): importância do tema.
2. **Problema** (1 frase): qual gap o trabalho endereça.
3. **Objetivo** (1 frase): o que foi feito.
4. **Metodologia** (2-3 frases): dataset, modelos, técnicas principais.
5. **Resultados principais** (2-3 frases): números concretos.
6. **Conclusão** (1 frase): implicação principal.

**Palavras-chave:** 3 a 5 termos separados por ponto e vírgula, em ordem alfabética ou de importância. Ex: `Aprendizado de máquina; Detecção de anomalias; Monitoramento de poços de petróleo.`

## Tabelas e figuras (ABNT)

- **Título acima** da tabela/figura.
- **Fonte abaixo**, alinhada à esquerda, fonte menor (10 ou 11).
- Numeração sequencial por capítulo: "Tabela 3.1", "Figura 2.5".
- Referência no texto **antes** da apresentação: "conforme apresentado na Tabela 3.1..."
- Se autoria própria: `Fonte: Autoria própria.`

## Checklist antes de entregar um capítulo

- [ ] Terceira pessoa impessoal em todo o texto?
- [ ] Estrangeirismos em itálico na primeira ocorrência?
- [ ] Siglas definidas na primeira ocorrência?
- [ ] Toda afirmação técnica tem citação?
- [ ] Tabelas e figuras referenciadas no texto antes de aparecerem?
- [ ] Título de figuras e tabelas com formatação ABNT?
- [ ] Parágrafos com uma ideia central cada?
- [ ] Sem coloquialismos ou palavras vagas ("muito", "coisa", "algo")?
- [ ] Correção gramatical revisada?


## Relacionados

[bibliografia](bibliografia.md) · [metodologia_fases](metodologia_fases.md) · [dataset_3w](dataset_3w.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
