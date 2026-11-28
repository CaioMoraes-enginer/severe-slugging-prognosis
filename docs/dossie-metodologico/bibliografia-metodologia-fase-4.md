---
tags: [tcc, metodologia, fase4, bibliografia]
---

# Bibliografia da Metodologia (Fase 4: XGBoost, LSTM e avaliação)

> **Versão de trabalho completa:** a pasta [`bibliografia/`](../../bibliografia/) na raiz do repo tem o BibTeX (`referencias.bib`) e um fichamento por referência, com página. Esta nota fica como visão por etapa.

> **Revisada em 28/11/2026** (Vargas 2019, Marins 2021, Sokolova 2009 e Kapoor 2023 conferidos no ScienceDirect/PMC com o login da UNESP). Regra do Caio: **só artigo científico revisado por pares ou livro acadêmico**, com DOI, e que ele consiga abrir fácil.
> **Como abrir:** 🟢 aberto na editora · 🟠 Elsevier/ScienceDirect (abre com o login da UNESP) · 🔵 PDF já na pasta `PRH bolsa/Bibliografias` · 🟣 editora paga que não é Elsevier: abrir pela **versão dos autores** indicada (mesmo artigo) ou pelo Google Acadêmico.
> **Conferência:** ✅ trecho lido e página conferida · ⬜ falta conferir o trecho.

---

## 1. Base de dados (3W)

| Referência | Abrir | O que sustenta |
|---|---|---|
| VARGAS, R. E. V. et al. A realistic and public dataset with rare undesirable real events in oil wells. *Journal of Petroleum Science and Engineering*, v. 181, 106223, 2019. DOI 10.1016/j.petrol.2019.106223 | 🟠🔵 https://doi.org/10.1016/j.petrol.2019.106223 | ✅ Seção 2.1, item 3: severe slugging tem *periodicidade bem definida, em torno de 30, 45 ou 60 min* (sustenta o período de ~41 min e a janela de 30 min). Seção 2.3, Tabela 1: janela de referência de **5 h** para confirmar severe slugging. Seção 4.1, Regra 4: precisão, recall e **F1 como métrica principal**, com média e desvio-padrão entre rodadas. Seção 1: variáveis congeladas e NaN são dificuldades reais dos dados de poço |
| VARGAS, R. E. V. et al. 3W Dataset 2.0.0: a realistic and public dataset with rare undesirable real events in oil wells. *Scientific Data*, 2026. DOI 10.1038/s41597-026-07225-z | 🟢 https://doi.org/10.1038/s41597-026-07225-z | Versão 2.0.0 usada no projeto ⬜ |

## 2. Janela deslizante com features estatísticas (entrada do XGBoost)

| Referência | Abrir | O que sustenta |
|---|---|---|
| TURAN, E. M.; JÄSCHKE, J. Classification of undesirable events in oil well operation. In: *23rd International Conference on Process Control (PC)*, IEEE, 2021. DOI 10.1109/PC52310.2021.9447527 | 🟣 versão dos autores (página do prof. Jäschke, NTNU): https://jaschke.folk.ntnu.no/preprints/2021/TuranClassification_PC/009.pdf | ✅ Janelas no 3W viram classificação supervisionada; tamanho da janela é hiperparâmetro (300, 600, 900 s); features extraídas por janela (seções II e III) |
| FERNANDES JUNIOR, W.; KOMATI, K. S.; GAZOLLI, K. A. S. Anomaly detection in oil-producing wells: a comparative study of one-class classifiers in a multivariate time series dataset. *Journal of Petroleum Exploration and Production Technology*, v. 14, p. 343-363, 2024. DOI 10.1007/s13202-023-01710-6 | 🟢 https://link.springer.com/article/10.1007/s13202-023-01710-6 | Classificadores no 3W; recomenda extração de features nos dados reais; compara autoencoder LSTM ⬜ |
| MARINS, M. A. et al. Fault detection and classification in oil wells and production/service lines using random forest. *Journal of Petroleum Science and Engineering*, v. 197, 107879, 2021. DOI 10.1016/j.petrol.2020.107879 | 🟠 https://doi.org/10.1016/j.petrol.2020.107879 | ✅ Seção 3.1 (Feature extraction): **9 estatísticas extraídas de cada janela de N amostras, por sensor** (média, desvio-padrão, assimetria, curtose, quartis etc.), dados a 1 Hz; seção 5: passo fixo de janela deslizante de 50 amostras; classe 3 (severe slugging) descrita na seção 2.2; classificador random forest (família de árvores, base do XGBoost) |

## 3. XGBoost

| Referência | Abrir | O que sustenta |
|---|---|---|
| CHEN, T.; GUESTRIN, C. XGBoost: a scalable tree boosting system. In: *Proceedings of the 22nd ACM SIGKDD*, p. 785-794, 2016. DOI 10.1145/2939672.2939785 | 🟢 (ACM aberta desde jan/2026) https://doi.org/10.1145/2939672.2939785 | Definição do algoritmo ⬜ |
| GRINSZTAJN, L.; OYALLON, E.; VAROQUAUX, G. Why do tree-based models still outperform deep learning on typical tabular data? In: *NeurIPS 2022, Datasets and Benchmarks Track*, 2022. | 🟢 https://papers.nips.cc/paper_files/paper/2022/file/0378c7692da36807bdec87ab043cdadc-Paper-Datasets_and_Benchmarks.pdf | Por que usar árvores em dados tabulares de porte médio (as 15 features por janela) ⬜ |
| HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. *The Elements of Statistical Learning*. 2. ed. New York: Springer, 2009. DOI 10.1007/978-0-387-84858-7 | 🟣 PDF grátis oferecido pelos autores: https://hastie.su.domains/ElemStatLearn/ | ✅ Seção 10.7, Tabela 10.1, p. 351: árvores são insensíveis a transformações monótonas das entradas (redes neurais não), por isso o XGBoost dispensa scaler |

## 4. LSTM

| Referência | Abrir | O que sustenta |
|---|---|---|
| HOCHREITER, S.; SCHMIDHUBER, J. Long short-term memory. *Neural Computation*, v. 9, n. 8, p. 1735-1780, 1997. DOI 10.1162/neco.1997.9.8.1735 | 🟣 Google Acadêmico (clicar em "Todas as versões" ou no [PDF] ao lado): https://scholar.google.com/scholar?q=%22Long+short-term+memory%22+Hochreiter+Schmidhuber+1997 | ✅ p. 1: aprende dependências de mais de 1000 passos de tempo com unidades de memória e portões |
| GREFF, K. et al. LSTM: a search space odyssey. *IEEE Transactions on Neural Networks and Learning Systems*, v. 28, n. 10, p. 2222-2232, 2017. DOI 10.1109/TNNLS.2016.2582924 | 🟣 versão dos autores no arXiv (mesmo artigo): https://arxiv.org/abs/1503.04069 | Arquitetura LSTM padrão; portão de esquecimento é o mais crítico; guia de hiperparâmetros ⬜ |
| KARIM, F. et al. LSTM fully convolutional networks for time series classification. *IEEE Access*, v. 6, p. 1662-1669, 2018. DOI 10.1109/ACCESS.2017.2779939 | 🟢 https://doi.org/10.1109/ACCESS.2017.2779939 | LSTM para classificação de séries temporais (janela → Normal/Slugging) ⬜ |
| BAYAZITOVA, G.; ANASTASIADOU, M.; SANTOS, V. D. Oil and gas flow anomaly detection on offshore naturally flowing wells using deep neural networks. *Geoenergy Science and Engineering*, v. 242, 213240, 2024. DOI 10.1016/j.geoen.2024.213240 | 🟢🔵 https://doi.org/10.1016/j.geoen.2024.213240 | ✅ Redes recorrentes (LSTM e GRU) no próprio 3W; p. 13: formato 3D [amostras, passos de tempo, variáveis] com janela de 30 passos |

## 5. Baseline dummy

| Referência | Abrir | O que sustenta |
|---|---|---|
| PEDREGOSA, F. et al. Scikit-learn: machine learning in Python. *Journal of Machine Learning Research*, v. 12, p. 2825-2830, 2011. | 🟢 https://www.jmlr.org/papers/volume12/pedregosa11a/pedregosa11a.pdf | Biblioteca usada, incluindo o classificador dummy (piso de comparação) ⬜ |

## 6. Métricas (F1 e PR-AUC) e desbalanceamento

| Referência | Abrir | O que sustenta |
|---|---|---|
| SOKOLOVA, M.; LAPALME, G. A systematic analysis of performance measures for classification tasks. *Information Processing & Management*, v. 45, n. 4, p. 427-437, 2009. DOI 10.1016/j.ipm.2009.03.002 | 🟠 https://doi.org/10.1016/j.ipm.2009.03.002 | ✅ Seção 1: definições de precisão, recall e F-score; seção 3: tabela das medidas de desempenho para classificação |
| SAITO, T.; REHMSMEIER, M. The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE*, v. 10, n. 3, e0118432, 2015. DOI 10.1371/journal.pone.0118432 | 🟢 https://doi.org/10.1371/journal.pone.0118432 | PR-AUC em vez de ROC com classes desbalanceadas ⬜ |
| JOHNSON, J. M.; KHOSHGOFTAAR, T. M. Survey on deep learning with class imbalance. *Journal of Big Data*, v. 6, 27, 2019. DOI 10.1186/s40537-019-0192-5 | 🟢 https://doi.org/10.1186/s40537-019-0192-5 | Peso de classe e ajuste de limiar (vale para o XGBoost e a LSTM) ⬜ |

## 7. Anti-vazamento (split por instância e scaler só no treino)

| Referência | Abrir | O que sustenta |
|---|---|---|
| KAPOOR, S.; NARAYANAN, A. Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, v. 4, n. 9, 100804, 2023. DOI 10.1016/j.patter.2023.100804 | 🟢 https://doi.org/10.1016/j.patter.2023.100804 | ✅ Taxonomia de vazamento: **L1.2** pré-processamento feito com treino e teste juntos (base do scaler só no treino); **L3.2** não independência entre amostras de treino e teste (base do split por instância); **L3.1** vazamento temporal. Lido na versão PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/ |

---

## Trabalhos acadêmicos de apoio (não substituem artigo)
- ROLIM, I. R. M. *Detecção de anomalias em poços produtores de petróleo: uma abordagem por modelos de aprendizado de máquina*. TCC (Engenharia Elétrica), UNESP/FEG, 2024. 🔵 ✅ p. 40 (Dummy), p. 42 a 44 (janelas e extração de características), p. 43 (normalização só com média e desvio do treino).

## Pendências
- [ ] Caio conferir os itens ⬜ e anotar a página do trecho.
- [ ] Depois de conferido, passar para `Texto_TCC/references.bib` no Overleaf.
