# Teste 2: o simulado ajuda ou atrapalha a reconhecer o slugging real?

**Data:** 30/11/2026 · **Script:** [`teste2.py`](teste2.py) · **Resultados:** [`resultados_por_rodada.csv`](resultados_por_rodada.csv), [`resumo.csv`](resumo.csv), [`rodada_well00001.csv`](rodada_well00001.csv), [`figura_teste2.png`](figura_teste2.png), [`log_execucao.txt`](log_execucao.txt)

## Pergunta

O treino é 84% simulado (OLGA), e o teste 3 mostrou que o simulado tem uma "cara" diferente do real. Ele ajuda ou atrapalha a reconhecer o slugging real?

## Base

O benchmark "Impacto dos simulados" de Vargas et al. (2019, seção 4.1, p. 7), criado pelos autores do 3W:

- **Regra 3:** deixar uma instância real de fora por rodada, com tantas rodadas quantas forem as instâncias reais. Em cada rodada, os pipelines têm treinos diferentes e exatamente o mesmo teste, com o mesmo número de amostras de cada rótulo.
- **Regra 4:** precisão, recall e F1 em cada rodada, com média e desvio entre rodadas; o F1 médio é a métrica principal.

Marins et al. (2021, p. 8) já viram um simulado falhar: a classe 8, sem real no treino, teve acurácia zero nos casos reais.

## Desenho (e as adaptações)

| | |
|---|---|
| **Rodadas** | 28, uma para cada arquivo real de slugging do treino e da validação originais: 27 do WELL-00014 e 1 do WELL-00001. O teste oficial não foi tocado. |
| **Teste de cada rodada** | O arquivo deixado de fora, mais o mesmo número de janelas normais sorteadas dos 13 arquivos normais do WELL-00001 que ficam fora de todos os treinos. |
| **P1, só real** | Normais do WELL-00001 e slugging real, menos o arquivo de fora. |
| **P2, só simulado** | Normais do WELL-00001 e slugging simulado. |
| **P4, real + simulado** | Normais do WELL-00001, slugging real menos o arquivo de fora, e simulado. É o treino atual do TCC. |
| **Modelo** | O mesmo XGBoost dos outros testes, em duas versões (30 e 12 features). São 114 treinos. |

**Adaptações em relação ao Vargas:**
1. O benchmark foi definido para os eventos 1 e 7, os únicos com as três origens. A classe 3 não tem caso desenhado, então ficam os pipelines 1, 2 e 4.
2. As instâncias reais de slugging não têm período normal. Por isso, o lado normal do teste vem de arquivos normais do WELL-00001 reservados.

## Resultado (média ± desvio das 28 rodadas)

| Versão | Pipeline | F1 | Recall | ROC-AUC | Rodadas com F1 < 0,9 |
|---|---|---|---|---|---|
| 12 features | P1 só real | 0,990 ± 0,022 | 0,982 | 0,999 | 0 |
| 12 features | P2 só simulado | 0,908 ± 0,233 | 0,884 | 0,996 | **5** |
| 12 features | P4 real + simulado | **0,991 ± 0,030** | 0,983 | 1,000 | 1 |
| 30 features | P1 só real | 0,964 ± 0,189 | 0,964 | 0,999 | 1 |
| 30 features | P2 só simulado | 0,985 ± 0,081 | 0,979 | 0,998 | 1 |
| 30 features | P4 real + simulado | 0,984 ± 0,083 | 0,978 | 0,998 | 1 |

A precisão foi 1,000 em todos os casos, exceto 30 features com P1 (0,964).

**A rodada que importa: o arquivo do WELL-00001**, o único poço do teste em que o modelo não viu outro slugging:

| Pipeline | F1 (12 features) | F1 (30 features) |
|---|---|---|
| P1 só real | 0,934 | **0,000** |
| P2 só simulado | 0,791 | 0,571 |
| P4 real + simulado | **0,941** | 0,559 |

![figura](figura_teste2.png)

## Discussão (para o texto)

1. **Nas rodadas do WELL-00014, tudo vai bem.** É o mesmo poço do treino, e o lado normal é sempre o WELL-00001 (classe = poço de novo). Daí os F1 perto de 0,99.
2. **O caso decisivo é o poço novo (WELL-00001).**
   - O modelo de 30 features treinado só com real (P1) **não reconhece nenhuma janela**: F1 = 0. Ele aprendeu que "slugging é o WELL-00014".
   - O simulado melhora isso (0 → 0,56), porque traz outros níveis de temperatura e pressão e quebra parte do atalho. Mas não resolve.
   - O modelo de 12 features reconhece o poço novo com ou sem simulado (0,93 a 0,94).
3. **Só com simulado (P2), o modelo de 12 falha em 5 de 28 rodadas**, justamente nos arquivos de slugging fraco do WELL-00014 (28/10/2017, os mesmos do teste 5) e no poço novo. O simulado sozinho não basta, o que confirma o resultado negativo de Marins et al. (2021, p. 8) e a diferença física vista no teste 3 (no OLGA, a P-MON-CKP quase não oscila).
4. **Juntar o simulado ao real (P4) praticamente não muda o modelo de 12** (0,990 → 0,991; no poço novo, 0,934 → 0,941). O simulado é dispensável para ele, mas também não atrapalha.
5. **Resumo do teste:** o dado real vale mais que o simulado. O simulado só "ajuda" o modelo de 30 a disfarçar o atalho de nível.

## Limitações

- O lado normal é sempre o WELL-00001, então as 27 rodadas do WELL-00014 têm a pista do poço.
- Só uma rodada é de poço novo (um arquivo, cerca de 12 janelas independentes).
- As rodadas não são independentes entre si: o treino muda pouco de uma para outra.
