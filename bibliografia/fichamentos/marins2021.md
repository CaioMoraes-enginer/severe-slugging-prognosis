# marins2021

**Citação (ABNT):** MARINS, M. A. et al. Fault detection and classification in oil wells and production/service lines using random forest. **Journal of Petroleum Science and Engineering**, v. 197, 107879, 2021.

- **DOI:** 10.1016/j.petrol.2020.107879 (https://doi.org/10.1016/j.petrol.2020.107879)
- **Acesso:** Elsevier (login UNESP)
- **PDF local:** `PRH bolsa/Bibliografias/Marins_2021_random_forest_3W_JPSE.pdf`
- **Etapa da metodologia:** Features estatísticas por janela
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Seção 3.1 (Feature extraction): 9 estatísticas por janela de N amostras, para cada sensor, com dados a 1 Hz: média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana, 1º e 3º quartis. Mínimo e máximo dão a amplitude (range) da janela.
- Seção 3.1: janelas consecutivas deslocadas por um passo fixo (shift); seção 5: passo de 50 amostras.
- Seção 2.2: descrição física da classe 3 (severe slugging) no 3W.
- Classificador random forest (família de árvores, mesma família do XGBoost).
- p. 6 (seção 5.1): validação cruzada de 5 partes com todas as amostras de um mesmo evento na mesma parte (para não contaminar) e a proporção das classes mantida em cada parte.
- p. 7: o desempenho nos casos reais importa muito mais que nos simulados; reportam o resultado separado por origem (real e simulado).
- p. 8 (resultado negativo): a classe 8, sem nenhum caso real no treino, teve a pior acurácia no teste real (0,000 nos casos reais), o que indica que os simulados não reproduzem bem os casos reais. Na mesma tabela, a classe 3 teve 0,791 nos reais contra 0,956 nos simulados.
- p. 8: confusão de hidrato (classe 8) com severe slugging (classe 3), porque o slugging muitas vezes resulta de bloqueio por hidrato.
