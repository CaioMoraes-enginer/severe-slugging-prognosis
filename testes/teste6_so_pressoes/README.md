# Teste 6: comparativo completo 30 × 12 × 8 features (só pressões)

**Data:** 30/11/2026 · **Scripts:** [`preparar_dados_teste6.py`](preparar_dados_teste6.py) (etapa 1) e [`teste6.py`](teste6.py) (etapa 2) · **Resultados:** [`resultados_A_poco_novo.csv`](resultados_A_poco_novo.csv), [`resultados_B_temporal.csv`](resultados_B_temporal.csv), [`resultados_C_normais_novos.csv`](resultados_C_normais_novos.csv), [`resumo_C.csv`](resumo_C.csv), [`contagem_por_poco_2pressoes.csv`](contagem_por_poco_2pressoes.csv), [`figura_teste6.png`](figura_teste6.png), logs [`log_preparacao.txt`](log_preparacao.txt) e [`log_execucao.txt`](log_execucao.txt)

## Pergunta

Tirar a temperatura por completo piora o acerto? Ou só tira o atalho e ainda traz mais poços normais, já que 2 dos poços descartados no teste 4 só não têm a temperatura?

## As três versões

| Versão | Features | Sensores |
|---|---|---|
| 30 features | 10 estatísticas × 3 sensores | P-MON-CKP, P-TPT e T-JUS-CKP |
| 12 features | desvio, assimetria, curtose e amplitude × 3 sensores | os 3 (inclui a **oscilação** da temperatura, sem o nível) |
| **8 features** | desvio, assimetria, curtose e amplitude × 2 sensores | **só as pressões** (P-MON-CKP e P-TPT) |

**Base:** uma variável que reconhece o grupo vira atalho (Geirhos et al., 2020, p. 667; Roberts et al., 2017, p. 913 e 916), e a temperatura reconhece o poço (Parte 5 e teste 3).

## Etapa 1: poços normais extras exigindo só as pressões

Reaproveitei os arquivos limpos do teste 4. A janela passa a exigir só as 2 pressões sem falha.

| Poço | Arquivos com janela | Janelas | No teste 4 (3 sensores) |
|---|---|---|---|
| **WELL-00003** | 26 | 7.894 | não entrava |
| WELL-00004 | 12 | 1.791 | 1.791 |
| WELL-00005 | 81 | 13.731 | 12.600 |
| WELL-00006 | 69 | 8.399 | 7.997 |
| WELL-00007 | 2 | 300 | 300 |
| **WELL-00019** | 1 | 433 | não entrava |
| **Total** | 191 | **32.548** | 22.688 (4 poços) |

## Etapa 2: os mesmos desenhos dos testes 1, 5 e 4, com as três versões

### A) Teste 1 refeito: slugging em poço novo (WELL-00001)

| | 30 | 12 | 8 (só pressões) |
|---|---|---|---|
| F1 slugging | 0,599 | **0,942** | 0,924 |
| Recall | 0,427 | **0,891** | 0,870 |
| ROC-AUC | 0,944 | **0,990** | 0,989 |
| Falsos alarmes / slugging perdido | 0 / 189 | 0 / 36 | 4 / 43 |

### B) Teste 5 refeito: futuro dos mesmos poços

| | 30 | 12 | 8 (só pressões) |
|---|---|---|---|
| F1 slugging | **0,998** | 0,972 | 0,973 |
| Falsos alarmes (de 1.879) | **8** | 29 | 61 |
| Slugging perdido (de 2.474) | **0** | 106 | 72 |

### C) Teste 4 refeito: alarme falso em poço normal novo

Média do alarme falso entre os poços (fração das janelas normais com alarme):

| Cenário | Rodada | 30 | 12 | 8 (só pressões) |
|---|---|---|---|---|
| 4 poços | 0 (sem extras no treino) | 0,868 | 0,453 | 0,419 |
| 4 poços | deixa um poço de fora | 0,361 | **0,123** | 0,297 |
| 6 poços | 0 (sem extras no treino) | n/a | n/a | 0,530 |
| 6 poços | deixa um poço de fora | n/a | n/a | 0,298 |

Por poço, na rodada "deixa um poço de fora":

| Poço | 30 | 12 | 8 (4 poços) | 8 (6 poços) |
|---|---|---|---|---|
| WELL-00003 | n/a | n/a | n/a | **0,000** |
| WELL-00004 | 0,000 | 0,000 | 0,000 | 0,000 |
| WELL-00005 | 0,000 | **0,002** | 0,260 | 0,015 |
| WELL-00006 | 0,443 | **0,485** | 0,920 | 0,915 |
| WELL-00007 | 1,000 | 0,007 | 0,007 | 0,007 |
| WELL-00019 | n/a | n/a | n/a | 0,855 |

![figura](figura_teste6.png)

## Discussão (para o texto)

1. **Tirar a temperatura por completo não melhorou.**
   - Em poço novo de slugging (A) e no futuro do mesmo poço (B), a versão de 8 fica praticamente igual à de 12.
   - No alarme falso em poço normal novo (C), fica pior: 0,297 contra 0,123 nos mesmos 4 poços, e pior no WELL-00005 e no WELL-00006.
2. **O atalho é o nível da temperatura, não a oscilação dela.**
   - A versão de 12 já tira o nível (média, mediana, quartis, mínimo e máximo) e mantém só a oscilação da temperatura.
   - Essa oscilação ajuda a reconhecer que um poço é normal.
   - Conclusão: o que precisa sair é o nível, e a versão de 12 já faz isso.
3. **Mais poços ajudaram onde o poço novo se parece com os do treino.**
   - Com 6 poços, o WELL-00003 tem alarme falso zero e o WELL-00005 cai para 1,5%.
   - O WELL-00019 (1 arquivo) e o WELL-00006 continuam com muito alarme falso.
   - Nesses dois, a oscilação é muito pequena, e a forma (assimetria e curtose, que não dependem da escala) parece a do slugging. É o mesmo ponto levantado no teste 4.
4. **Resumo do teste:** o modelo de **12 features** continua o mais equilibrado entre poço novo e poço conhecido. A versão só com pressões não traz ganho que compense, mesmo recuperando 2 poços.

## Limitações

- Na versão de 8 com 6 poços, o WELL-00019 tem um único arquivo, e o WELL-00007 só 2.
- As versões de 30 e 12 rodam só nos 4 poços que têm os 3 sensores. Por isso a comparação justa entre elas e a de 8 é a linha "4 poços".
- Os pontos já levantados no teste 4 continuam valendo: a forma da oscilação engana em sinais quase parados, e o limiar de 0,5 não está calibrado para poços novos.
