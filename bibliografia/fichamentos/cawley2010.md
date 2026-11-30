# cawley2010

**Citação (ABNT):** CAWLEY, G. C.; TALBOT, N. L. C. On over-fitting in model selection and subsequent selection bias in performance evaluation. **Journal of Machine Learning Research**, v. 11, p. 2079-2107, 2010.

- **DOI:** (sem DOI; JMLR, acesso aberto: https://www.jmlr.org/papers/v11/cawley10a.html)
- **Acesso:** Aberto (JMLR)
- **PDF local:** `PRH bolsa/Bibliografias/Cawley_Talbot_2010_overfitting_model_selection_JMLR.pdf`
- **Etapa da metodologia:** Seleção de modelo sem viés: critério fixado antes, avaliação separada
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 2079 (resumo): o critério usado para escolher o modelo também sofre overfitting; o efeito tem o mesmo tamanho das diferenças entre algoritmos e não pode ser ignorado.
- p. 2080: para evitar o viés, a escolha do modelo deve ser tratada como parte do ajuste, e não feita olhando os dados que medem o desempenho final.
- p. 2095 e 2103: protocolos que escolhem com os mesmos dados da avaliação dão estimativa otimista; o viés pode esconder a diferença real entre métodos.
- Uso no TCC: o critério de desempate entre o XGBoost de 30 features e o de 12 (só oscilação) é fixado antes e aplicado na validação; o teste só é usado uma vez, no fim.
