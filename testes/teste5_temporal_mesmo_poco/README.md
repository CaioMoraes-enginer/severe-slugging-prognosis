# Teste 5: treinar com o passado, testar no futuro dos mesmos poços

**Data:** 30/11/2026 · **Script:** [`teste5.py`](teste5.py) · **Resultados:** [`resultados.csv`](resultados.csv), [`divisao_temporal.csv`](divisao_temporal.csv), [`probabilidades.csv`](probabilidades.csv), [`erros_por_arquivo.csv`](erros_por_arquivo.csv), [`figura_teste5.png`](figura_teste5.png), [`log_execucao.txt`](log_execucao.txt)

## Pergunta

Para o caso de uso "monitorar os poços que já temos": treinando com os arquivos mais antigos de cada poço, o modelo acerta os arquivos mais recentes dos mesmos poços?

## Por que este teste

- **Saeb et al. (2017, p. 2):** para prognóstico do mesmo sujeito no futuro, a validação deve separar pelo tempo, dentro do mesmo sujeito.
- **Roberts et al. (2017, p. 917):** para prever no tempo, usar blocos de tempo contíguo.

A divisão original (70/15/15 por arquivo, sorteada) mistura passado e futuro.

## Desenho

| | |
|---|---|
| **Dados** | Arquivos reais do treino e da validação originais. O teste oficial não foi tocado. |
| **Divisão** | Em cada grupo (poço × classe), os **70% mais antigos treinam** e os **30% mais recentes testam**. A data vem do nome do arquivo. O simulado, que não tem data, vai sempre para o treino. |
| **Treino** | WELL-00001 normal de 01/02 a 23/08/2017 (54 arquivos); WELL-00014 slugging de 17/09 a 25/09/2017 (19 arquivos); o slugging do WELL-00001 (20/03/2017); e o simulado. São 77.586 janelas. |
| **Teste** | WELL-00001 normal de 23/08 a 28/08/2017 (23 arquivos) e WELL-00014 slugging de 25/09 a 28/10/2017 (8 arquivos). São 4.353 janelas: 1.879 normais e 2.474 de slugging. |
| **Modelo** | O mesmo XGBoost dos outros testes, em duas versões, mais o dummy. |

## Resultado

| | Dummy | XGBoost 30 | XGBoost 12 (oscilação) |
|---|---|---|---|
| F1 slugging | 0,725 | **0,998** | 0,972 |
| F1 macro | 0,362 | **0,998** | 0,969 |
| PR-AUC | 0,568 | **1,000** | 0,998 |
| ROC-AUC | 0,500 | **1,000** | 0,997 |
| Recall | 1,000 | **1,000** | 0,957 |
| Falsos alarmes (de 1.879) | 1.879 | **8** | 29 |
| Slugging perdido (de 2.474) | 0 | **0** | 106 |

**Onde o modelo de 12 erra** (`erros_por_arquivo.csv`):

| Arquivo | Classe | Erros (30) | Erros (12) | Oscilação do arquivo (mediana) |
|---|---|---|---|---|
| WELL-00014, 28/10/2017 07h | slugging | 0 | **99** | desvio da P-TPT de **68 kPa** (típico do WELL-00014: 419 kPa) |
| WELL-00014, 28/10/2017 12h | slugging | 0 | 7 | desvio da P-TPT de 111 kPa |
| WELL-00001, 25/08/2017 16h | normal | 8 | 28 | desvio da P-MON-CKP de **186 kPa** (típico do normal: 35 kPa) |
| WELL-00001, 27/08/2017 03h | normal | 0 | 1 | |

![figura](figura_teste5.png)

## Discussão (para o texto)

1. **No monitoramento do mesmo poço, os dois modelos vão muito bem**, e o de 30 features fica um pouco acima do de 12 (F1 de 0,998 contra 0,972).
2. **A vantagem do modelo de 30 aqui vem justamente da identidade do poço.** No teste, todo normal é do WELL-00001 e todo slugging é do WELL-00014. O modelo de 30 acerta o slugging "fraco" de 28/10 porque reconhece o WELL-00014 pelo nível, não pela oscilação. Num poço monitorado isso pode até funcionar, mas só enquanto o poço não muda de regime. E não temos nenhum dado do WELL-00014 em operação normal para saber se ele daria alarme falso nesse caso.
3. **Os erros do modelo de 12 têm explicação física.**
   - O arquivo de 28/10 às 7h é um slugging fraco, com 1/6 da oscilação típica, talvez o fim do episódio.
   - O arquivo normal de 25/08 tem a pressão a montante do choke oscilando 5 vezes mais que o normal típico.
   - O modelo erra onde a física fica ambígua, e não por causa de um atalho.
4. **Juntando com o teste 1, aparece a troca:**
   - no mesmo poço (teste 5), o nível ajuda um pouco (+0,03 de F1);
   - em poço novo (teste 1), o nível atrapalha muito (recall cai de 0,89 para 0,43).

   Para um alerta que precisa servir nos dois casos, o modelo de 12 é o mais seguro.

## Limitações

- O teste do WELL-00001 normal cobre só 5 dias (23 a 28/08/2017), e o do WELL-00014, cerca de um mês.
- Classe = poço continua no teste: o caso de uso "mesmo poço" não remove essa pista.
- Uma divisão temporal só, sem repetição. É um estudo, não uma estimativa com intervalo.
