# =============================================================================
# gerar_roteiro.py
# -----------------------------------------------------------------------------
# Gera 00_GUIAS_DO_TCC/3_roteiro_do_texto.html: o ROTEIRO DO TEXTO do TCC.
# Para cada capítulo e seção, lista os parágrafos: o TÓPICO que o parágrafo
# deve abordar e a BIBLIOGRAFIA a citar (chaves do references.bib do Overleaf).
# O texto quem escreve é o Caio; aqui só fica o que cada parágrafo deve dizer.
#
# Status de cada parágrafo:
#   "escrito"  = já existe no texto (Overleaf);
#   "escrever" = pode ser escrito agora (o conteúdo já existe no projeto);
#   "aguarda"  = depende de resultado que ainda vai sair.
# Rodar: python src/gerar_roteiro.py   (a partir da pasta algoritmo)
# =============================================================================

from datetime import datetime  # data e hora da geração, para o rodapé
from html import escape  # protege caracteres especiais no HTML
from pathlib import Path  # caminhos de arquivos

OUT = Path(__file__).resolve().parents[1] / "00_GUIAS_DO_TCC" / "3_roteiro_do_texto.html"  # arquivo de saída

# -----------------------------------------------------------------------------
# O ROTEIRO: capítulo -> seções -> parágrafos (status, tópico, citações, observação)
# citações = chaves do references.bib; "pag" diz onde está o trecho que sustenta
# -----------------------------------------------------------------------------
ROTEIRO = [
  {"cap": "1. Introdução", "secoes": [
    {"sec": "Contexto e problema", "pars": [
      ("escrito", "Contexto da produção offshore em águas profundas e o severe slugging como problema que ameaça a segurança e a continuidade da operação.",
       ["ANP2024Anuario", "Theyab2018Slug", "Vargas2019Dataset"],
       "Atenção: o ANP2024Anuario sustenta números de produção, não o slugging. Para descrever o severe slugging, use Vargas2019Dataset (seção 2.1) e Theyab2018Slug."),
      ("escrito", "A detecção atual é reativa: experiência operacional e limites fixos avisam tarde e geram falsos alarmes.",
       ["FernandesJr2022", "FernandesJr2024OneClass", "Tariq2021Review"],
       "Sugestão: somar o artigo publicado FernandesJr2024OneClass à dissertação FernandesJr2022."),
      ("escrito", "Aprendizado de máquina como resposta, com a ressalva da generalização entre poços (cada poço tem seu comportamento); ferramenta de apoio à decisão.",
       ["Tariq2021Review", "Vargas2019Dataset"],
       "Conferir se o Vargas2019Dataset de fato fala em 'apoio à decisão'; se não, trocar a citação dessa frase."),
    ]},
    {"sec": "Lacuna e proposta", "pars": [
      ("escrito", "A maioria dos trabalhos detecta ou classifica depois do impacto; antecipar é pouco explorado.",
       ["FernandesJr2022", "Vargas2019PhD", "Rolim2024TCC"],
       "Reforço sugerido: o trabalho anterior do mesmo grupo descartou a classe 3 por não ter período normal (Rolim2024TCC, p. 42). É a lacuna exata que este TCC ocupa."),
      ("escrito", "O repositório 3W como base da proposta, com sensores ao longo do tempo e eventos de slugging; modelos para antecipar com confiabilidade.",
       ["Vargas2019Dataset", "GitHub3W2019", "Vargas2026Dataset2"],
       "Atualizar para a versão 2.0.0 do 3W, que é a usada (Vargas2026Dataset2, p. 11: 2.228 instâncias, 1.119 reais)."),
      ("escrever", "Contribuição do trabalho: comparar XGBoost (estatísticas da janela) e LSTM (sequência), explicar cada alerta com SHAP e justificar os parâmetros com planejamento de experimentos.",
       ["Grinsztajn2022Trees", "Hochreiter1997LSTM", "Lundberg2017", "MontgomeryRunger2021"],
       "Parágrafo novo: fecha a introdução dizendo o que é original aqui."),
    ]},
    {"sec": "Objetivos", "pars": [
      ("escrito", "Objetivo geral: desenvolver e comparar modelos para o prognóstico do severe slugging, da detecção reativa à predição proativa.", [], ""),
      ("escrever", "Revisar os objetivos específicos: (c) métricas passam a incluir F1 em três formas (classe slugging, macro e micro) e PR-AUC; (d) 'generalização entre poços' fica limitada pelos dados (praticamente um poço real com slugging); (f) novo: justificar os parâmetros de pré-processamento com planejamento de experimentos.",
       ["Sokolova2009Metrics", "Saito2015PR", "MontgomeryRunger2021"],
       "O item (d) promete mais do que os dados permitem; reescrever com honestidade (ver limitação na Conclusão)."),
    ]},
  ]},
  {"cap": "2. Revisão bibliográfica", "secoes": [
    {"sec": "2.1 Severe slugging em poços offshore", "pars": [
      ("escrito", "O que é o severe slugging: acúmulo de líquido na base do riser, compressão do gás, expulsão do tampão e recomeço do ciclo.",
       ["Theyab2018Slug", "Vargas2019Dataset", "Marins2021RF", "Pedersen2017SlugReview", "Banjara2025SevereSlug", "Alameedy2025SlugReview"], "Vargas2019Dataset, p. 3; Pedersen2017SlugReview, p. 271 e 272 (4 etapas); Banjara2025SevereSlug, p. 1 e 2 (etapas lentas e rápidas); Alameedy2025SlugReview, p. 78 e 82."),
      ("escrever", "As duas marcas do fenômeno: periodicidade bem definida (cerca de 30, 45 ou 60 min na literatura; cerca de 85 min no WELL-00014) e intensidade alta. O ciclo tem 4 etapas (formação da golfada, produção, expulsão e surto de gás ou retorno do líquido), as duas primeiras lentas e as duas últimas rápidas, o que dá o dente de serra da pressão.",
       ["Vargas2019Dataset"], "Vargas2019Dataset, seção 2.1. Este parágrafo prepara a justificativa da janela de 30 min."),
      ("escrever", "Consequências: produção instável, golpes de pressão, desgaste de equipamentos e paradas.",
       ["Theyab2018Slug", "DiMeglio2012Slugging"], ""),
      ("escrever", "Formas de controle e mitigação (ex.: atuação na choke) e por que antecipar ajuda; detecção precoce e do início do slugging na literatura (De Maman et al., 2024; Casolo, 2022).",
       ["DiMeglio2012Slugging", "Vargas2019Dataset", "Alameedy2025SlugReview", "Chen2025SlugMitigation", "DeMaman2024EarlySlug", "Casolo2022Topological"], "Vargas2019Dataset, p. 3 e 4; Alameedy2025SlugReview, p. 87 e 88 (choke); Chen2025SlugMitigation, p. 6; DeMaman2024EarlySlug, p. 1 e 2; Casolo2022Topological, p. 1 e 10 (início do slugging)."),
    ]},
    {"sec": "2.2 A base de dados 3W", "pars": [
      ("escrito", "Antes do 3W faltavam dados públicos; o 3W mudou isso.", ["Vargas2019PhD", "Vargas2019Dataset"], ""),
      ("escrever", "Composição do 3W 2.0.0: instâncias reais, simuladas (OLGA) e desenhadas; variáveis e rótulos.",
       ["Vargas2026Dataset2", "OLGA2019"], "Vargas2026Dataset2, p. 11, Tabela 6."),
      ("escrever", "Dificuldades reais dos dados: valores faltantes e sensores congelados.",
       ["Vargas2019Dataset", "Rolim2024TCC"], "Vargas2019Dataset, seção 1."),
      ("escrever", "O benchmark proposto: regras de avaliação, F1 como métrica principal, média e desvio entre rodadas.",
       ["Vargas2019Dataset"], "Vargas2019Dataset, seção 4.1, Regra 4."),
      ("escrever", "Trabalhos que usaram o 3W e o que cada um fez; a classe 3 ficou de fora em trabalhos anteriores.",
       ["Marins2021RF", "Turan2021Classification", "FernandesJr2024OneClass", "Bayazitova2024DNN", "Rolim2024TCC"], "Rolim2024TCC, p. 42."),
    ]},
    {"sec": "2.3 Janela deslizante e extração de características", "pars": [
      ("escrever", "A janela deslizante transforma a série temporal em exemplos de classificação; o tamanho da janela é um hiperparâmetro.",
       ["Turan2021Classification", "Han2011DM"], "Turan2021Classification, p. 2."),
      ("escrever", "Estatísticas por janela usadas no 3W: média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana e quartis.",
       ["Marins2021RF", "Turan2021Classification"], "Marins2021RF, seção 3.1."),
      ("escrever", "Extração de características × sequência crua: quando cada abordagem é usada.",
       ["FernandesJr2024OneClass", "Bayazitova2024DNN"], "FernandesJr2024OneClass, p. 1; Bayazitova2024DNN, p. 13."),
    ]},
    {"sec": "2.4 Árvores de decisão e XGBoost", "pars": [
      ("escrever", "Boosting de árvores e o XGBoost (objetivo regularizado, dados esparsos, uso em competições).",
       ["Chen2016XGBoost", "Breiman1996Bagging"], "Chen2016XGBoost, p. 1 e 2. Corrigir no texto atual: a frase de que o XGBoost domina competições está citando Pedregosa2011Sklearn; a fonte certa é Chen2016XGBoost."),
      ("escrever", "Por que árvores em dados tabulares de porte médio.", ["Grinsztajn2022Trees"], "Grinsztajn2022Trees, p. 1."),
      ("escrever", "Propriedades úteis: insensíveis à escala das entradas, lidam com faltantes e com entradas irrelevantes.",
       ["Hastie2009ESL"], "Hastie2009ESL, seção 10.7, Tabela 10.1, p. 351."),
    ]},
    {"sec": "2.5 Redes recorrentes e LSTM", "pars": [
      ("escrito", "Redes recorrentes e LSTM para sequências temporais.", ["Goodfellow2016DL", "Hochreiter1997LSTM"],
       "Somar a fonte original da LSTM (Hochreiter1997LSTM, p. 1) ao livro."),
      ("escrever", "A LSTM padrão: portões e a importância do portão de esquecimento.", ["Greff2017LSTM"], "Greff2017LSTM, p. 1."),
      ("escrever", "LSTM em classificação de séries temporais e aplicada ao 3W.", ["Karim2018LSTMFCN", "Bayazitova2024DNN"], ""),
    ]},
    {"sec": "2.6 Avaliação de classificadores", "pars": [
      ("escrever", "Precisão, recall e F1; médias micro e macro (a micro favorece a classe maior).",
       ["Sokolova2009Metrics", "Rolim2024TCC"], "Sokolova2009Metrics, seção 1 e p. 430; Rolim2024TCC, p. 46."),
      ("escrever", "Curva precisão-recall em dados desbalanceados.", ["Saito2015PR"], "Saito2015PR, p. 1."),
      ("escrever", "Desbalanceamento de classes e aprendizagem sensível ao custo.", ["Johnson2019Imbalance"], "Johnson2019Imbalance, p. 1."),
      ("escrever", "Vazamento de dados: pré-processamento com o teste e falta de independência entre treino e teste.",
       ["Kapoor2023Leakage"], "Kapoor2023Leakage, L1.2 e L3.2."),
      ("escrever", "Comparação estatística entre classificadores (Wilcoxon, Friedman, diagrama CD).", ["Demsar2006Stats"], "Demsar2006Stats, p. 1 e 8."),
      ("escrever", "Bootstrap: sortear de novo, com reposição, os dados de treino para medir quanto o resultado varia; erro-padrão como desvio das rodadas e intervalo de confiança pelos percentis; com dados de origens diferentes, sortear cada grupo separadamente; quantas rodadas usar.",
       ["Efron1986Bootstrap", "Hastie2009ESL"], "Efron1986Bootstrap, p. 56 (eq. 2.4), p. 62 e 63 (grupos) e p. 72 (1.000 rodadas para intervalos); Hastie2009ESL, seção 7.11, p. 249. Método com nome usado no TCC: explicar aqui antes de usar na Metodologia."),
      ("escrever", "Regra do um erro-padrão: entre modelos que empatam dentro do erro da medida, ficar com o mais simples.",
       ["Hastie2009ESL", "Cawley2010Overfitting"], "Hastie2009ESL, seção 7.10, p. 244; Cawley2010Overfitting, p. 2080 (variância da estimativa de desempenho)."),
      ("escrever", "Separação e limiar: a PR-AUC mede se o modelo ordena as classes, sem limiar; F1, precisão e recall dependem do limiar escolhido.",
       ["Saito2015PR", "Sokolova2009Metrics"], "Saito2015PR, p. 1 e 7. Prepara a leitura do achado da Parte 9 (separação perfeita, erro só no limiar)."),
    ]},
    {"sec": "2.7 Planejamento de experimentos", "pars": [
      ("escrever", "Experimento fatorial, efeito principal e interação; por que mudar um fator de cada vez pode enganar.",
       ["MontgomeryRunger2021"], "MontgomeryRunger2021, p. 285 e 287."),
      ("escrever", "Fase exploratória (screening) e fase de otimização; fatorial fracionário e superfície de resposta.",
       ["MontgomeryRunger2021", "LujanMoreno2018DOE"], "MontgomeryRunger2021, p. 283 e 284; LujanMoreno2018DOE, seções 1 e 4."),
      ("escrever", "Ajuste de parâmetros em aprendizado de máquina: busca aleatória e peso de cada hiperparâmetro.",
       ["Bergstra2012Random", "Probst2019Tunability", "Bartz2023Tuning"], ""),
    ]},
    {"sec": "2.8 Inteligência artificial explicável", "pars": [
      ("escrito", "SHAP: contribuição de cada variável para cada previsão.", ["Lundberg2017"], "Lundberg2017, p. 1."),
      ("escrever", "Kernel SHAP (qualquer modelo) e Deep SHAP (redes neurais): o que permite explicar o XGBoost e a LSTM.", ["Lundberg2017"], "Lundberg2017, p. 5."),
    ]},
    {"sec": "2.9 Detecção de picos e ruído no alvo (camada B)", "pars": [
      ("escrever", "O pico de pressão como marco físico do ciclo: fim do acúmulo de líquido, logo antes do blowout; por que prever o próximo pico é prever a golfada.",
       ["Pedersen2017SlugReview", "Alameedy2025SlugReview", "Casolo2022Topological"], "Pedersen2017SlugReview, p. 271 e 272 (4 etapas); Alameedy2025SlugReview, p. 82; Casolo2022Topological, p. 2 (pressão máxima quando o líquido enche o riser)."),
      ("escrever", "Detectores de picos: os gerais dependem de parâmetros escolhidos pelo usuário (janela, limiar, proeminência); o AMPD não tem parâmetros e foi feito para sinais periódicos e quase periódicos com ruído, com o limite de a maior frequência não passar de 4 vezes a menor.",
       ["Scholkmann2012AMPD", "Virtanen2020SciPy"], "Scholkmann2012AMPD, p. 589 (o problema dos parâmetros), p. 589 e 590 (algoritmo e limite de 4 vezes), p. 597 e 598 (pico pequeno perdido), p. 599 (comparar com outros detectores como trabalho futuro). Virtanen2020SciPy, p. 263, só como citação do software (find_peaks). Método com nome usado no TCC: explicar aqui."),
      ("escrever", "Ruído no rótulo: o que acontece quando o alvo de treino está errado (pior que ruído nas variáveis; boosting de árvores é sensível); os três caminhos (modelos robustos, filtragem, modelos tolerantes); filtro por consenso de vários métodos; o erro medido fica enviesado se a avaliação também tem alvo errado.",
       ["Frenay2014LabelNoise"], "Frenay2014LabelNoise, p. 845, 848, 849, 850, 851 a 856, 862 e 863. Declarar que o artigo é de classificação e que o uso no TCC é por analogia (alvo numérico)."),
    ]},
  ]},
  {"cap": "3. Metodologia", "secoes": [
    {"sec": "3.1 Ambiente e base de dados", "pars": [
      ("escrever", "Ambiente reprodutível (Python, versões travadas) e o recorte do 3W: classes 0 e 3, com o inventário (594 normais; 106 de slugging, 32 reais e 74 simuladas).",
       ["Vargas2026Dataset2", "Pedregosa2011Sklearn", "Rolim2024TCC"], "Números da Fase 0 e 1 (docs/dossie-metodologico)."),
    ]},
    {"sec": "3.2 Caracterização dos dados", "pars": [
      ("escrever", "Assinatura do slugging pela variabilidade das pressões (desvio-padrão), não pelo nível.", ["Vargas2019Dataset"], "Fase 1."),
      ("escrever", "Periodicidade medida por 4 métodos (FFT 1 a 60 min, FFT 1 a 180 min, autocorrelação e picos no tempo): no WELL-00014 o ciclo real tem cerca de 80 a 89 min; a FFT com teto de 60 min dava 41 min, que era a harmônica (tira-teima de 30/11/2026, figura ritmo_tira_teima_periodo.png). Simulado: cerca de 48 a 53 min. Mais longo que a faixa típica de 30 a 60 min.", ["Vargas2019Dataset"], "Vargas2019Dataset, seção 2.1."),
    ]},
    {"sec": "3.3 Limpeza", "pars": [
      ("escrever", "P-PDG zerado vira ausente; sensores congelados (≥ 60 s) viram ausentes; só lacunas de até 30 s são interpoladas; variável com mais de 50% ausente fica indisponível na instância.",
       ["Vargas2019Dataset", "Rolim2024TCC"], "Os limiares de 30 e 60 s ainda serão justificados pelo planejamento de experimentos."),
    ]},
    {"sec": "3.4 Janelamento e divisão dos dados", "pars": [
      ("aguarda", "Janela de 30 min (1.800 amostras) e passo de 60 s [JUSTIFICATIVA EM REVISÃO desde 30/11/2026: com o ciclo real de cerca de 85 min, 30 min cobrem cerca de 1/3 do ciclo, não 2/3; o tamanho da janela vai ser decidido no DOE]; com a justificativa da periodicidade.",
       ["Vargas2019Dataset", "Turan2021Classification", "Marins2021RF"], "Vargas2019Dataset, seção 2.1; Marins2021RF, seção 5."),
      ("escrever", "Escolha dos 3 sensores por disponibilidade nas duas classes e para evitar vazamento.", ["Kapoor2023Leakage"], ""),
      ("escrever", "Rótulo por instância; divisão por instância; validação e teste só com dados reais.",
       ["Kapoor2023Leakage", "Vargas2019Dataset"], "Kapoor2023Leakage, L3.2."),
    ]},
    {"sec": "3.5 Extração de características", "pars": [
      ("escrever", "As 10 estatísticas por sensor (9 de Marins + amplitude), as convenções de cálculo e o cálculo em precisão dupla.",
       ["Marins2021RF"], "Marins2021RF, seção 3.1; teste de bolso e conferência com a SciPy no notebook 04."),
    ]},
    {"sec": "3.6 Modelos", "pars": [
      ("escrever", "Baseline dummy como piso de comparação.", ["Pedregosa2011Sklearn", "Rolim2024TCC"], "Rolim2024TCC, p. 40."),
      ("escrever", "XGBoost sobre as 30 features, sem normalização, com peso maior para a classe minoritária.",
       ["Chen2016XGBoost", "Hastie2009ESL", "Johnson2019Imbalance"], ""),
      ("escrever", "LSTM sobre a sequência (entrada 3D), normalização ajustada só no treino.",
       ["Hochreiter1997LSTM", "Greff2017LSTM", "Bayazitova2024DNN", "Kapoor2023Leakage"], ""),
    ]},
    {"sec": "3.7 Planejamento de experimentos", "pars": [
      ("aguarda", "Fatores, níveis, desenho escolhido (fatorial fracionário ou outro), réplicas por semente e ANOVA.",
       ["MontgomeryRunger2021", "LujanMoreno2018DOE"], "Depende da escolha do desenho (docs/dossie-metodologico/plano-doe-opcoes.md)."),
    ]},
    {"sec": "3.8 Avaliação e explicabilidade", "pars": [
      ("escrever", "F1 em três formas, PR-AUC, matriz de confusão e várias sementes; teste estatístico para comparar os modelos.",
       ["Vargas2019Dataset", "Sokolova2009Metrics", "Saito2015PR", "Demsar2006Stats"], ""),
      ("escrever", "Regra de desempate fixada antes de ver os resultados: o modelo de 12 features (só oscilação) vira o principal se ficar a até 1 erro-padrão do de 30; erro-padrão por bootstrap de 1.000 rodadas, sorteando os arquivos do treino dentro de cada grupo (poço × classe); intervalo de 95% da diferença pelos percentis.",
       ["Hastie2009ESL", "Efron1986Bootstrap", "Cawley2010Overfitting"], "Hastie2009ESL, p. 244 e 249; Efron1986Bootstrap, p. 56, 62, 63 e 72. Decisões do Caio de 30/11 e 01/12 (guia 4). Dizer que a regra foi fixada ANTES, por isso é aplicada mesmo com a validação no teto."),
      ("escrever", "SHAP no melhor modelo.", ["Lundberg2017"], ""),
    ]},
    {"sec": "3.9 Reformulação do problema a partir dos dados (MARCO da Fase 4)", "pars": [
      ("escrever", "MARCO. A sequência que levou à reformulação: dummy (piso) → XGBoost acerta 100% na validação (teto, porque classe = poço) → testes de generalização → conferência dos rótulos do 3W → nenhuma instância da classe 3 tem período normal ou transitório antes do evento (0 de 32 reais), enquanto as classes 1, 2, 5, 6, 7, 8 e 9 têm. O transitório do 3W foi pensado como pré-evento para a classificação antecipada; sem ele, só é possível reconhecer o slugging em andamento, com qualquer modelo.",
       ["Vargas2019Dataset", "Marins2021RF", "Geirhos2020Shortcut", "Saeb2017UseCase"], "Vargas2019Dataset, p. 5 (rótulos por instante; transitório = pré-evento) e p. 6 (sem rótulo fica como está); Marins2021RF, p. 9 (classes 0, 3 e 4 sem transitório). Nota completa: docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md."),
      ("escrever", "A decisão: duas camadas. (A) Detecção precoce: reconhecer o slugging com 30 min de sinal, contra a janela de 5 h usada pelos especialistas para confirmar; (B) Prognóstico: durante o slugging, prever quantos minutos faltam para o próximo pico de pressão, sempre comparando com a regra simples 'o próximo pico vem um período depois do último'.",
       ["Vargas2019Dataset", "Pedersen2017SlugReview", "Hyndman2006Forecast"], "Vargas2019Dataset, p. 3 (periodicidade; agir com antecedência) e seção 2.3, Tabela 1, p. 4 (janela de 5 h). Pedersen2017SlugReview (4 etapas do ciclo) e Hyndman2006Forecast (erro de previsão) ainda por fichar/baixar."),
      ("escrever", "Opções descartadas e por quê: prever o início do slugging a partir de outros eventos (hidrato ou instabilidade), porque o 3W não rotula essa passagem; trocar a palavra do título, porque a camada B mantém o prognóstico.",
       ["Vargas2019Dataset", "Marins2021RF"], "Vargas2019Dataset, p. 4 (instabilidade pode evoluir para severe slugging); Marins2021RF, p. 8 (hidrato confundido com slugging)."),
    ]},
    {"sec": "3.10 Camada B: o alvo (minutos até o próximo pico)", "pars": [
      ("escrever", "Sinal e período: P-TPT a 1 Hz dos 106 arquivos de slugging limpos (32 reais, 74 simulados); período de cada arquivo pela autocorrelação calculada pela FFT (o do AMPD quando a autocorrelação não tem pico, em 6 simulados).",
       ["Virtanen2020SciPy", "Vargas2026Dataset2"], "src/camada_b_alvo.py, blocos 2 e 3; janelas sem a primeira hora Desconhecida (Vargas2026Dataset2, p. 5)."),
      ("escrever", "Dois detectores independentes: D1 (find_peaks; média móvel de 60 s, distância mínima de 50% do período, proeminência de 30% da amplitude entre os percentis 5 e 95) e D2 (AMPD, sem parâmetros, em sinal resumido a 1 ponto a cada 30 s). Conferência: período pelos picos × autocorrelação (± 15%) e concordância D1 × D2 (picos a menos de 15% do período); grade de 45 combinações dos parâmetros do D1.",
       ["Scholkmann2012AMPD", "Virtanen2020SciPy"], "Os valores do D1 não têm artigo próprio: justificar pela grade (results/camada_b_sensibilidade.csv) e pela concordância com o AMPD. Decisão 14 do guia 4 (fechada em 02/12: mantidos)."),
      ("escrever", "O alvo e a causalidade: alvo = minutos do fim da janela até o próximo pico do D1; um pico só é confirmado quando a pressão cai 30% da amplitude abaixo dele (de 10 a 13 min depois), e a regra simples e a variante B2 só usam picos confirmados até o fim da janela.",
       ["Hyndman2006Forecast", "Kapoor2023Leakage"], "Regra periódica simples = último pico confirmado + último período (ingênuo sazonal, Hyndman2006Forecast, p. 684); sem futuro nas entradas (Kapoor2023Leakage)."),
      ("escrever", "Tratamento dos arquivos com detecção duvidosa (15 arquivos: 12 simulados com 'corcova' e 3 do WELL-00014 com poucos picos): filtro por consenso por pico, ou seja, só entram as janelas cujo próximo pico os dois detectores acham (decisão do Caio, 02/12), com todas as janelas rodadas à parte como checagem de sensibilidade.",
       ["Frenay2014LabelNoise", "Scholkmann2012AMPD"], "Decisão 15 do guia 4 (fechada em 02/12); Frenay2014LabelNoise, p. 849 a 856 (boosting sensível, consenso conservador, tirar é melhor que corrigir) e p. 850 e 862 (rótulo errado engana a avaliação). Ficam 58.897 + 4.359 janelas no treino, 899 na validação e 728 no teste."),
    ]},
  ]},
  {"cap": "4. Resultados e discussão", "secoes": [
    {"sec": "4.1 Caracterização", "pars": [
      ("escrever", "Composição da amostra e a concentração do slugging real num único poço (cerca de 97% no WELL-00014).", ["Vargas2026Dataset2"], "Relatório de discussões, Partes 1 a 3."),
      ("escrever", "A assinatura (desvio-padrão das pressões) e a periodicidade real (WELL-00014 com cerca de 80 a 89 min; os 41 min da Fase 1 eram a harmônica), comparadas com a literatura; errata do pôster do CIC.", ["Vargas2019Dataset"], "Figuras do pôster do CIC."),
    ]},
    {"sec": "4.2 Qualidade e limpeza", "pars": [
      ("escrever", "Disponibilidade das variáveis depois da limpeza e por que P-PDG e ABER-CKP ficaram de fora; a correção da interpolação.", ["Vargas2019Dataset", "Kapoor2023Leakage"], "Relatório, P4.1."),
    ]},
    {"sec": "4.3 Janelamento", "pars": [
      ("escrever", "Composição dos conjuntos; slugging como maioria das janelas; 87% simulado; validação e teste só reais.", [], "Relatório, P4.2."),
    ]},
    {"sec": "4.4 Características por janela", "pars": [
      ("escrever", "Desvio-padrão da P-TPT: mediana de 15 kPa no normal e 505 kPa no slugging (validação); o achado da precisão numérica.", ["Marins2021RF"], "Relatório, P4.5."),
      ("escrever", "Atalho de nível: na validação e no teste, classe = poço; o nível da temperatura separa com AUC = 1,000 só ali (0,55 no treino), enquanto desvio e amplitude da P-TPT separam nos três conjuntos e dentro do mesmo poço. O slugging é efeito de pressão.", ["Geirhos2020Shortcut", "Kapoor2023Leakage"], "Relatório, Parte 5 (P5.1 e P5.2). Declarar que o WELL-00001 só tem 1 arquivo de slugging."),
    ]},
    {"sec": "4.5 Baseline e o teto da validação", "pars": [
      ("escrever", "Baseline: o dummy tira F1 de slugging 0,70 e PR-AUC 0,538 (piso); o XGBoost (padrões de Probst et al.) tira 1,000 com 30 e com 12 features: a validação satura porque nela classe = poço.",
       ["Pedregosa2011Sklearn", "Chen2016XGBoost", "Probst2019Tunability", "Saito2015PR"], "results/baseline_dummy.csv e results/xgboost_passo2.csv; Saito2015PR, p. 7 (piso da PR-AUC)."),
      ("escrever", "Desempate 30 × 12 (resultado e limitação): com os poços normais extras (split v2) a validação continua no teto (F1 1,000 e 0,999); pelo bootstrap, erro-padrão 0,0001 (30) e 0,0165 (12), e a regra mantém o de 30 como principal NA VALIDAÇÃO; IC 95% da diferença de 0,000 a 0,047. O 12 separa as classes em todas as rodadas (PR-AUC = 1) e erra só pelo limiar. Limitação: o slugging da validação é do mesmo poço do treino, então ela não discrimina as versões; a diferença aparece nos testes de poço novo (4.6).",
       ["Hastie2009ESL", "Efron1986Bootstrap", "Saito2015PR", "Geirhos2020Shortcut"], "results/bootstrap_desempate_resumo.csv; relatório de discussões, Parte 9; guia 4, seção do resultado do desempate."),
    ]},
    {"sec": "4.6 Testes de generalização (poço novo, origem, simulado, tempo, normais novos)", "pars": [
      ("escrever", "Teste 1 (poço novo, sem a pista do poço): recall 0,43 com 30 features contra 0,89 com 12, sem falso alarme.",
       ["Saeb2017UseCase", "Roberts2017BlockCV", "Leinonen2024LSO", "Geirhos2020Shortcut"], "testes/teste1_poco_novo_well00001/README.md."),
      ("escrever", "Teste 3 (adivinhar a origem): real e simulado são quase perfeitamente distinguíveis; no OLGA a P-MON-CKP quase não oscila.",
       ["Leinonen2024LSO", "Marins2021RF"], "testes/teste3_adivinhar_a_origem/README.md; Leinonen2024LSO, p. 11 e 14."),
      ("escrever", "Teste 2 (impacto do simulado, benchmark do 3W): no poço novo, 30 features treinado só com real tem F1 = 0; 12 features fica entre 0,93 e 0,94; o simulado sozinho falha nos slugging fracos.",
       ["Vargas2019Dataset", "Marins2021RF"], "testes/teste2_impacto_do_simulado/README.md; Vargas2019Dataset, p. 7."),
      ("escrever", "Teste 5 (futuro do mesmo poço): F1 0,998 com 30 e 0,972 com 12; a vantagem do de 30 vem da identidade do poço.",
       ["Saeb2017UseCase", "Roberts2017BlockCV"], "testes/teste5_temporal_mesmo_poco/README.md."),
      ("escrever", "Teste 4 (normal de poço novo): com normal de um poço só no treino, alarme falso de 87% (30) e 45% (12); com outros poços normais no treino, 36% e 12%.",
       ["Roberts2017BlockCV", "Saeb2017UseCase"], "testes/teste4_pocos_normais_extras/README.md."),
      ("escrever", "Teste 6 (só pressões): tirar toda a temperatura não ajuda; o atalho é o nível dela, que a versão de 12 já exclui.",
       ["Geirhos2020Shortcut", "Roberts2017BlockCV"], "testes/teste6_so_pressoes/README.md."),
    ]},
    {"sec": "4.7 O MARCO: por que o problema foi reformulado", "pars": [
      ("escrever", "Evidência do marco: tabela de rótulos por classe (classe 3 sem o antes); a primeira hora Desconhecida em TODO arquivo real do 3W (Vargas et al., 2026, p. 5), retirada e com tudo refeito (antes × depois: recall do modelo de 12 no poço novo de 0,89 a 1,00; o atalho do de 30 continua); o período real corrigido (cerca de 85 min no WELL-00014); os ciclos regulares dentro do slugging e o contraste entre o teto da validação e os testes.",
       ["Vargas2019Dataset", "Vargas2026Dataset2", "Marins2021RF"], "results/marco_rotulos_por_classe.csv; results/comparacao_primeira_hora.csv; results/periodo_ciclos_por_arquivo.csv; dossiê do marco, seções 3 e 8."),
    ]},
    {"sec": "4.8 Camada A: detecção precoce", "pars": [
      ("aguarda", "Acerto em função do tamanho da janela (5, 10, 15 e 30 min), dentro do DOE: com quantos minutos o modelo reconhece o slugging, frente às 5 h dos especialistas.",
       ["Vargas2019Dataset", "MontgomeryRunger2021", "LujanMoreno2018DOE", "Xu2023SignalSelection", "Casolo2022Topological", "Turan2021Classification"], "Níveis propostos 10, 30, 45 e 90 min (frações e múltiplos do período): Xu2023SignalSelection, p. 8 e 15; Casolo2022Topological, p. 6; Turan2021Classification, p. 4; Vargas2019Dataset, Tabela 1, p. 4. Plano: dossiê fase-4-plano-pos-tira-teima.md, seção 1."),
    ]},
    {"sec": "4.9 Camada B: prognóstico do próximo pico", "pars": [
      ("escrever", "Passo 1, o alvo: os picos se conferem (WELL-00014: período 80,6 min pelos picos × 79,7 pela autocorrelação, concordância D1 × D2 de 1,00, ciclo com variação de 4%); os parâmetros do D1 quase não importam (68% a 73% dos arquivos com concordância ≥ 0,9 em quase toda a grade); 67.580 janelas com alvo (mediana de 32 min no real, máximo de 99); a regra simples erra cerca de 14 min quando o período muda; 15 arquivos com detecção duvidosa, nenhum no teste.",
       ["Scholkmann2012AMPD", "Frenay2014LabelNoise", "Hyndman2006Forecast"], "Relatório de discussões, Parte 10; results/camada_b_picos_por_arquivo.csv; results/camada_b_sensibilidade.csv."),
      ("aguarda", "Minutos até o próximo pico: XGBoost contra a regra simples (um período depois do último pico), por arquivo, real e simulado.",
       ["Pedersen2017SlugReview", "Banjara2025SevereSlug", "Alameedy2025SlugReview", "Hyndman2006Forecast", "Vargas2019Dataset"], "Desenho: dossiê fase-4-plano-pos-tira-teima.md, seção 2 (alvo, regra periódica simples, B1 e B2, MAE e MAE relativo: Hyndman2006Forecast, p. 684 e 687)."),
    ]},
    {"sec": "4.10 XGBoost × LSTM nas duas camadas", "pars": [
      ("aguarda", "As duas camadas com a LSTM e a comparação estatística.", ["Hochreiter1997LSTM", "Demsar2006Stats", "Grinsztajn2022Trees"], ""),
    ]},
    {"sec": "4.11 SHAP", "pars": [
      ("aguarda", "O que explica a detecção e o que explica a previsão do pico.", ["Lundberg2017"], ""),
    ]},
  ]},
  {"cap": "5. Conclusão", "secoes": [
    {"sec": "Conclusão", "pars": [
      ("aguarda", "Síntese dos resultados frente a cada objetivo.", [], ""),
      ("escrever", "Limitações: nenhuma instância da classe 3 tem o período antes do evento (só detecção em andamento e previsão de ciclo); a primeira hora de cada arquivo real de slugging está sem rótulo; praticamente um poço real com slugging; a versão 2.0.0 manteve 32 instâncias reais de slugging; na validação e no teste, classe = poço.", ["Vargas2026Dataset2", "Geirhos2020Shortcut"], "Relatório, P5.1 e P5.4."),
      ("escrever", "Trabalhos futuros: prever o início do slugging a partir de eventos precursores (instabilidade de fluxo, hidrato), se houver dados rotulados dessa passagem; implantação em tempo real, mitigação pela choke, mais poços reais.", ["DiMeglio2012Slugging"], ""),
    ]},
  ]},
]

# -----------------------------------------------------------------------------
# FIGURAS: onde cada imagem entra (chave = começo do tópico do parágrafo).
# Arquivos em results/reports/figs/ (índice em results/reports/figs/LEIA-ME.md).
# -----------------------------------------------------------------------------
FIGURAS = {
    "O que é o severe slugging": ["ilustracao_ciclo_severe_slugging_ia.png (declarar na legenda: ilustração gerada com IA)"],
    "Ambiente reprodutível": ["metodo_fluxograma_pipeline.png"],
    "Escolha dos 3 sensores": ["ilustracao_sensores_3w_ia.png (declarar na legenda: ilustração gerada com IA)"],
    "Janela de 30 min (1.800 amostras)": ["metodo_janela_deslizante_30min.png"],
    "Composição da amostra": ["dados_contagem_instancias_classe_origem.png", "dados_duracao_gravacoes.png"],
    "A assinatura (desvio-padrão": ["assinatura_desvio_ptpt_pmonckp_cic.png", "ritmo_periodo_dominante_cic.png", "ritmo_espectro_frequencia.png", "ritmo_autocorrelacao.png", "origem_periodo_real_vs_simulado.png (opcional: real x simulado)"],
    "Disponibilidade das variáveis": ["qualidade_buracos_nan_29_variaveis.png", "qualidade_congelados_29_variaveis.png", "qualidade_selecao_variaveis_benchmark.png"],
    "Atalho de nível: na validação": ["atalho_auc_nivel_vs_oscilacao.png"],
    "O pico de pressão como marco": ["camada_b_picos_sobre_sinal.png (painel do WELL-00014)"],
    "Detectores de picos: os gerais": ["camada_b_picos_sobre_sinal.png (último painel: onde o AMPD e o find_peaks discordam)"],
    "Dois detectores independentes": ["camada_b_conferencia_detectores.png"],
    "O alvo e a causalidade": ["camada_b_alvo_dente_de_serra.png"],
    "Tratamento dos arquivos com detecção": ["camada_b_distribuicao_alvo.png"],
    "Passo 1, o alvo": ["camada_b_picos_sobre_sinal.png", "camada_b_conferencia_detectores.png", "camada_b_alvo_dente_de_serra.png", "camada_b_distribuicao_alvo.png"],
    "Bootstrap: sortear de novo": ["metodo_bootstrap_por_grupo.png (esquema com uma rodada real)"],
    "Regra de desempate fixada antes": ["metodo_bootstrap_por_grupo.png"],
    "Desempate 30 × 12": ["desempate_regra_um_erro_padrao.png (a decisão)", "desempate_separacao_perfeita_limiar.png (o achado do limiar)", "results/bootstrap_desempate_resumo.csv (tabela)"],
    "Separação e limiar": ["desempate_separacao_perfeita_limiar.png (como exemplo)"],
    "MARCO. A sequência": ["marco_mudanca_de_rota.png (painéis a1 e a2: o antes × só o durante)"],
    "Evidência do marco": ["marco_mudanca_de_rota.png (todos os painéis)", "results/marco_rotulos_por_classe.csv (tabela)", "rotulo_primeira_hora_desconhecida.png", "rotulo_antes_depois_primeira_hora.png", "ritmo_tira_teima_periodo.png"],
    "Periodicidade medida por 4 métodos": ["ritmo_tira_teima_periodo.png"],
    "Teste 1 (poço novo": ["testes/teste1_poco_novo_well00001/figura_teste1.png"],
    "Teste 3 (adivinhar": ["testes/teste3_adivinhar_a_origem/figura_teste3.png"],
    "Teste 2 (impacto": ["testes/teste2_impacto_do_simulado/figura_teste2.png"],
    "Teste 5 (futuro": ["testes/teste5_temporal_mesmo_poco/figura_teste5.png"],
    "Teste 4 (normal": ["testes/teste4_pocos_normais_extras/figura_teste4.png"],
    "Teste 6 (só pressões": ["testes/teste6_so_pressoes/figura_teste6.png"],
    "Acerto em função do tamanho da janela": ["(a gerar no DOE) acerto × janela"],
    "Minutos até o próximo pico": ["(a gerar na camada B) previsão × regra simples, por arquivo"],
    "As duas camadas com a LSTM": ["(a gerar na Fase 5) XGBoost × LSTM nas camadas A e B"],
    "Desvio-padrão da P-TPT: mediana": ["(a gerar) boxplot do desvio-padrão da P-TPT por classe a partir das 30 features"],
    "Planejamento de experimentos: ANOVA": ["(a gerar) gráfico de efeitos principais, gráfico de interação e superfície de resposta"],
    "XGBoost × LSTM": ["(a gerar) boxplot do F1 por semente, diagrama de diferença crítica, curva precisão-recall"],
    "SHAP: qual sensor": ["(a gerar) importância SHAP"],
}

ROTULO = {"escrito": ("✅ escrito", "#2a9d8f"), "escrever": ("✏️ a escrever", "#e9a72c"), "aguarda": ("⏳ aguarda resultado", "#8895a7")}  # texto e cor de cada status


def montar_html():  # monta a página inteira a partir do ROTEIRO
    total = sum(len(s["pars"]) for c in ROTEIRO for s in c["secoes"])  # total de parágrafos do roteiro
    cont = {k: sum(1 for c in ROTEIRO for s in c["secoes"] for p in s["pars"] if p[0] == k) for k in ROTULO}  # quantos em cada status
    partes = []  # lista de pedaços de HTML
    for cap in ROTEIRO:  # percorre os capítulos
        partes.append(f'<h2>{escape(cap["cap"])}</h2>')  # título do capítulo
        for sec in cap["secoes"]:  # percorre as seções
            partes.append(f'<h3>{escape(sec["sec"])}</h3><ol class="pars">')  # título da seção e início da lista de parágrafos
            for status, topico, cites, obs in sec["pars"]:  # percorre os parágrafos
                rot, cor = ROTULO[status]  # rótulo e cor do status
                cit = " ".join(f"<code>\\cite{{{escape(c)}}}</code>" for c in cites) or "<i>sem citação obrigatória</i>"  # chaves para citar
                obs_html = f'<div class="obs">💡 {escape(obs)}</div>' if obs else ""  # observação, se houver
                figs = [f for chave, lista in FIGURAS.items() if topico.startswith(chave) for f in lista]  # figuras indicadas para este parágrafo
                fig_html = (f'<div class="fig">🖼️ <b>Figura:</b> ' + " · ".join(f"<code>{escape(f)}</code>" for f in figs) + "</div>") if figs else ""  # linha das figuras
                partes.append(f'<li><span class="st" style="background:{cor}">{rot}</span> <b>Tópico:</b> {escape(topico)}'
                              f'<div class="cit"><b>Citar:</b> {cit}</div>{fig_html}{obs_html}</li>')  # um parágrafo do roteiro
            partes.append("</ol>")  # fim da lista de parágrafos da seção
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")  # data da geração
    return f"""<!doctype html><html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roteiro do Texto</title><style>
:root{{--bg:#f6f8fb;--card:#fff;--ink:#1c2433;--muted:#5b6677;--line:#e2e7ef;--navy:#1d3557;--soft:#eef6f5}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{--bg:#0f141c;--card:#171e29;--ink:#e6ebf2;--muted:#9aa6b8;--line:#2a3443;--navy:#8fb3e0;--soft:#16302d}}}}
:root[data-theme=dark]{{--bg:#0f141c;--card:#171e29;--ink:#e6ebf2;--muted:#9aa6b8;--line:#2a3443;--navy:#8fb3e0;--soft:#16302d}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'Segoe UI',system-ui,sans-serif}}
header{{background:linear-gradient(135deg,#1d3557,#2a9d8f);color:#fff;padding:28px 16px;text-align:center}} header h1{{margin:0}} header p{{opacity:.92;margin:.4rem 0 0}}
.wrap{{max-width:980px;margin:0 auto;padding:20px 16px 50px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:14px 0}}
h2{{color:var(--navy);border-bottom:2px solid var(--line);padding-bottom:6px;margin-top:34px}} h3{{color:var(--navy);margin:20px 0 6px}}
ol.pars li{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0}}
.st{{color:#fff;border-radius:20px;padding:1px 9px;font-size:.75rem;margin-right:4px;white-space:nowrap}}
.cit{{margin-top:6px;font-size:.92rem}} .cit code{{background:var(--soft);border-radius:5px;padding:1px 5px;margin-right:4px;font-size:.85rem}}
.fig{{margin-top:6px;font-size:.92rem}} .fig code{{background:#fff4e0;color:#7a4b00;border-radius:5px;padding:1px 5px;font-size:.85rem}}
.obs{{margin-top:6px;font-size:.88rem;color:var(--muted)}}
.legend span{{margin-right:12px}} footer{{text-align:center;color:var(--muted);font-size:.82rem;padding:20px}}
</style></head><body>
<header><h1>✍️ Roteiro do Texto do TCC</h1><p>O que cada parágrafo deve dizer e o que citar · o texto quem escreve é o Caio · atualizado em {agora}</p></header>
<div class="wrap">
<div class="card"><b>Como usar:</b> cada item é um parágrafo. Leia a referência indicada (fichamentos com página em <code>bibliografia/fichamentos/</code>) e escreva o parágrafo com as suas palavras no Overleaf. As chaves de citação são as do seu <code>references.bib</code>.
<div class="legend" style="margin-top:8px"><span>✅ escrito: {cont['escrito']}</span><span>✏️ a escrever: {cont['escrever']}</span><span>⏳ aguarda resultado: {cont['aguarda']}</span><span>total: {total} parágrafos</span></div>
<div style="margin-top:8px;font-size:.9rem;color:var(--muted)">Base do texto lido: a cópia do TCC em Texto_TCC/main.tex (introdução, objetivos, revisão e metodologia escritos pelo Caio).</div></div>
{''.join(partes)}
</div><footer>Gerado por <code>src/gerar_roteiro.py</code> · atualizar sempre que o texto ou a metodologia mudarem · PRH-ANP/MCT nº 34 · UNESP</footer>
</body></html>"""


def main():  # ponto de entrada
    OUT.parent.mkdir(parents=True, exist_ok=True)  # garante que a pasta results existe
    OUT.write_text(montar_html(), encoding="utf-8")  # grava o HTML
    print("OK ->", OUT)  # confirma o caminho


if __name__ == "__main__":  # só roda quando chamado direto
    main()  # gera a página
