# Resultados compilados dos 6 testes de generalização (30/11/2026)

Os detalhes de cada teste estão no README da pasta dele. Aqui ficam o resumo, a leitura conjunta e os pontos para discussão. **Nada aqui é decisão:** as decisões são do Caio, depois da discussão.

## Ponto de partida

Na validação original, com classe = poço, o XGBoost acertou **100% com 30 e com 12 features**. Ela não separava os modelos.

## O que cada teste mostrou

| Teste | Pergunta | 30 features | 12 features (oscilação) | Vencedor |
|---|---|---|---|---|
| **1. Poço novo, sem a pista do poço** | Reconhece slugging no WELL-00001, que só tem 1 arquivo de slugging? | recall **0,43**, F1 0,60 | recall **0,89**, F1 0,94 | **12** |
| **3. Adivinhar a origem** | As features denunciam real × simulado? | sim (acurácia balanceada 0,98; 85% pela temperatura) | sim (0,97; pela oscilação da P-MON-CKP, que no OLGA quase não existe) | n/a (diagnóstico) |
| **2. Impacto do simulado (benchmark do Vargas)** | O simulado ajuda? | Na rodada do poço novo: só real, F1 **0,00**; real + simulado, 0,56 | Na rodada do poço novo: só real, 0,93; real + simulado, 0,94 | **12** |
| **6. Só pressões (8 features)** | Tirar a temperatura toda ajuda? | n/a | 12 features: poço novo recall 0,89; alarme falso 0,12. 8 features: 0,87 e 0,30 (pior). Mesmo com 6 poços: 0,30 | **12** |
| **5. Futuro do mesmo poço** | Treina com o passado e acerta o futuro? | F1 **0,998** | F1 0,972 | **30**, por pouco |
| **4. Normal de poço novo** | Dá alarme falso em poço normal nunca visto? | alarme falso de **87%** (normal de 1 poço no treino) e 36% (com outros poços no treino) | **45%** e **12%** | **12** |

## Leitura conjunta

1. **O atalho de nível tem custo real fora do poço conhecido.**
   - O modelo de 30 features vence só onde o poço é o mesmo do treino (teste 5, por +0,03 de F1).
   - Perde em todos os testes de poço novo:
     - slugging de poço novo: recall de 0,43 contra 0,89;
     - treinado só com real: F1 = 0 no poço novo;
     - temperatura parecida com a do slugging: 100% de alarme falso no WELL-00007.
2. **O simulado não reproduz bem o real.**
   - A oscilação aparece em outro ponto do poço: a P-MON-CKP quase não oscila no OLGA (teste 3).
   - Sozinho, ele falha nos slugging fracos (teste 2).
   - Junto do real, quase não muda o modelo de 12 (teste 2). É coerente com Marins et al. (2021, p. 8).
3. **Para poço novo, o problema maior é ter normal de um poço só.**
   - Treinado com o normal de um poço só, até o modelo de 12 dá alarme falso em 45% das janelas de poços normais novos.
   - Com outros poços normais no treino, cai para 12% (teste 4). A decisão de escopo da Fase 2 (1 poço normal) é hoje a maior limitação para o uso em poço novo.
4. **Os erros que sobram no modelo de 12 têm explicação física:**
   - slugging fraco, com 1/6 da oscilação típica (testes 2 e 5);
   - começo do evento (teste 1);
   - normal com oscilação incomum (teste 5).

   O único erro "estranho" é o WELL-00006 (teste 4): um sinal quase parado cuja curtose parece a de uma oscilação, porque assimetria e curtose não dependem da escala.
5. **A ROC-AUC ficou alta em quase tudo, mesmo quando a decisão errou.** A ordem entre as classes se mantém: o que falha é o limiar de 0,5 em poços novos.

## Pontos para discussão com o Caio (nenhum decidido)

1. **Modelo principal.** A regra fixada antes continua valendo (um erro-padrão na validação, com o bootstrap). Os testes são evidência para o texto, não troca de regra. Mesmo assim, já indicam com força o modelo de 12.
2. **Trazer os poços normais extras para o pipeline oficial.** É a melhoria com maior efeito medido (alarme falso de 45% → 12%). **Decidido pelo Caio (30/11): entram no pipeline oficial.**
3. ❌ **Descartada pelo Caio (30/11): versão só com desvio e amplitude (6 features)**, por causa do WELL-00006 e do WELL-00019. Seria mais um teste, não uma decisão. O teste 6 já mostrou que tirar a temperatura inteira não ajuda: o atalho é o nível dela, que a versão de 12 já exclui, e a oscilação da temperatura ajuda a reconhecer o normal.
4. **Calibrar o limiar** em vez de usar 0,5 fixo, já que a separação (ROC-AUC) está alta. Precisa de referência e de um desenho que não gaste a validação.
5. **Os primeiros 40 minutos do arquivo do teste 1** e os slugging fracos de 28/10/2017: olhar o sinal da P-TPT para confirmar se é começo ou fim de episódio.
6. **Bootstrap de 1.000 rodadas:** em qual teste ele faz sentido agora, já que a validação original não separa os modelos.

## Arquivos

| Pasta | Scripts | Resultados principais |
|---|---|---|
| [teste1_poco_novo_well00001](teste1_poco_novo_well00001/) | `teste1.py` | `resultados.csv`, `figura_teste1.png` |
| [teste2_impacto_do_simulado](teste2_impacto_do_simulado/) | `teste2.py` | `resumo.csv`, `rodada_well00001.csv`, `figura_teste2.png` |
| [teste3_adivinhar_a_origem](teste3_adivinhar_a_origem/) | `teste3.py` | `resultados.csv`, `importancia_30features.csv`, `figura_teste3.png` |
| [teste4_pocos_normais_extras](teste4_pocos_normais_extras/) | `preparar_dados_teste4.py`, `teste4.py` | `resumo.csv`, `resultados_por_poco.csv`, `figura_teste4.png` |
| [teste5_temporal_mesmo_poco](teste5_temporal_mesmo_poco/) | `teste5.py` | `resultados.csv`, `erros_por_arquivo.csv`, `figura_teste5.png` |
| [teste6_so_pressoes](teste6_so_pressoes/) | `preparar_dados_teste6.py`, `teste6.py` | `resultados_A_poco_novo.csv`, `resultados_B_temporal.csv`, `resumo_C.csv`, `figura_teste6.png` |

## Refeito sem a primeira hora "Desconhecida" (30/11/2026)

Todos os experimentos foram rodados de novo sem as janelas reais que tocam os primeiros 60 min, que no 3W têm rótulo Desconhecido (Vargas et al., 2026, p. 5). Cada pasta de teste tem agora a subpasta `sem_primeira_hora/`, e os originais foram mantidos. A comparação está em `../results/comparacao_primeira_hora.csv` e na figura `../results/reports/figs/rotulo_antes_depois_primeira_hora.png`.

| Experimento | 30 features | 12 features |
|---|---|---|
| Teste 1, poço novo (recall) | 0,427 → 0,711 | 0,891 → **1,000** |
| Teste 2, poço novo, só real (F1) | 0,000 → 0,000 | 0,934 → 0,989 |
| Teste 2, poço novo, real + simulado (F1) | 0,559 → 0,834 | 0,941 → **1,000** |
| Teste 4, alarme falso em normal novo | 0,361 → 0,357 | 0,123 → 0,127 |
| Teste 5, futuro do mesmo poço (F1) | 0,998 → 0,999 | 0,972 → 0,980 |

Os "erros" do modelo de 12 no poço novo eram todos da hora desconhecida. O atalho do modelo de 30 continua. O alarme falso em poços normais novos não depende da primeira hora. Nenhuma conclusão se inverteu.
