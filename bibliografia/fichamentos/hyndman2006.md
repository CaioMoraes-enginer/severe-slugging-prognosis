# hyndman2006

**Citação (ABNT):** HYNDMAN, R. J.; KOEHLER, A. B. Another look at measures of forecast accuracy. **International Journal of Forecasting**, v. 22, n. 4, p. 679-688, 2006.

- **DOI:** 10.1016/j.ijforecast.2006.03.001 (https://doi.org/10.1016/j.ijforecast.2006.03.001)
- **Acesso:** Elsevier (login UNESP); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/Hyndman_Koehler_2006_forecast_accuracy_IJF.pdf`
- **Etapa da metodologia:** Camada B: medir o erro da previsão do próximo pico
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 682 (seção 2.1): MAE, RMSE e MdAE dependem da escala; servem para comparar métodos na MESMA série ou escala; o RMSE é mais sensível a valores extremos que o MAE.
- p. 684 (seção 2.4): MAE relativo = MAE do método ÷ MAE do método de referência (benchmark); abaixo de 1, o método é melhor que a referência; é fácil de interpretar. Para dados sazonais, a referência pode ser um ingênuo sazonal (o último ciclo repetido), que é a nossa regra 'um período depois do último pico'.
- p. 684: 'percentual de vezes melhor que a referência' não mostra o tamanho da melhora; não usar sozinho.
- p. 683: erros percentuais (MAPE) explodem perto de zero; o alvo 'minutos até o próximo pico' chega a zero logo antes de cada pico, então o MAPE não serve.
- p. 685 e 686 (seção 3): MASE = erro escalado pelo MAE do ingênuo no treino; é o padrão para comparar séries de escalas diferentes; MASE < 1 = melhor que o ingênuo.
- p. 687 (conclusão): se todas as séries estão na mesma escala, o MAE pode ser preferido por ser mais simples de explicar. Uso no TCC (camada B): MAE em minutos e MAE relativo à regra periódica simples, por arquivo.
