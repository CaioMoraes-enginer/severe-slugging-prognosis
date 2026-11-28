"""Gera bibliografia/ no repo: referencias.bib + um fichamento por referência + README."""
from pathlib import Path

R = Path(r"C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial\Projeto\algoritmo") / "bibliografia"
(R / "fichamentos").mkdir(parents=True, exist_ok=True)

# status: "conferido" (trecho lido e página anotada) | "a conferir"
REFS = [
 dict(key="vargas2019", etapa="Dados (3W); janela; métricas",
  bib="""@article{vargas2019,
  author  = {Vargas, Ricardo Emanuel Vaz and Munaro, Celso Jos{\\'e} and Ciarelli, Patrick Marques and others},
  title   = {A realistic and public dataset with rare undesirable real events in oil wells},
  journal = {Journal of Petroleum Science and Engineering},
  volume  = {181},
  pages   = {106223},
  year    = {2019},
  doi     = {10.1016/j.petrol.2019.106223}
}""",
  abnt="VARGAS, R. E. V. et al. A realistic and public dataset with rare undesirable real events in oil wells. **Journal of Petroleum Science and Engineering**, v. 181, 106223, 2019.",
  doi="10.1016/j.petrol.2019.106223", acesso="Elsevier (login UNESP)", pdf="A realistic and public dataset with rare undesirable real events in oil wells.pdf",
  status="conferido",
  sustenta=[
   "Seção 2.1, item 3: o severe slugging tem periodicidade bem definida, em torno de 30, 45 ou 60 min. Base do período medido (~41 min) e da janela de 30 min.",
   "Seção 2.3, Tabela 1: janela de 5 h usada por especialistas para confirmar o severe slugging (confirmação, não antecipação).",
   "Seção 4.1, Regra 4: calcular precisão, recall e F1 em cada rodada; apresentar média e desvio-padrão entre rodadas; F1 médio como métrica principal.",
   "Seção 1: NaN e variáveis congeladas são dificuldades reais dos dados de poço (base da limpeza da Fase 2).",
  ]),
 dict(key="vargas2026", etapa="Dados (3W 2.0.0)",
  bib="""@article{vargas2026,
  author  = {Vargas, Ricardo Emanuel Vaz and others},
  title   = {3W Dataset 2.0.0: a realistic and public dataset with rare undesirable real events in oil wells},
  journal = {Scientific Data},
  year    = {2026},
  doi     = {10.1038/s41597-026-07225-z}
}""",
  abnt="VARGAS, R. E. V. et al. 3W Dataset 2.0.0: a realistic and public dataset with rare undesirable real events in oil wells. **Scientific Data**, 2026.",
  doi="10.1038/s41597-026-07225-z", acesso="Aberto (CC BY 4.0)", pdf="Vargas_2026_3W_2.0.0_ScientificData.pdf",
  status="conferido",
  sustenta=[
   "p. 11, Tabela 6: a versão 2.0.0 tem 2.228 instâncias (1.119 reais, 1.089 simuladas, 20 desenhadas).",
   "p. 5: severe slugging descrito como instabilidade periódica e intensa que pode danificar equipamentos.",
  ]),
 dict(key="marins2021", etapa="Features estatísticas por janela",
  bib="""@article{marins2021,
  author  = {Marins, Matheus A. and others},
  title   = {Fault detection and classification in oil wells and production/service lines using random forest},
  journal = {Journal of Petroleum Science and Engineering},
  volume  = {197},
  pages   = {107879},
  year    = {2021},
  doi     = {10.1016/j.petrol.2020.107879}
}""",
  abnt="MARINS, M. A. et al. Fault detection and classification in oil wells and production/service lines using random forest. **Journal of Petroleum Science and Engineering**, v. 197, 107879, 2021.",
  doi="10.1016/j.petrol.2020.107879", acesso="Elsevier (login UNESP)", pdf="Marins_2021_random_forest_3W_JPSE.pdf",
  status="conferido",
  sustenta=[
   "Seção 3.1 (Feature extraction): 9 estatísticas por janela de N amostras, para cada sensor, com dados a 1 Hz: média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana, 1º e 3º quartis. Mínimo e máximo dão a amplitude (range) da janela.",
   "Seção 3.1: janelas consecutivas deslocadas por um passo fixo (shift); seção 5: passo de 50 amostras.",
   "Seção 2.2: descrição física da classe 3 (severe slugging) no 3W.",
   "Classificador random forest (família de árvores, mesma família do XGBoost).",
  ]),
 dict(key="turan2021", etapa="Features estatísticas por janela; tamanho da janela",
  bib="""@inproceedings{turan2021,
  author    = {Turan, Evren M. and J{\\"a}schke, Johannes},
  title     = {Classification of undesirable events in oil well operation},
  booktitle = {23rd International Conference on Process Control (PC)},
  publisher = {IEEE},
  year      = {2021},
  doi       = {10.1109/PC52310.2021.9447527}
}""",
  abnt="TURAN, E. M.; JÄSCHKE, J. Classification of undesirable events in oil well operation. In: INTERNATIONAL CONFERENCE ON PROCESS CONTROL, 23., 2021. **Proceedings** [...]. IEEE, 2021.",
  doi="10.1109/PC52310.2021.9447527", acesso="Versão dos autores (página da NTNU)", pdf="Turan_Jaschke_2021_classification_3W_IEEE_PC.pdf",
  status="conferido",
  sustenta=[
   "p. 2: o tamanho da janela é um hiperparâmetro importante (controla o tamanho do novo conjunto e a informação nas features).",
   "p. 2: features por janela no 3W começando pelos quatro primeiros momentos (média, variância, assimetria, curtose).",
   "p. 4: janelas de 300, 600 e 900 s testadas (base da ablação 15/30/60 min).",
  ]),
 dict(key="fernandesjr2024", etapa="Features por janela; classificadores no 3W",
  bib="""@article{fernandesjr2024,
  author  = {Fernandes Junior, Wander and Komati, Karin Satie and Gazolli, Kelly Assis de Souza},
  title   = {Anomaly detection in oil-producing wells: a comparative study of one-class classifiers in a multivariate time series dataset},
  journal = {Journal of Petroleum Exploration and Production Technology},
  volume  = {14},
  pages   = {343--363},
  year    = {2024},
  doi     = {10.1007/s13202-023-01710-6}
}""",
  abnt="FERNANDES JUNIOR, W.; KOMATI, K. S.; GAZOLLI, K. A. S. Anomaly detection in oil-producing wells: a comparative study of one-class classifiers in a multivariate time series dataset. **Journal of Petroleum Exploration and Production Technology**, v. 14, p. 343-363, 2024.",
  doi="10.1007/s13202-023-01710-6", acesso="Aberto (Springer)", pdf="FernandesJr_2024_one-class_3W_JPEPT.pdf",
  status="conferido",
  sustenta=[
   "p. 1 (resumo): compara classificadores no 3W com e sem extração de features, em dados simulados e reais; inclui autoencoder LSTM.",
  ]),
 dict(key="chen2016", etapa="XGBoost",
  bib="""@inproceedings{chen2016,
  author    = {Chen, Tianqi and Guestrin, Carlos},
  title     = {{XGBoost}: A Scalable Tree Boosting System},
  booktitle = {Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining},
  pages     = {785--794},
  year      = {2016},
  doi       = {10.1145/2939672.2939785}
}""",
  abnt="CHEN, T.; GUESTRIN, C. XGBoost: a scalable tree boosting system. In: ACM SIGKDD INTERNATIONAL CONFERENCE ON KNOWLEDGE DISCOVERY AND DATA MINING, 22., 2016. **Proceedings** [...]. ACM, 2016. p. 785-794.",
  doi="10.1145/2939672.2939785", acesso="Aberto (ACM, desde 2026)", pdf="Chen_Guestrin_2016_XGBoost_KDD.pdf",
  status="conferido",
  sustenta=[
   "p. 1: algoritmo de boosting de árvores, com tratamento de dados esparsos; 17 das 29 soluções vencedoras do Kaggle em 2015 usaram XGBoost.",
   "p. 2: objetivo de aprendizado regularizado (controle de overfitting).",
  ]),
 dict(key="grinsztajn2022", etapa="Por que árvores em dados tabulares",
  bib="""@inproceedings{grinsztajn2022,
  author    = {Grinsztajn, L{\\'e}o and Oyallon, Edouard and Varoquaux, Ga{\\"e}l},
  title     = {Why do tree-based models still outperform deep learning on typical tabular data?},
  booktitle = {Advances in Neural Information Processing Systems 35 (NeurIPS 2022), Datasets and Benchmarks Track},
  year      = {2022}
}""",
  abnt="GRINSZTAJN, L.; OYALLON, E.; VAROQUAUX, G. Why do tree-based models still outperform deep learning on typical tabular data? In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 35., 2022. **Proceedings** [...]. 2022.",
  doi="(sem DOI; anais do NeurIPS)", acesso="Aberto (anais NeurIPS)", pdf="Grinsztajn_2022_tree_models_tabular_NeurIPS.pdf",
  status="conferido",
  sustenta=[
   "p. 1: modelos de árvore seguem estado da arte em dados tabulares de porte médio (~10 mil amostras); redes neurais sofrem com features pouco informativas. Justifica XGBoost sobre a tabela de features por janela.",
  ]),
 dict(key="hastie2009", etapa="Árvores dispensam normalização",
  bib="""@book{hastie2009,
  author    = {Hastie, Trevor and Tibshirani, Robert and Friedman, Jerome},
  title     = {The Elements of Statistical Learning: Data Mining, Inference, and Prediction},
  edition   = {2},
  publisher = {Springer},
  address   = {New York},
  year      = {2009},
  doi       = {10.1007/978-0-387-84858-7}
}""",
  abnt="HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. **The Elements of Statistical Learning**: data mining, inference, and prediction. 2. ed. New York: Springer, 2009.",
  doi="10.1007/978-0-387-84858-7", acesso="PDF grátis no site dos autores", pdf="Hastie_Tibshirani_Friedman_2009_ESL_2ed_Springer.pdf",
  status="conferido",
  sustenta=[
   "Seção 10.7, Tabela 10.1 (p. 351 do livro): árvores são boas em ser insensíveis a transformações monótonas das entradas, e redes neurais são ruins nisso. Base de não normalizar no XGBoost e de normalizar na LSTM.",
   "Mesma tabela: árvores lidam bem com valores faltantes e com entradas irrelevantes.",
  ]),
 dict(key="hochreiter1997", etapa="LSTM",
  bib="""@article{hochreiter1997,
  author  = {Hochreiter, Sepp and Schmidhuber, J{\\"u}rgen},
  title   = {Long Short-Term Memory},
  journal = {Neural Computation},
  volume  = {9},
  number  = {8},
  pages   = {1735--1780},
  year    = {1997},
  doi     = {10.1162/neco.1997.9.8.1735}
}""",
  abnt="HOCHREITER, S.; SCHMIDHUBER, J. Long short-term memory. **Neural Computation**, v. 9, n. 8, p. 1735-1780, 1997.",
  doi="10.1162/neco.1997.9.8.1735", acesso="Pago (MIT Press); PDF obtido pelo Caio", pdf="Hochreiter_Schmidhuber_1997_LSTM_NeuralComputation.pdf",
  status="conferido",
  sustenta=["p. 1 (resumo): a LSTM aprende dependências de mais de 1000 passos de tempo mantendo um fluxo de erro constante em unidades de memória, com portões multiplicativos que abrem e fecham o acesso a esse fluxo. Base para usar LSTM em janelas longas (1.800 passos)."]),
 dict(key="greff2017", etapa="LSTM",
  bib="""@article{greff2017,
  author  = {Greff, Klaus and Srivastava, Rupesh K. and Koutn{\\'i}k, Jan and Steunebrink, Bas R. and Schmidhuber, J{\\"u}rgen},
  title   = {{LSTM}: A Search Space Odyssey},
  journal = {IEEE Transactions on Neural Networks and Learning Systems},
  volume  = {28},
  number  = {10},
  pages   = {2222--2232},
  year    = {2017},
  doi     = {10.1109/TNNLS.2016.2582924}
}""",
  abnt="GREFF, K. et al. LSTM: a search space odyssey. **IEEE Transactions on Neural Networks and Learning Systems**, v. 28, n. 10, p. 2222-2232, 2017.",
  doi="10.1109/TNNLS.2016.2582924", acesso="Versão dos autores (arXiv)", pdf="Greff_2017_LSTM_search_space_odyssey_TNNLS.pdf",
  status="conferido",
  sustenta=["p. 1: nenhuma variante supera significativamente a LSTM padrão; portão de esquecimento e função de ativação de saída são os componentes mais críticos; hiperparâmetros praticamente independentes."]),
 dict(key="karim2018", etapa="LSTM para classificação de séries temporais",
  bib="""@article{karim2018,
  author  = {Karim, Fazle and Majumdar, Somshubra and Darabi, Houshang and Chen, Shun},
  title   = {{LSTM} Fully Convolutional Networks for Time Series Classification},
  journal = {IEEE Access},
  volume  = {6},
  pages   = {1662--1669},
  year    = {2018},
  doi     = {10.1109/ACCESS.2017.2779939}
}""",
  abnt="KARIM, F. et al. LSTM fully convolutional networks for time series classification. **IEEE Access**, v. 6, p. 1662-1669, 2018.",
  doi="10.1109/ACCESS.2017.2779939", acesso="Aberto (IEEE Access)", pdf="Karim_2018_LSTM_FCN_time_series_IEEE_Access.pdf",
  status="conferido",
  sustenta=["p. 1: módulos LSTM aplicados à classificação de séries temporais, melhorando redes convolucionais."]),
 dict(key="bayazitova2024", etapa="LSTM no 3W",
  bib="""@article{bayazitova2024,
  author  = {Bayazitova, Guzel and Anastasiadou, Maria and Santos, Vitor Duarte dos},
  title   = {Oil and gas flow anomaly detection on offshore naturally flowing wells using deep neural networks},
  journal = {Geoenergy Science and Engineering},
  volume  = {242},
  pages   = {213240},
  year    = {2024},
  doi     = {10.1016/j.geoen.2024.213240}
}""",
  abnt="BAYAZITOVA, G.; ANASTASIADOU, M.; SANTOS, V. D. Oil and gas flow anomaly detection on offshore naturally flowing wells using deep neural networks. **Geoenergy Science and Engineering**, v. 242, 213240, 2024.",
  doi="10.1016/j.geoen.2024.213240", acesso="Aberto (CC BY-NC)", pdf="Oil and gas flow anomaly detection on offshore naturally flowing wells using deep neural networks.pdf",
  status="conferido",
  sustenta=["p. 13: entrada de rede recorrente no 3W em formato 3D [amostras, passos de tempo, variáveis], com janela de 30 passos.",
            "p. 4 e 5: revisão de métodos usados em poços, incluindo XGBoost."]),
 dict(key="pedregosa2011", etapa="Baseline dummy; biblioteca",
  bib="""@article{pedregosa2011,
  author  = {Pedregosa, Fabian and Varoquaux, Ga{\\"e}l and Gramfort, Alexandre and others},
  title   = {Scikit-learn: Machine Learning in {P}ython},
  journal = {Journal of Machine Learning Research},
  volume  = {12},
  pages   = {2825--2830},
  year    = {2011}
}""",
  abnt="PEDREGOSA, F. et al. Scikit-learn: machine learning in Python. **Journal of Machine Learning Research**, v. 12, p. 2825-2830, 2011.",
  doi="(sem DOI; JMLR)", acesso="Aberto (JMLR)", pdf="Pedregosa_2011_scikit-learn_JMLR.pdf",
  status="conferido",
  sustenta=["p. 2: biblioteca Python de aprendizado de máquina para problemas de porte médio (inclui o classificador dummy e as métricas usadas)."]),
 dict(key="sokolova2009", etapa="Métricas (precisão, recall, F1)",
  bib="""@article{sokolova2009,
  author  = {Sokolova, Marina and Lapalme, Guy},
  title   = {A systematic analysis of performance measures for classification tasks},
  journal = {Information Processing \\& Management},
  volume  = {45},
  number  = {4},
  pages   = {427--437},
  year    = {2009},
  doi     = {10.1016/j.ipm.2009.03.002}
}""",
  abnt="SOKOLOVA, M.; LAPALME, G. A systematic analysis of performance measures for classification tasks. **Information Processing & Management**, v. 45, n. 4, p. 427-437, 2009.",
  doi="10.1016/j.ipm.2009.03.002", acesso="Elsevier (login UNESP)", pdf="Sokolova_Lapalme_2009_performance_measures_IPM.pdf",
  status="conferido",
  sustenta=["Seção 1: definições de precisão, recall e F-score; seção 3: tabela das medidas de desempenho para classificação.", "p. 430: a média macro trata todas as classes igualmente; a micro favorece as classes maiores (importa para escolher como calcular o F1)."]),
 dict(key="saito2015", etapa="Métricas (PR-AUC)",
  bib="""@article{saito2015,
  author  = {Saito, Takaya and Rehmsmeier, Marc},
  title   = {The Precision-Recall Plot Is More Informative than the {ROC} Plot When Evaluating Binary Classifiers on Imbalanced Datasets},
  journal = {PLOS ONE},
  volume  = {10},
  number  = {3},
  pages   = {e0118432},
  year    = {2015},
  doi     = {10.1371/journal.pone.0118432}
}""",
  abnt="SAITO, T.; REHMSMEIER, M. The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. **PLOS ONE**, v. 10, n. 3, e0118432, 2015.",
  doi="10.1371/journal.pone.0118432", acesso="Aberto (PLOS)", pdf="Saito_Rehmsmeier_2015_PR_vs_ROC_PLOS_ONE.pdf",
  status="conferido",
  sustenta=["p. 1: com classes desbalanceadas, a curva precisão-recall é mais informativa que a ROC (base do PR-AUC)."]),
 dict(key="johnson2019", etapa="Desbalanceamento de classes",
  bib="""@article{johnson2019,
  author  = {Johnson, Justin M. and Khoshgoftaar, Taghi M.},
  title   = {Survey on deep learning with class imbalance},
  journal = {Journal of Big Data},
  volume  = {6},
  pages   = {27},
  year    = {2019},
  doi     = {10.1186/s40537-019-0192-5}
}""",
  abnt="JOHNSON, J. M.; KHOSHGOFTAAR, T. M. Survey on deep learning with class imbalance. **Journal of Big Data**, v. 6, 27, 2019.",
  doi="10.1186/s40537-019-0192-5", acesso="Aberto (CC BY 4.0)", pdf="Johnson_Khoshgoftaar_2019_class_imbalance_JBigData.pdf",
  status="conferido",
  sustenta=["p. 1: amostragem de dados e aprendizagem sensível ao custo (cost-sensitive) seguem aplicáveis em deep learning. O `scale_pos_weight` do XGBoost é uma forma de aprendizagem sensível ao custo.",
            "p. 6: limiar (threshold) sobre a probabilidade gera os pontos das curvas de avaliação."]),
 dict(key="kapoor2023", etapa="Anti-vazamento (split e normalização)",
  bib="""@article{kapoor2023,
  author  = {Kapoor, Sayash and Narayanan, Arvind},
  title   = {Leakage and the reproducibility crisis in machine-learning-based science},
  journal = {Patterns},
  volume  = {4},
  number  = {9},
  pages   = {100804},
  year    = {2023},
  doi     = {10.1016/j.patter.2023.100804}
}""",
  abnt="KAPOOR, S.; NARAYANAN, A. Leakage and the reproducibility crisis in machine-learning-based science. **Patterns**, v. 4, n. 9, 100804, 2023.",
  doi="10.1016/j.patter.2023.100804", acesso="Aberto (Cell Press; ler pelo PMC: PMC10499856)", pdf="Kapoor_Narayanan_2023_leakage_Patterns.pdf",
  status="conferido",
  sustenta=["Taxonomia de vazamento: L1.2 pré-processamento feito com treino e teste juntos (base do scaler só no treino); L3.2 não independência entre treino e teste (base do split por instância); L3.1 vazamento temporal."]),
 dict(key="lundberg2017", etapa="Explicabilidade (SHAP)",
  bib="""@inproceedings{lundberg2017,
  author    = {Lundberg, Scott M. and Lee, Su-In},
  title     = {A Unified Approach to Interpreting Model Predictions},
  booktitle = {Advances in Neural Information Processing Systems 30 (NIPS 2017)},
  year      = {2017}
}""",
  abnt="LUNDBERG, S. M.; LEE, S.-I. A unified approach to interpreting model predictions. In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 30., 2017. **Proceedings** [...]. 2017.",
  doi="(sem DOI; anais do NeurIPS)", acesso="Aberto (anais NeurIPS)", pdf="Lundberg_Lee_2017_SHAP_NeurIPS.pdf",
  status="conferido",
  sustenta=["p. 1: SHAP é uma estrutura unificada de explicação que atribui a cada feature um valor de importância para cada previsão (classe dos métodos de atribuição aditiva). Base para explicar por que o modelo deu cada alerta (Fase 7).", "p. 5: Kernel SHAP (aproximação que serve para qualquer modelo) e Deep SHAP (específico para redes neurais), entre outros métodos de aproximação."]),
 dict(key="rolim2024", etapa="Apoio: TCC do mesmo grupo (orientador prof. Daniel)",
  bib="""@misc{rolim2024,
  author       = {Rolim, Ian Ryuji Matsumoto},
  title        = {Detec{\c{c}}{\~a}o de anomalias em po{\c{c}}os produtores de petr{\'o}leo: uma abordagem por modelos de aprendizado de m{\'a}quina},
  howpublished = {Trabalho de Gradua{\c{c}}{\~a}o (Engenharia El{\'e}trica), Universidade Estadual Paulista (UNESP), Faculdade de Engenharia e Ci{\^e}ncias, Guaratinguet{\'a}},
  note         = {Orientador: Prof. Dr. Daniel Julien Barros da Silva Sampaio},
  year         = {2024}
}""",
  abnt="ROLIM, I. R. M. **Detecção de anomalias em poços produtores de petróleo**: uma abordagem por modelos de aprendizado de máquina. 2024. Trabalho de Graduação (Engenharia Elétrica) - Faculdade de Engenharia e Ciências, Universidade Estadual Paulista, Guaratinguetá, 2024.",
  doi="(sem DOI; monografia)", acesso="Monografia de apoio (não substitui artigo)", pdf="TCC_professor_Daniel.pdf",
  status="conferido",
  sustenta=["p. 7 e 8 (resumo): 3W com o benchmark de Vargas (2019); Isolation Forest, One-Class SVM e Dummy; avaliação por F1 e desvio-padrão.",
            "p. 40: o Dummy faz previsões triviais (classe majoritária, aleatória, médias) e serve de comparação.",
            "p. 42: **descartou as classes 3 e 4** porque elas só têm período estável de anomalia, sem período normal antes (seguindo Vargas, 2019). É exatamente a lacuna que este TCC ocupa: o severe slugging (classe 3).",
            "p. 42: múltiplas rodadas de treino e teste (regra de Vargas, 2019).",
            "p. 43: janelas deslizantes de 180 observações; normalização com média e desvio-padrão **só do treino**, aplicada ao teste.",
            "p. 44: etapas por instância (extração, filtragem de variáveis, normalização, extração de características, treino, métricas); **F1 como métrica principal**, seguindo Vargas (2019).",
            "p. 46: com a média \"micro\", F1, precisão e recall saíram iguais, por isso só o F1 foi reportado.",
            "Referências compartilhadas com este TCC: Vargas (2019), Meglio et al. (2012), Tariq et al. (2021), Theyab (2018), Pedregosa et al. (2011)."]),
]

# referencias.bib
(R / "referencias.bib").write_text(
    "% Bibliografia da metodologia do TCC (gerada a partir de bibliografia/fichamentos).\n"
    "% Copiar para Texto_TCC/references.bib (Overleaf) conforme for citando.\n\n"
    + "\n\n".join(r["bib"] for r in REFS) + "\n", encoding="utf-8")

# fichamentos
for r in REFS:
    link = f"https://doi.org/{r['doi']}" if r["doi"].startswith("10.") else ""
    md = [f"# {r['key']}", "", f"**Citação (ABNT):** {r['abnt']}", "",
          f"- **DOI:** {r['doi']}" + (f" ({link})" if link else ""),
          f"- **Acesso:** {r['acesso']}",
          f"- **PDF local:** `PRH bolsa/Bibliografias/{r['pdf']}`" if not r["pdf"].startswith("(") else f"- **PDF local:** {r['pdf']}",
          f"- **Etapa da metodologia:** {r['etapa']}",
          f"- **Status:** {'✅ conferido (trecho lido e página anotada)' if r['status']=='conferido' else '⬜ a conferir'}",
          "", "## O que sustenta no TCC", ""]
    md += [f"- {s}" for s in r["sustenta"]]
    (R / "fichamentos" / f"{r['key']}.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# README
rows = "\n".join(
    f"| {r['etapa']} | [{r['key']}](fichamentos/{r['key']}.md) | {r['acesso']} | {'✅' if r['status']=='conferido' else '⬜'} |"
    for r in REFS)
faltam = [r for r in REFS if r["pdf"].startswith("(")]
(R / "README.md").write_text(f"""# Bibliografia do TCC

Toda decisão de metodologia do TCC precisa sair de uma referência. Aqui ficam, versionados, o **BibTeX** e o **fichamento** de cada referência: citação ABNT, DOI, onde está o PDF, e o que ela sustenta, com seção ou página.

**Regra:** só artigo científico revisado por pares ou livro acadêmico, com DOI quando houver. Documentação de software, preprint sem versão publicada, cópia em site de terceiros e monografia não entram como fonte principal.

## Onde ficam os PDFs
Os PDFs ficam **fora do repositório**, em `C:\\Users\\caiol\\OneDrive\\Desktop\\PRH bolsa\\Bibliografias`. O repositório é público e vários artigos são da Elsevier ou de outras editoras pagas: publicar o PDF aqui seria redistribuir material protegido por direito autoral. O que vai para o Git é o que permite conferir: DOI, link e o trecho que sustenta cada decisão.

## Arquivos
- [referencias.bib](referencias.bib): BibTeX de todas as referências (copiar para o `references.bib` do Overleaf).
- [fichamentos/](fichamentos/): um arquivo por referência.

## Índice por etapa
| Etapa | Referência | Acesso | Conferido |
|---|---|---|---|
{rows}

## PDFs que ainda faltam baixar
{chr(10).join(f"- {r['key']}: {r['pdf']}" for r in faltam) or "Nenhum: os 17 PDFs estão na pasta Bibliografias."}
""", encoding="utf-8")
print("ok", len(REFS), "referencias; faltam PDFs:", [r["key"] for r in faltam])
