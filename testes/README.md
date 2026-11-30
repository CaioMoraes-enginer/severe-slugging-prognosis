# Testes de generalização (Fase 4)

## Por que esta pasta existe

O XGBoost acertou 100% da validação com 30 e com 12 features (passo 2, `src/xgboost_passo2.py`, 30/11/2026). A validação ficou fácil demais: nela, todo normal vem do WELL-00001 e todo slugging do WELL-00014, então classe = poço. Um teste assim não separa um modelo que aprendeu o fenômeno de um que aprendeu um atalho (Geirhos et al., 2020, p. 669 e 670; Saeb et al., 2017, p. 2).

Antes do bootstrap de 1.000 rodadas, precisamos de testes que diferenciem os modelos.

## Caso de uso (decisão do Caio, 30/11/2026)

O alerta do TCC deve servir para os dois usos:

1. **Poços novos**, sem histórico de slugging → separar por poço (Saeb et al., 2017, p. 2; Roberts et al., 2017, p. 916 e 924; Leinonen et al., 2024, p. 1).
2. **Monitorar os poços que já temos**, daqui para frente → separar pelo tempo, dentro do mesmo poço (Saeb et al., 2017, p. 2).

## Os testes, na ordem combinada

| Ordem | Pasta | Pergunta que responde | Base | Situação |
|---|---|---|---|---|
| 1º | [teste1_poco_novo_well00001](teste1_poco_novo_well00001/) | O modelo reconhece slugging num poço em que nunca viu slugging, sem a pista do poço? | Roberts (2017), p. 916 e 919; Leinonen (2024), p. 1; Saeb (2017), p. 2 | ✅ feito: 30 features recall 0,43 × 12 features recall 0,89 (0 falsos alarmes) |
| 2º | [teste3_adivinhar_a_origem](teste3_adivinhar_a_origem/) | As features carregam a "assinatura" da origem (real ou simulado)? | Leinonen (2024), p. 11, 14 e 16 | ✅ feito: real × simulado distinguíveis (acurácia balanceada 0,97 a 0,98) |
| 3º | [teste2_impacto_do_simulado](teste2_impacto_do_simulado/) | O simulado ajuda ou atrapalha a reconhecer o slugging real? | Vargas et al. (2019), p. 7; Marins et al. (2021), p. 8 | ✅ feito: no poço novo, 30 features só real F1 0,00; 12 features 0,93 a 0,94 |
| 4º | [teste5_temporal_mesmo_poco](teste5_temporal_mesmo_poco/) | Treinando com o passado do poço, o modelo acerta o futuro do mesmo poço? | Saeb (2017), p. 2 | ✅ feito: 30 features F1 0,998 × 12 features 0,972 (mesmo poço) |
| 5º | [teste4_pocos_normais_extras](teste4_pocos_normais_extras/) | Com os 8 poços normais que ficaram de fora na Fase 2, o modelo separa normal de slugging deixando um poço de fora? | Roberts (2017), p. 917 e 924; Saeb (2017) | ✅ feito (4 dos 8 poços tinham os 3 sensores): alarme falso 30 features 87% → 36%; 12 features 45% → 12% |
| 6º | [teste6_so_pressoes](teste6_so_pressoes/) | Tirar a temperatura por completo (8 features, só pressões) melhora, e traz mais poços? | Geirhos (2020), p. 667; Roberts (2017), p. 913 e 916 | ✅ feito: não melhora; 12 features continua o mais equilibrado (alarme falso 0,12 × 0,30) |

**🚩 Estes testes levaram ao MARCO da Fase 4** (o 3W só permite reconhecer o slugging em andamento → camadas A + B): [`../docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md`](../docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md).

**Resumo e pontos para discussão:** [RESULTADOS_COMPILADOS.md](RESULTADOS_COMPILADOS.md)

## Regras comuns a todos os testes

- **O teste oficial (`features_test.parquet`) não é tocado.** Ele é usado uma vez só, no fim (Hastie et al., 2009, p. 254; Cawley e Talbot, 2010, p. 2102).
- **Mesmo modelo em todos:** XGBoost com os padrões ótimos para AUC de Probst et al. (2019, Tabela 3, p. 15) e `scale_pos_weight` = negativos ÷ positivos do treino daquele teste.
- **Sempre as duas versões:** 30 features e 12 features (só oscilação e forma), para medir o atalho de nível.
- **Sempre um piso:** o modelo burro (dummy) no mesmo teste.
- **Separação por arquivo inteiro**, nunca por janela, porque janelas vizinhas do mesmo arquivo não são independentes (Kapoor e Narayanan, 2023, L3.2).
- **Cada pasta tem:** `README.md` (pergunta, desenho, base, resultado e discussão), o script comentado linha a linha e os resultados (`resultados.csv` e figuras).
