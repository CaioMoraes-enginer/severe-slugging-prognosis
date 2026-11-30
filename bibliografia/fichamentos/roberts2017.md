# roberts2017

**Citação (ABNT):** ROBERTS, D. R. et al. Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. **Ecography**, v. 40, n. 8, p. 913-929, 2017.

- **DOI:** 10.1111/ecog.02881 (https://doi.org/10.1111/ecog.02881)
- **Acesso:** Versão dos autores no site da Univ. de Freiburg (acesso aberto)
- **PDF local:** `PRH bolsa/Bibliografias/Roberts_2017_block_cross_validation_Ecography.pdf`
- **Etapa da metodologia:** Avaliação com dados agrupados (validação em blocos)
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 913 (resumo): ignorar a estrutura dos dados na validação subestima o erro; dados estruturados dão oportunidade de overfitting com preditores não causais (no nosso caso, a temperatura que identifica o poço).
- p. 916: o modelo pode usar uma variável não causal que acompanha o grupo; funciona enquanto a estrutura se mantém e falha em situação nova. Validação aleatória só vale para prever dentro dos mesmos grupos; para prever em grupos novos (novos indivíduos, locais), é preciso validar em blocos.
- p. 917 e 919 (Box 2, blocos por indivíduo): com 43 animais, a validação aleatória sugeriu desempenho excelente; separando por indivíduo, o desempenho caiu e variou muito mais entre partes.
- p. 917 e 919: blocos podem forçar extrapolação e deixar a estimativa pessimista; usar blocos não maiores que o necessário e, quando possível, cada bloco como uma parte.
- p. 924 e 925 (passos 1 a 5): avaliar a estrutura de dependência; definir o objetivo de previsão (grupos novos ou os mesmos); montar os blocos conforme o objetivo; validar; modelo final com todos os dados.
- p. 926 (limitações): com poucos dados ou poucos grupos, a independência entre treino e teste pode ser impossível; blocos com uma classe só (só presenças ou só ausências) tornam a validação problemática; saídas: blocos estratificados com proporção parecida ou conjuntos de blocos agrupados.
