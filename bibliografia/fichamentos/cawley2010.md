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
- p. 2087 e 2088 (seção 4.2): o erro medido numa validação pequena varia muito de amostra para amostra; os hiperparâmetros escolhidos por ela vão de modelos sub-ajustados a super-ajustados; o erro de validação minimizado na escolha fica otimista e não pode ser usado como desempenho.
- p. 2089: uma diferença entre dois métodos menor que a variação causada pela amostragem dos dados provavelmente não tem importância prática, mesmo que seja estatisticamente significativa. Reforça a regra do um erro-padrão.
- p. 2090 a 2094 (seção 4.3): mais hiperparâmetros para ajustar dão mais espaço para overfitting na escolha; o modelo mais flexível (ARD) perdeu para o mais simples (RBF) em 12 de 13 conjuntos.
- p. 2094 (seção 4.4): o overfitting na escolha é pior com poucos dados e muitos hiperparâmetros; uma saída é reduzir o número de hiperparâmetros ajustados ou não fazer seleção.
- p. 2095 (seção 5.1): protocolo sem viés (interno): a seleção de hiperparâmetros é refeita dentro de cada reamostragem.
- p. 2102 (seção 5.3, Tabela 8): escolher os hiperparâmetros uma vez com todos os dados e depois avaliar em várias reamostragens com esses valores fixos (protocolo externo) dá viés otimista em 13 de 13 conjuntos, do tamanho da diferença entre algoritmos, mesmo com só 2 hiperparâmetros. Implicação: ajustar na nossa validação e depois rodar o bootstrap com os valores fixos cairia nesse viés.
- p. 2103 (conclusões): a seleção de modelo deve ser feita de novo em cada rodada; isso custa processamento, mas é automatizável e paralelizável.
- Uso no TCC: o critério de desempate entre o XGBoost de 30 features e o de 12 (só oscilação) é fixado antes e aplicado na validação; o teste só é usado uma vez, no fim.
