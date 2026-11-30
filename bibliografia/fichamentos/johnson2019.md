# johnson2019

**Citação (ABNT):** JOHNSON, J. M.; KHOSHGOFTAAR, T. M. Survey on deep learning with class imbalance. **Journal of Big Data**, v. 6, 27, 2019.

- **DOI:** 10.1186/s40537-019-0192-5 (https://doi.org/10.1186/s40537-019-0192-5)
- **Acesso:** Aberto (CC BY 4.0)
- **PDF local:** `PRH bolsa/Bibliografias/Johnson_Khoshgoftaar_2019_class_imbalance_JBigData.pdf`
- **Etapa da metodologia:** Desbalanceamento de classes
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 1: amostragem de dados e aprendizagem sensível ao custo (cost-sensitive) seguem aplicáveis em deep learning. O `scale_pos_weight` do XGBoost é uma forma de aprendizagem sensível ao custo.
- p. 6: limiar (threshold) sobre a probabilidade gera os pontos das curvas de avaliação.
- p. 2: com desbalanceamento, o modelo tende a classificar demais na classe majoritária, por causa da probabilidade a priori maior. No nosso treino a majoritária é o slugging (93,6%).
- p. 4: desbalanceamento extrínseco é o criado por fatores externos, como a forma de coletar ou guardar os dados; é o caso do simulado do 3W, quase todo slugging.
- p. 4: a sensibilidade ao desbalanceamento cresce com a complexidade do problema; problemas simples, linearmente separáveis, não são afetados (Japkowicz). Importa mais o número absoluto de exemplos da classe minoritária do que a proporção.
- p. 6: F1, G-mean e acurácia balanceada melhoram a acurácia, mas ainda não bastam sozinhas; com dados muito desbalanceados, a curva PR é preferível à ROC; usar um conjunto de métricas complementares.
- p. 7: subamostragem joga informação fora; superamostragem aumenta o tempo e pode causar overfitting.
- p. 8: métodos de algoritmo não mudam os dados: usam peso ou custo por classe, ou deslocam o limiar de decisão. A matriz de custo pode ser definida por experiência, por especialista ou buscada numa validação (caro).
- p. 32: deslocar o limiar só muda a decisão final; não melhora a capacidade do modelo de separar as classes (o ranking, que é o que a PR-AUC mede).
- p. 47 e 48: os métodos de custo e de amostragem dão resultados contraditórios entre estudos; o desempenho depende da complexidade do problema e das métricas; só um terço dos estudos informa quantas repetições fez.
- p. 49: redes recorrentes (como a LSTM) e dados não visuais quase não foram estudados com desbalanceamento (lacuna para a Fase 5).
