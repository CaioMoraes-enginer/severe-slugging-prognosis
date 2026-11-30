# geirhos2020

**Citação (ABNT):** GEIRHOS, R. et al. Shortcut learning in deep neural networks. **Nature Machine Intelligence**, v. 2, p. 665-673, 2020.

- **DOI:** 10.1038/s42256-020-00257-z (https://doi.org/10.1038/s42256-020-00257-z)
- **Acesso:** Pago (Nature); PDF obtido pelo Caio pela UNESP
- **PDF local:** `PRH bolsa/Bibliografias/Geirhos_2020_shortcut_learning_NatMachIntell.pdf`
- **Etapa da metodologia:** Atalho (shortcut learning): o modelo acerta pela pista errada
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Resumo (p. 665): atalhos são regras de decisão que vão bem nos testes de sempre, mas não se transferem para condições mais difíceis, como o mundo real. Base para chamar de atalho a temperatura que reconhece o poço.
- p. 667 (Dataset shortcut opportunities; seção 4.1 no arXiv): uma relação sistemática entre o objeto e o contexto (vaca e pasto) cria a oportunidade de atalho; é o nosso caso, com classe e poço coincidindo na validação e no teste.
- p. 668 (Decision rule; seção 4.2 no arXiv): o aprendizado discriminativo pega qualquer feature que bastar para separar as classes no conjunto dado. Vale para qualquer classificador discriminativo, inclusive árvores como o XGBoost.
- p. 668 e 669 (Interpreting results carefully; seção 6.1 no arXiv): o atalho engana mais quando passa despercebido; um conjunto de dados só é útil enquanto mede bem a habilidade que interessa.
- p. 669 e 670 (Towards o.o.d. generalization tests; seção 6.2 no arXiv): testar fora da distribuição de treino (o.o.d.) para revelar atalhos. Base para a checagem dentro do mesmo poço e para a ablação só com oscilação.
