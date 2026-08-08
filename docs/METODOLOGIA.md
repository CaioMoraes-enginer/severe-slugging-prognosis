# Metodologia

## Pergunta experimental atual

Quais padroes temporais diferenciam operacao normal de Severe Slugging no 3W e como LSTM e XGBoost se
comparam quando a avaliacao final usa somente instancias reais?

O objetivo de longo prazo e antecipar a anomalia. Entretanto, nenhuma das 700 instancias inspecionadas
possui o rotulo transiente `103`. Por isso, a etapa executada usa rotulo por instancia (`0` ou `3`).

## Escopo dos dados

- 3W 2.0.0, amostragem de 1 Hz.
- Classe 0: operacao normal.
- Classe 3: Severe Slugging.
- Escopo limpo: 93 instancias normais reais, 32 instancias reais de slugging e 74 simuladas.
- WELL-00014: poco foco. WELL-00001: controle.

## Limpeza

1. Cada instancia permanece separada.
2. `P-PDG = 0` e tratado como sensor inativo, nao como pressao real.
3. Runs congelados com pelo menos 60 s sao convertidos para ausente.
4. Apenas gaps internos com comprimento total de ate 30 s sao interpolados.
5. Gaps longos e trechos congelados permanecem ausentes.
6. Nenhuma normalizacao e aplicada antes do split.

A implementacao foi auditada em 17/07/2026. Uma versao inicial de `pandas.interpolate(limit=30)`
preenchia bordas de gaps longos; a correcao foi reexecutada nas 199 instancias e resultou em zero pontos
fabricados.

## Selecao de features

O baseline utiliza `P-MON-CKP`, `P-TPT` e `T-JUS-CKP`. `T-TPT` sera avaliada por ablacao. `P-PDG` e
`ABER-CKP` foram excluidas porque a propria disponibilidade dessas variaveis e fortemente correlacionada
com a classe, o que permitiria ao modelo aprender proveniencia em vez da fisica do fenomeno.

## Janelamento executado

- Look-back: 1.800 amostras, equivalentes a 30 min.
- Stride: 60 s.
- Rotulo: classe da instancia.
- Seed: 42.
- Formato: `float32`, sem escala e sem NaN.

| Split | Janelas | Positivas | Origem |
|---|---:|---:|---|
| Treino | 79.021 | 93,6% | real + simulado |
| Validacao | 2.918 | 53,8% | 100% real |
| Teste | 2.873 | 43,4% | 100% real |

Todos os simulados e a unica instancia de slugging do WELL-00001 ficam no treino. Validacao e teste usam
instancias distintas do WELL-00014 e WELL-00001.

## Ablacoes pre-registradas para a Fase 4

- Normalizacao global ajustada no treino.
- Normalizacao por instancia.
- Normalizacao por poco, registrada como hipotese possivelmente inadequada pela estrutura dos dados.
- Duas features (`P-MON-CKP`, `T-JUS-CKP`) versus tres features (`+ P-TPT`).

## Avaliacao planejada

- Dummy baseline, XGBoost e LSTM.
- Precision, recall, F1 e PR-AUC.
- Multiplas sementes e variabilidade entre execucoes.
- SHAP somente depois de selecionar e validar o melhor modelo.
- Lead time apenas quando houver definicao e dado que sustentem a medida sem antecipacao artificial.

## Regras anti-vazamento

- Nunca dividir janelas da mesma instancia entre conjuntos.
- Ajustar transformacoes somente no treino.
- Nunca usar `class` ou `state` como feature.
- Nao usar a presenca de sensores como atalho de classe.
- Comparar literatura apenas informando versao do 3W, bibliotecas e diferencas de tarefa.
