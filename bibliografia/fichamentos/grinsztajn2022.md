# grinsztajn2022

**Citação (ABNT):** GRINSZTAJN, L.; OYALLON, E.; VAROQUAUX, G. Why do tree-based models still outperform deep learning on typical tabular data? In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 35., 2022. **Proceedings** [...]. 2022.

- **DOI:** (sem DOI; anais do NeurIPS)
- **Acesso:** Aberto (anais NeurIPS)
- **PDF local:** `PRH bolsa/Bibliografias/Grinsztajn_2022_tree_models_tabular_NeurIPS.pdf (+ suplementar: Grinsztajn_2022_tree_models_tabular_NeurIPS_suplementar.pdf)`
- **Etapa da metodologia:** Por que árvores em dados tabulares
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Material suplementar (NeurIPS 2022, PDF baixado da página oficial; arquivo Grinsztajn_2022_tree_models_tabular_NeurIPS_suplementar.pdf), lido pelo Docling em 01/12/2026:
- Supl. p. 4 (seção 3.3): ajuste por busca aleatória; cada busca COMEÇA pelos hiperparâmetros padrão; 15 embaralhamentos da ordem da busca dão estimativas tipo bootstrap; regressão medida por R² no teste.
- Supl. p. 4: em regressão, alvos com distribuição de cauda pesada são transformados por log, e normalizar o alvo vira um hiperparâmetro.
- Supl. p. 5 (Fig. 1): a linha pontilhada é o desempenho com os hiperparâmetros padrão, que é a primeira iteração da busca; os modelos de árvore já começam bem com o padrão.
- Supl. p. 21: para os modelos de árvore, o padrão usado é o padrão da biblioteca; espaços de busca vêm do Hyperopt-sklearn e de Gorishniy et al. (2021).
- Supl. p. 23 (Tabela 5): espaço de busca do XGBoost, o mesmo para classificação e regressão: profundidade máxima de 1 a 11; 1.000 árvores; min_child_weight de 1 a 100 (log); subsample de 0,5 a 1; taxa de aprendizado de 1e-5 a 0,7 (log); colsample por nível e por árvore de 0,5 a 1; gamma de 1e-8 a 7 (log); lambda de 1 a 4 (log); alpha de 1e-8 a 100 (log). NÃO traz uma configuração fixa ótima para regressão (diferente do Probst et al., 2019, que é só de classificação).
- p. 1: modelos de árvore seguem estado da arte em dados tabulares de porte médio (~10 mil amostras); redes neurais sofrem com features pouco informativas. Justifica XGBoost sobre a tabela de features por janela.
