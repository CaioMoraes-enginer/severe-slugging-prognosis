# geirhos2020

**Citação (ABNT):** GEIRHOS, R. et al. Shortcut learning in deep neural networks. **Nature Machine Intelligence**, v. 2, p. 665-673, 2020.

- **DOI:** 10.1038/s42256-020-00257-z (https://doi.org/10.1038/s42256-020-00257-z)
- **Acesso:** Versão final paga na Nature; texto dos autores aberto no arXiv (2004.07780, lido pelo ar5iv)
- **PDF local:** (ler pelo arXiv: https://arxiv.org/abs/2004.07780)
- **Etapa da metodologia:** Atalho (shortcut learning): o modelo acerta pela pista errada
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Resumo (p. 665): atalhos são regras de decisão que vão bem nos testes de sempre, mas não se transferem para condições mais difíceis, como o mundo real. Base para chamar de atalho a temperatura que reconhece o poço.
- Seção 4.1 (Dataset: shortcut opportunities): uma relação sistemática entre o objeto e o contexto (vaca e pasto) cria a oportunidade de atalho; é o nosso caso, com classe e poço coincidindo na validação e no teste.
- Seção 4.2: o aprendizado discriminativo pega qualquer feature que bastar para separar as classes no conjunto dado. Vale para qualquer classificador discriminativo, inclusive árvores como o XGBoost.
- Seção 6.1 (Interpreting results carefully): o atalho engana mais quando passa despercebido; um conjunto de dados só é útil enquanto mede bem a habilidade que interessa.
- Seção 6.2: testar fora da distribuição de treino (o.o.d.) para revelar atalhos. Base para a checagem dentro do mesmo poço e para a ablação só com oscilação.
