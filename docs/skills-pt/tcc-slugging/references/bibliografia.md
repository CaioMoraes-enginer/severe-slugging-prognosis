# Bibliografia — Papers do Projeto

Referência de citação para as obras que o TCC utiliza. Formato ABNT. Use sempre que precisar citar no corpo do texto ou montar a seção "Referências".

## Fontes principais (já em `docs/` do projeto)

### Vargas (2019) — o artigo do 3W

Fonte primária. Citar em toda contextualização do dataset, do slugging, do desbalanceamento de classes, das janelas temporais de referência.

**Citação no texto:**
- Autor entre parênteses: (VARGAS et al., 2019)
- Autor citado: Vargas et al. (2019)

**Referência ABNT completa:**
> VARGAS, R. E. V.; MUNARO, C. J.; CIARELLI, P. M.; MEDEIROS, A. G.; AMARAL, B. G. do; BARRIONUEVO, D. C.; ARAÚJO, J. C. D. de; RIBEIRO, J. L.; MAGALHÃES, L. P. A realistic and public dataset with rare undesirable real events in oil wells. **Journal of Petroleum Science and Engineering**, v. 181, 2019.

**Onde citar:**
- Introdução (importância do 3W).
- Cap. 2 — descrição do dataset, sensores, anomalias.
- Cap. 3 — como benchmark de comparação.
- Cap. 4 — comparação de resultados.

### Tariq et al. (2021) — revisão de ML na indústria O&G

Justificativa da abordagem *data-driven* e do uso de ML no petróleo.

**Citação:** (TARIQ et al., 2021)

**Referência ABNT:**
> TARIQ, Z.; ALJAWAD, M. S.; HASAN, A.; MURTAZA, M.; MOHAMMED, E.; EL-HUSSEINY, A.; ALARIF, S. A.; MAHMOUD, M.; ABDULRAHEEM, A. A systematic review of data science and machine learning applications to the oil and gas industry. **Journal of Petroleum Exploration and Production Technology**, v. 11, p. 4339–4374, 2021.

**Onde citar:**
- Introdução (contexto de ML na indústria O&G).
- Cap. 2 (referencial teórico de ML aplicado).

### Fernandes Junior (2022) — classificação retroativa no 3W

Referência para justificar o **diferencial de prognóstico** vs classificação estática.

**Citação:** (FERNANDES JUNIOR, 2022) ou Fernandes Junior (2022)

**Referência ABNT (formato típico para dissertação):**
> FERNANDES JUNIOR, [Iniciais]. [Título completo]. Ano. [Tipo do trabalho — dissertação de mestrado / TCC]. [Instituição].

**Nota:** buscar a referência completa exata no PDF do próprio autor. O arquivo `docs/` do projeto pode conter a citação canônica.

**Onde citar:**
- Introdução (limitação dos trabalhos atuais).
- Cap. 4 (comparação de resultados).

### Theyab (2018) — mecanismos de severe slugging

Referência para a **física** do slugging e estratégias de mitigação.

**Citação:** (THEYAB, 2018)

**Referência ABNT:**
> THEYAB, M. A. Study of fluid flow assurance in hydrocarbon production — investigating solutions to slugging problem. **Journal of Petroleum & Environmental Biotechnology**, [detalhes exatos a confirmar no PDF].

**Onde citar:**
- Cap. 2 (subseção sobre intermitência severa).
- Cap. 4 (discussão de coerência físico-operacional do SHAP).

### TCC do Prof. Daniel

Referência interna. Serve como **modelo de estrutura** e como **baseline de comparação** (algoritmos clássicos: Isolation Forest, One Class SVM).

**Citação:** (autor, ano) — consultar página de rosto do PDF para autoria correta.

**Onde citar:**
- Cap. 3 (metodologia similar de tratamento do 3W).
- Cap. 4 (comparação com abordagens não temporais).

### Projeto PRH-ANP/MCT nº 34 (Moraes, 2024)

Documento base do próprio autor — normalmente **não se cita o próprio projeto no TCC**, mas as ideias que ele contém são retomadas. Se precisar citar (ex: para relatórios de bolsa), formato:

> MORAES, C. L. de. **Prognóstico de Severe Slugging em poços de petróleo offshore via aprendizado de máquina**. Projeto de pesquisa — PRH-ANP/MCT nº 34, 2024.

## Fontes secundárias frequentemente citadas

Usadas nos papers acima. Manter à mão para citações teóricas.

### Goodfellow, Bengio, Courville (2016) — Deep Learning

Referência canônica para LSTM e redes neurais profundas.

> GOODFELLOW, I.; BENGIO, Y.; COURVILLE, A. **Deep Learning**. MIT Press, 2016.

Onde citar: Cap. 2 (fundamentação de LSTM).

### Han, Kamber, Pei (2011) — Data Mining

Referência clássica para técnicas de janelamento e mineração de dados temporais.

> HAN, J.; KAMBER, M.; PEI, J. **Data Mining: Concepts and Techniques**. 3. ed. Morgan Kaufmann, 2011.

Onde citar: Cap. 2 (sliding window).

### Pedregosa et al. (2011) — Scikit-Learn

Referência do pacote. Usar sempre que descrever XGBoost, scaler, cross-validation.

> PEDREGOSA, F.; VAROQUAUX, G.; GRAMFORT, A.; MICHEL, V.; THIRION, B.; GRISEL, O.; BLONDEL, M.; PRETTENHOFER, P.; WEISS, R.; DUBOURG, V.; VANDERPLAS, J.; PASSOS, A.; COURNAPEAU, D.; BRUCHER, M.; PERROT, M.; DUCHESNAY, E. Scikit-learn: Machine Learning in Python. **Journal of Machine Learning Research**, v. 12, p. 2825–2830, 2011.

Onde citar: Cap. 3 (ferramentas de implementação).

### Chen; Guestrin (2016) — XGBoost

Paper original do XGBoost.

> CHEN, T.; GUESTRIN, C. XGBoost: A Scalable Tree Boosting System. In: **Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining**, 2016, p. 785–794.

Onde citar: Cap. 2 (fundamentação de XGBoost).

### Lundberg; Lee (2017) — SHAP

Paper original do SHAP.

> LUNDBERG, S. M.; LEE, S. A unified approach to interpreting model predictions. In: **Advances in Neural Information Processing Systems 30 (NIPS 2017)**, 2017.

Onde citar: Cap. 2 (fundamentação de explicabilidade) e Cap. 4 (aplicação).

### Meglio et al. (2012) — origem física do slugging

> DI MEGLIO, F.; KAASA, G. O.; PETIT, N.; ALSTAD, V. Model-based control of slugging: advances and challenges. **IFAC Proceedings Volumes**, v. 45, n. 8, p. 109–115, 2012.

Onde citar: Cap. 2 (fundamentação física do slugging).

### Andreolli (2016) — engenharia de escoamento offshore

> ANDREOLLI, I. **Introdução à Elevação Artificial de Petróleo**. Rio de Janeiro: Interciência, 2016.

Onde citar: Cap. 2 (etapas de produção offshore).

### Thomas (2004) — engenharia de petróleo

> THOMAS, J. E. (org.). **Fundamentos de Engenharia de Petróleo**. 2. ed. Rio de Janeiro: Interciência, 2004.

Onde citar: Cap. 2 (contextualização geral de exploração).

## Fontes institucionais

### ANP (Agência Nacional do Petróleo, Gás Natural e Biocombustíveis)

Para dados de produção brasileira, consumo global, importância econômica.

> AGÊNCIA NACIONAL DO PETRÓLEO, GÁS NATURAL E BIOCOMBUSTÍVEIS. **Anuário Estatístico Brasileiro do Petróleo, Gás Natural e Biocombustíveis**. Rio de Janeiro: ANP, 2024.

### Petrobras (repositório 3W)

> PETROBRAS. **3W dataset**. GitHub, 2019. Disponível em: https://github.com/petrobras/3W. Acesso em: [data].

## Regra prática para o Caio

Sempre que fizer uma afirmação técnica, pergunte: **"qual autor sustenta isto?"** Se a resposta é "meu conhecimento geral", provavelmente cabe uma citação de Vargas (2019), Tariq et al. (2021) ou de um livro-texto. Frases sem citação em capítulos teóricos são um dos apontamentos mais frequentes de bancas.

## Formato final da seção "Referências"

Ordenar por sobrenome do primeiro autor, em ordem alfabética. Sem numeração. Espaçamento simples entre linhas dentro de cada entrada, e uma linha em branco entre entradas.


## Relacionados

[metodos_slugging_literatura](metodos_slugging_literatura.md) · [severe_slugging](severe_slugging.md) · [dataset_3w](dataset_3w.md) · [escrita_academica](escrita_academica.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
