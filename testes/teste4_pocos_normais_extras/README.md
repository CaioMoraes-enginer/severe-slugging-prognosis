# Teste 4: normal de um poço novo, deixando um poço de fora

**Data:** 30/11/2026 · **Scripts:** [`preparar_dados_teste4.py`](preparar_dados_teste4.py) (etapa 1) e [`teste4.py`](teste4.py) (etapa 2) · **Resultados:** [`resultados_por_poco.csv`](resultados_por_poco.csv), [`resumo.csv`](resumo.csv), [`contagem_por_poco.csv`](contagem_por_poco.csv), [`sumario_limpeza_teste4.csv`](sumario_limpeza_teste4.csv), [`figura_teste4.png`](figura_teste4.png), logs [`log_preparacao.txt`](log_preparacao.txt) e [`log_execucao.txt`](log_execucao.txt)

## Pergunta

Num poço normal que o modelo nunca viu, ele dá alarme falso? E ter outros poços normais no treino ajuda?

## Por que este teste

Na Fase 2, o escopo ficou restrito ao WELL-00014 (foco) e ao WELL-00001 (controle). Por isso, todo o normal do treino vem de **um poço só**. Para usar o alerta em poços novos, é preciso deixar o poço inteiro de fora:
- Roberts et al. (2017, p. 916, 917 e 924);
- Saeb et al. (2017, p. 2);
- Leinonen et al. (2024, p. 1).

O 3W tem normal real de mais 8 poços (501 arquivos), que trouxemos de volta só para este teste.

## Etapa 1: preparar os poços extras (mesmo tratamento do pipeline oficial)

O script `preparar_dados_teste4.py` aplica a limpeza da Fase 2, o janelamento da Fase 3 (30 min, passo de 60 s, sem NaN) e as 30 features da Fase 4. A saída vai para pastas próprias (`data/interim/teste4_limpo/` e `data/processed/teste4_normais_extras_features.parquet`), e o pipeline oficial não é alterado.

| Poço | Arquivos no 3W | Arquivos com janela | Janelas | Por que não deu janela |
|---|---|---|---|---|
| WELL-00002 | 209 | 0 | 0 | não registra P-MON-CKP nem T-JUS-CKP |
| WELL-00003 | 26 | 0 | 0 | não registra T-JUS-CKP |
| **WELL-00004** | 12 | 12 | 1.791 | |
| **WELL-00005** | 81 | 79 | 12.600 | |
| **WELL-00006** | 113 | 68 | 7.997 | P-TPT congelado em parte dos arquivos |
| **WELL-00007** | 2 | 2 | 300 | |
| WELL-00008 | 57 | 0 | 0 | não registra P-TPT, P-MON-CKP nem T-JUS-CKP |
| WELL-00019 | 1 | 0 | 0 | não registra T-JUS-CKP |

Ficam **4 poços normais novos, com 22.688 janelas**. Os outros 4 caem por falta de algum dos 3 sensores, uma consequência da decisão de usar P-MON-CKP, P-TPT e T-JUS-CKP.

## Etapa 2: desenho

| | |
|---|---|
| **Rodada 0 (referência)** | Treino original, com normal só do WELL-00001, testado em cada poço novo. |
| **Deixa um poço de fora** | Treino original mais os outros 3 poços extras; testa no poço deixado de fora. |
| **Medida (a)** | Só o poço novo, todo normal: **fração de janelas com alarme falso**. |
| **Medida (b)** | Poço novo mais o slugging da validação original (WELL-00014, fora de todos os treinos), no mesmo número de janelas: F1, recall e ROC-AUC. |
| **Modelo** | O mesmo XGBoost dos outros testes, em duas versões. O teste oficial não foi tocado. |

## Resultado

**Alarme falso em cada poço normal nunca visto** (fração das janelas normais):

| Poço novo | Rodada 0: 30 feat. | Rodada 0: 12 feat. | Deixa um de fora: 30 feat. | Deixa um de fora: 12 feat. |
|---|---|---|---|---|
| WELL-00004 | 0,472 | 0,000 | 0,000 | 0,000 |
| WELL-00005 | **1,000** | 0,816 | 0,000 | 0,002 |
| WELL-00006 | **1,000** | 0,966 | 0,442 | 0,485 |
| WELL-00007 | **1,000** | 0,030 | **1,000** | 0,007 |
| **Média** | **0,868** | 0,453 | 0,361 | **0,123** |

**Medida (b), média dos 4 poços:**

| | F1 | Recall | ROC-AUC |
|---|---|---|---|
| Rodada 0, 30 features | 0,702 | 1,000 | 1,000 |
| Rodada 0, 12 features | 0,842 | 1,000 | 0,997 |
| Deixa um de fora, 30 features | 0,872 | 1,000 | 1,000 |
| Deixa um de fora, 12 features | **0,951** | 1,000 | 1,000 |

**Oscilação típica de cada grupo** (mediana por janela):

| Grupo | Desvio da P-TPT (kPa) | Desvio da P-MON-CKP (kPa) | Curtose da P-TPT | Curtose da P-MON-CKP | T-JUS-CKP média (°C) |
|---|---|---|---|---|---|
| WELL-00001 normal | 19,8 | 35,0 | −0,91 | −0,27 | 69,5 |
| WELL-00004 normal | 13,0 | 58,9 | −0,83 | −1,14 | 68,0 |
| WELL-00005 normal | 2,1 | 8,0 | 0,34 | −0,08 | 65,3 |
| WELL-00006 normal | 5,8 | 0,3 | **−1,19** | **−1,20** | 61,7 |
| WELL-00007 normal | 8,5 | 53,2 | −0,43 | 1,18 | **39,8** |
| WELL-00014 slugging | 419,0 | 358,7 | −1,05 | −0,11 | 29,1 |

![figura](figura_teste4.png)

## Discussão (para o texto)

1. **É o achado mais importante para o uso em poço novo.** Treinado com o normal de um poço só, o modelo dispara alarme falso em massa em poços normais que nunca viu:
   - o de 30 features, em 87% das janelas, chegando a 100% em 3 dos 4 poços;
   - o de 12 features, em 45%.
2. **A diversidade de poços normais no treino resolve boa parte do problema.** Com os outros poços extras no treino, o alarme falso do modelo de 12 cai para 12% em média, perto de zero em 3 dos 4 poços. Isso indica que, para poço novo, a falta de poços normais diferentes no treino pesa tanto quanto o atalho de nível.
3. **O modelo de 30 features continua com o atalho de nível.**
   - O WELL-00007 tem a temperatura muito mais baixa (39,8 °C), mais perto do slugging do WELL-00014 (29,1 °C) que dos outros normais.
   - O modelo de 30 dá alarme em 100% das janelas desse poço mesmo com os outros poços no treino.
   - O de 12 acerta o mesmo poço (0,7% de alarme).
4. **O WELL-00006 é difícil para os dois modelos, e a explicação está nas features de forma.**
   - O sinal desse poço quase não varia (desvio da P-MON-CKP de 0,3 kPa).
   - Mesmo assim, a curtose da P-TPT e da P-MON-CKP fica perto de −1,2, que é a forma de uma oscilação periódica, parecida com a do slugging (−1,05).
   - Assimetria e curtose não dependem da escala do sinal: uma deriva minúscula pode ter a "forma" de uma oscilação grande. Isso sugere investigar uma versão só com desvio e amplitude (6 features), que medem o tamanho da oscilação. Fica como ponto para discussão, não como decisão.
5. **A ROC-AUC ficou perto de 1,0 em tudo, mesmo com muito alarme falso.**
   - As probabilidades no poço novo sobem, mas continuam abaixo das do slugging: a ordem entre as classes se mantém, e o que falha é o limiar de 0,5.
   - Mexer no limiar muda a decisão, não a separação (Johnson e Khoshgoftaar, 2019, p. 32). Calibrar o limiar seria outro caminho, a discutir.

## Limitações

- Só 4 poços normais extras tinham os 3 sensores; o WELL-00007 tem apenas 2 arquivos.
- O lado de slugging da medida (b) continua sendo só o WELL-00014.
- Este teste revê uma decisão de escopo da Fase 2. Incorporar esses poços ao pipeline oficial é uma decisão do Caio, a levar ao Prof. Daniel.
