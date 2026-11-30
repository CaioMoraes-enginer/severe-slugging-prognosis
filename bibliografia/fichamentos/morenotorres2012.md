# morenotorres2012

**Citação (ABNT):** MORENO-TORRES, J. G. et al. A unifying view on dataset shift in classification. **Pattern Recognition**, v. 45, n. 1, p. 521-530, 2012.

- **DOI:** 10.1016/j.patcog.2011.06.019 (https://doi.org/10.1016/j.patcog.2011.06.019)
- **Acesso:** Elsevier (login UNESP); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/MorenoTorres_2012_dataset_shift_PatternRecognition.pdf`
- **Etapa da metodologia:** Mudança de distribuição entre treino e validação (dataset shift)
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 522 (seção 2): problemas Y→X são aqueles em que a classe causa as variáveis (como uma doença causa os sintomas). O slugging é desse tipo: o regime de escoamento causa a oscilação da pressão.
- p. 523 (seção 4.2, Definição 3): mudança de prioris (prior probability shift), definida para problemas Y→X: a proporção das classes muda entre treino e teste, P_tr(y) ≠ P_tst(y), enquanto o sinal de cada classe fica igual. No nosso caso: 93,6% de slugging no treino e 53,8% na validação.
- p. 523 (fim da seção 4.2): as probabilidades a priori estão ligadas à aprendizagem sensível ao custo, cujas técnicas também se aplicam. Base para o peso das classes (scale_pos_weight) tratar a mudança de prioris.
- p. 525 (seção 5, Fig. 5): se as proporções das classes diferem das assumidas no treino, a fronteira de decisão aprendida se desloca e o desempenho do classificador fica abaixo do ótimo.
- p. 526 e 527 (seção 6.1, Definições 5 a 9): viés de seleção de amostra. Quando a entrada no treino depende só da classe (MARC, Definição 9, p. 527), ele produz mudança de prioris; quando depende da classe e das variáveis (MNAR, Definição 8), pode produzir também mudança nas variáveis e no conceito. No 3W, o simulado é quase todo slugging e tem sinal diferente do real, então o nosso caso está mais perto do MNAR.
- p. 528: duas estratégias para mudança de prioris: adaptativas (ajustar o classificador à proporção de quem vai ser avaliado) e robustas (escolher por medidas pouco sensíveis à proporção, como a curva ROC). Base para discutir o peso das classes no XGBoost.
