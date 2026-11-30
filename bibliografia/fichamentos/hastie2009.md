# hastie2009

**Citação (ABNT):** HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. **The Elements of Statistical Learning**: data mining, inference, and prediction. 2. ed. New York: Springer, 2009.

- **DOI:** 10.1007/978-0-387-84858-7 (https://doi.org/10.1007/978-0-387-84858-7)
- **Acesso:** PDF grátis no site dos autores
- **PDF local:** `PRH bolsa/Bibliografias/Hastie_Tibshirani_Friedman_2009_ESL_2ed_Springer.pdf`
- **Etapa da metodologia:** Árvores dispensam normalização
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Seção 10.7, Tabela 10.1 (p. 351 do livro): árvores são boas em ser insensíveis a transformações monótonas das entradas, e redes neurais são ruins nisso. Base de não normalizar no XGBoost e de normalizar na LSTM.
- Mesma tabela: árvores lidam bem com valores faltantes e com entradas irrelevantes.
- Seção 7.10, p. 244 (e p. 61): regra do um erro-padrão; escolhe-se o modelo mais simples cujo erro não passe de um erro-padrão acima do erro do melhor. Base da margem do critério de desempate entre o XGBoost de 30 e o de 12 features (decisão do Caio, 30/11).
