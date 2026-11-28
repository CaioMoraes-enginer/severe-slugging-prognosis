# rolim2024

**Citação (ABNT):** ROLIM, I. R. M. **Detecção de anomalias em poços produtores de petróleo**: uma abordagem por modelos de aprendizado de máquina. 2024. Trabalho de Graduação (Engenharia Elétrica) - Faculdade de Engenharia e Ciências, Universidade Estadual Paulista, Guaratinguetá, 2024.

- **DOI:** (sem DOI; monografia)
- **Acesso:** Monografia de apoio (não substitui artigo)
- **PDF local:** `PRH bolsa/Bibliografias/TCC_professor_Daniel.pdf`
- **Etapa da metodologia:** Apoio: TCC do mesmo grupo (orientador prof. Daniel)
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 7 e 8 (resumo): 3W com o benchmark de Vargas (2019); Isolation Forest, One-Class SVM e Dummy; avaliação por F1 e desvio-padrão.
- p. 40: o Dummy faz previsões triviais (classe majoritária, aleatória, médias) e serve de comparação.
- p. 42: **descartou as classes 3 e 4** porque elas só têm período estável de anomalia, sem período normal antes (seguindo Vargas, 2019). É exatamente a lacuna que este TCC ocupa: o severe slugging (classe 3).
- p. 42: múltiplas rodadas de treino e teste (regra de Vargas, 2019).
- p. 43: janelas deslizantes de 180 observações; normalização com média e desvio-padrão **só do treino**, aplicada ao teste.
- p. 44: etapas por instância (extração, filtragem de variáveis, normalização, extração de características, treino, métricas); **F1 como métrica principal**, seguindo Vargas (2019).
- p. 46: com a média "micro", F1, precisão e recall saíram iguais, por isso só o F1 foi reportado.
- Referências compartilhadas com este TCC: Vargas (2019), Meglio et al. (2012), Tariq et al. (2021), Theyab (2018), Pedregosa et al. (2011).
