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
