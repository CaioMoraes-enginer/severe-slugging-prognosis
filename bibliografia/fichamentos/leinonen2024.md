# leinonen2024

**Citação (ABNT):** LEINONEN, T. et al. Empirical investigation of multi-source cross-validation in clinical ECG classification. **Computers in Biology and Medicine**, v. 183, 109271, 2024.

- **DOI:** 10.1016/j.compbiomed.2024.109271 (https://doi.org/10.1016/j.compbiomed.2024.109271)
- **Acesso:** Aberto (CC BY); lido na versão dos autores do arXiv (2403.15012v2), páginas desta versão
- **PDF local:** `PRH bolsa/Bibliografias/Leinonen_2024_leave_source_out_CV_CBM.pdf`
- **Etapa da metodologia:** Avaliação deixando uma fonte de fora
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 1 (resumo): a validação cruzada comum superestima o desempenho quando o objetivo é aplicar o modelo numa fonte nova; deixar a fonte inteira de fora dá viés perto de zero, mas variação maior. Compara redes, regressão logística e XGBoost.
- p. 8: a validação cruzada comum pressupõe dados i.i.d. da mesma população; com várias fontes, tem viés positivo porque a mesma fonte aparece no treino e na validação.
- p. 10: deixar uma fonte de fora tem viés negativo (pessimista) quando há poucas fontes, porque o modelo treina com uma fonte a menos.
- p. 11 e 14 (teste de previsão da fonte): treinar um classificador para adivinhar de qual fonte vem cada dado; acertar bem acima do chute indica diferenças sistemáticas entre as fontes (no estudo, 0,969 contra 0,424 do chute).
- p. 15: o modelo pode aprender o ruído próprio de cada fonte em vez do padrão fisiológico (equivalente ao atalho de Geirhos et al., 2020).
- p. 16: com só duas ou três fontes, deixar uma de fora pode ficar bem pessimista, mas é melhor errar por cautela; checar efeitos de fonte (batch effects) deve ser prática padrão.
