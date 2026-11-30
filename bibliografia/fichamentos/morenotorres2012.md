# morenotorres2012

**Citação (ABNT):** MORENO-TORRES, J. G. et al. A unifying view on dataset shift in classification. **Pattern Recognition**, v. 45, n. 1, p. 521-530, 2012.

- **DOI:** 10.1016/j.patcog.2011.06.019 (https://doi.org/10.1016/j.patcog.2011.06.019)
- **Acesso:** Elsevier (login UNESP); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/MorenoTorres_2012_dataset_shift_PatternRecognition.pdf`
- **Etapa da metodologia:** Mudança de distribuição entre treino e validação (dataset shift)
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 523 (seção 4.2, Definição 3): mudança de prioris (prior probability shift): a proporção das classes muda entre treino e teste, P_tr(y) ≠ P_tst(y), enquanto o sinal de cada classe fica igual. No nosso caso: 93,6% de slugging no treino e 53,8% na validação.
- p. 526 e 527 (seção 6.1): viés de seleção de amostra; quando a inclusão no treino depende da classe, ele pode produzir mudança de prioris. No 3W, o simulado é quase todo slugging, o que infla a classe slugging no treino.
- p. 528: duas estratégias para mudança de prioris: adaptativas (ajustar o classificador à proporção de quem vai ser avaliado) e robustas (escolher por medidas pouco sensíveis à proporção, como a curva ROC). Base para discutir o peso das classes no XGBoost.
