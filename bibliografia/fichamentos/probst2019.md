# probst2019

**Citação (ABNT):** PROBST, P.; BOULESTEIX, A.-L.; BISCHL, B. Tunability: importance of hyperparameters of machine learning algorithms. **Journal of Machine Learning Research**, v. 20, n. 53, p. 1-32, 2019.

- **DOI:** (sem DOI; JMLR, CC BY 4.0)
- **Acesso:** Aberto (JMLR, CC BY 4.0)
- **PDF local:** `PRH bolsa/Bibliografias/Probst_Boulesteix_Bischl_2019_tunability_JMLR.pdf`
- **Etapa da metodologia:** Peso (importância) de cada parâmetro
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 2: responde quais hiperparâmetros devem ser ajustados e em que faixas, e define medidas de quanto cada um pesa no desempenho (tunability).
- p. 8 (seção 4.1 e 4.2): condições do estudo: 38 conjuntos de classificação binária do OpenML100, sem valores faltantes; XGBoost do R (via mlr); seis algoritmos.
- p. 10 e 11 (seções 4.3 a 4.5): desempenho medido por validação cruzada de 10 partes; métricas AUC, acurácia e Brier; padrões ótimos achados por busca aleatória (100.000 pontos) sobre modelos substitutos; os autores alertam para overfitting porque os padrões foram escolhidos nos mesmos conjuntos e checam com validação cruzada entre conjuntos.
- p. 13 (Tabela 2, AUC): XGBoost perde em média 0,043 de AUC com os valores de fábrica (Tun.P) e 0,014 com os padrões ótimos (Tun.O); ganho médio dos padrões ótimos 0,029 ± 0,003, e 0,026 ± 0,003 na validação cruzada entre conjuntos (Impr-CV, a estimativa honesta).
- p. 14: no XGBoost, os parâmetros que mais pesam são eta (taxa de aprendizado) e booster.
- p. 15 (Tabela 3, AUC): valores de fábrica do estudo: nrounds 500, eta 0,3, max_depth 6, subsample 1, min_child_weight 1, colsample 1, lambda 1, alpha 1 (atenção: no Python o padrão é 100 árvores, não 500). Padrões ótimos: nrounds 4168, eta 0,018, subsample 0,839, booster gbtree, max_depth 13, min_child_weight 2,06, colsample_bytree 0,752, colsample_bylevel 0,585, lambda 0,982, alpha 1,113. Faixas de ajuste (quantis 5% a 95%): nrounds 920,7 a 4550,95; eta 0,002 a 0,355; subsample 0,545 a 0,958; max_depth 5,6 a 14; min_child_weight 1,295 a 6,984; colsample_bytree 0,419 a 0,864; colsample_bylevel 0,335 a 0,886; lambda 0,008 a 29,755; alpha 0,002 a 6,105. Base pronta para as faixas do DOE.
- p. 17 (seção 5.4): nrounds e eta são muito ligados; ao aumentar o número de árvores, a taxa deve cair, e vice-versa (ajustar os dois juntos rende pouco a mais).
- p. 19 (limitações): só classificação binária; padrões fixos, que não dependem das características de cada conjunto de dados.
- p. 24 e 27 (Tabelas 7 e 9): os padrões ótimos mudam conforme a métrica: para acurácia, nrounds 3342, eta 0,031, max_depth 14; para Brier, nrounds 2563, eta 0,052, max_depth 11. O peso das classes (scale_pos_weight) não faz parte do estudo.
