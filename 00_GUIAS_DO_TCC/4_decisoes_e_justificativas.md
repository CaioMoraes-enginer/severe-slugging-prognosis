# Decisões do TCC: o porquê de cada caminho

Este é o documento único com **todas as decisões de método do TCC**: o que foi escolhido, o valor de cada parâmetro, por que, de onde vem o fundamento e onde está no código. Ele foi escrito para consulta rápida.

- **Detalhe de cada fase:** [`docs/dossie-metodologico/`](../docs/dossie-metodologico/)
- **Referências com página:** [`bibliografia/fichamentos/`](../bibliografia/fichamentos/) e [`bibliografia/referencias.bib`](../bibliografia/referencias.bib)
- **Onde estamos agora:** [`00_GUIAS_DO_TCC/1_onde_estamos_progresso.html`](1_onde_estamos_progresso.html)

**Como ler o fundamento:** 📚 = referência conferida na literatura (com seção ou página) · 📊 = resultado dos nossos próprios dados (EDA) · ⚠️ = decisão nossa que ainda precisa de referência (lista no fim).

*Última atualização: 28/11/2026.*

> **Princípio (Caio):** cada decisão vira uma afirmação no TCC, e toda afirmação precisa responder "quem disse?". O ideal tem três degraus: **quem disse** (referência), **quem testou** (experimento publicado) e **quem testou de novo** (replicação por outro grupo). Exemplo: estatísticas por janela no 3W aparecem em Marins et al. (2021), Turan e Jäschke (2021) e Fernandes Jr. et al. (2024). "Perguntei a uma IA" nunca é fundamento.

---

## A pergunta do TCC e as duas metodologias

| Decisão | Por quê | Fundamento |
|---|---|---|
| **Objetivo: prognóstico** (avisar antes) do severe slugging, e não só detecção | Os métodos usuais percebem o evento quando ele já começou | 📚 Vargas et al. (2019), seção 2.1: o prognóstico de uma instabilidade evita os efeitos negativos do evento mais severo em que ela pode se transformar |
| **Comparar duas famílias de modelos: Gradient Boosting (XGBoost) × Deep Learning (LSTM)** | São dois jeitos diferentes de olhar a mesma janela. O **XGBoost** recebe um **resumo feito por nós** (estatísticas da janela) e decide com árvores. A **LSTM** lê a **sequência crua** e aprende sozinha o que importa. Comparar os dois responde se vale a pena o custo do deep learning neste problema | 📚 Árvores sobre features por janela no 3W: Marins et al. (2021), seção 3.1; Turan e Jäschke (2021), p. 2. Árvores costumam vencer redes em dados tabulares de porte médio: Grinsztajn et al. (2022), p. 1. LSTM lê sequências longas (mais de 1000 passos): Hochreiter e Schmidhuber (1997), p. 1; LSTM no próprio 3W: Bayazitova et al. (2024), p. 13 |
| **SHAP para explicar cada alerta** (Fase 7, no melhor modelo) | Num alerta de campo, o operador precisa saber **por que** o modelo avisou: qual sensor e qual estatística pesaram. O TCC do Ian não usou explicabilidade; aqui ela é parte central | 📚 Lundberg e Lee (2017), p. 1 (valor de importância de cada feature para cada previsão) e p. 5 (Kernel SHAP, que serve para qualquer modelo, e Deep SHAP, para redes neurais: cobre o XGBoost e a LSTM) |

## Fase 0: dados e ambiente

| Decisão (valor) | Por quê | Fundamento | Onde |
|---|---|---|---|
| **Base de dados: 3W, versão 2.0.0** (Petrobras) | Única base pública e realista de eventos indesejáveis em poços, com dados reais de sensores | 📚 Vargas et al. (2019); Vargas et al. (2026), p. 11 (1.119 instâncias reais) | `data/raw/3W` |
| **Só as classes 0 (Normal) e 3 (Severe Slugging)** | É o objeto de estudo: separar operação normal de slugging | 📚 Vargas et al. (2019), seção 2.1 (descrição das classes) | `src/limpeza.py` |
| **Ambiente travado** (venv Python 3.13 + `requirements.txt` com versões fixas) | Atualizações de biblioteca mudam resultados no mesmo dataset; travar garante reprodutibilidade | 📚 Rolim (2024), monografia do grupo (relata isso com o scikit-learn) ⚠️ página a anotar | `requirements.txt` |

## Fase 1: o que os dados mostraram (e que guia o resto)

| Achado | O que decidiu | Fundamento |
|---|---|---|
| A assinatura do slugging é a **oscilação** (desvio-padrão ~1 ordem de grandeza maior), não o nível da pressão | Usar estatísticas de variabilidade como pista principal | 📊 Fase 1 (figuras de desvio-padrão e amplitude); o desvio-padrão está entre as estatísticas de 📚 Marins et al. (2021), seção 3.1 |
| ~~**Período dominante ~41 min**~~ ⚠️ **CORRIGIDO em 30/11/2026: no WELL-00014 o período real é de cerca de 80 a 89 min; os 41 min eram a harmônica (FFT com teto de 60 min), ver o tira-teima no marco, seção 8.1** (FFT + autocorrelação) | Janela de minutos, não de segundos (ver Fase 3) | 📊 Fase 1; 📚 Vargas et al. (2019), seção 2.1: periodicidade de 30, 45 ou 60 min |
| **~97% do slugging real vem de um só poço (WELL-00014)** | Poço-foco WELL-00014 e poço-controle WELL-00001 (tem normal e 1 slugging) | 📊 Fase 1 (inventário por poço) |
| **Não existe rótulo de transição 103** nas 700 instâncias | O prognóstico é feito entre instâncias inteiras (rótulo por instância) | 📊 Fase 1 (contagem de rótulos) |

## Fase 2: limpeza

| Decisão (valor) | Por quê | Fundamento | Onde |
|---|---|---|---|
| **P-PDG = 0 vira dado ausente** | Zero aqui é sensor de fundo desligado, não pressão nula | 📊 Fase 1 (P-PDG zerado em ~92% das gravações normais) | `src/limpeza.py` |
| **Sensor congelado (valor igual por ≥ 60 s) vira ausente** e nunca é interpolado | O valor existe mas é falso; interpolar preservaria o defeito | 📚 Vargas et al. (2019), seção 1 (variáveis congeladas e NaN são dificuldade real do dado de poço) · ⚠️ o limiar de 60 s é nosso | `FROZEN_RUN = 60` |
| **Só lacunas de até 30 s são interpoladas**; lacunas longas ficam vazias | Lacuna curta é falha de leitura; lacuna longa não tem informação para reconstruir | ⚠️ limiar de 30 s é nosso (corrigido e auditado em 17/07) | `interp_short_gaps()` |
| **Variável com > 50% ausente numa instância fica indisponível nela** | Não se reconstrói uma variável que quase não existe | 📚 regra de descarte do benchmark adaptada de Rolim (2024) ⚠️ página a anotar | `AVAIL_MAX_NA = 50` |
| **Sem reamostragem** (1 Hz mantido) e **sem normalização nesta fase** | Preservar o sinal; normalizar antes do split vaza informação do teste | 📚 Kapoor e Narayanan (2023), L1.2 | `src/limpeza.py` |

## Fase 3: janelamento

| Decisão (valor) | Por quê | Fundamento | Onde |
|---|---|---|---|
| **Janela (look-back) de 30 min = 1.800 amostras** | ⚠️ **Justificativa revista em 30/11/2026:** com o período real de cerca de 80 a 89 min, 30 min cobrem só cerca de 1/3 do ciclo; a janela vira fator do DOE (decisão pendente do Caio). Texto antigo: cobre ~2/3 do ciclo de ~41 min: vê o começo da oscilação sem esperar o ciclo inteiro, o que serve para avisar antes. A janela de 5 h dos especialistas serve para confirmar, não para antecipar | 📚 Vargas et al. (2019), seção 2.1 (período de 30, 45 ou 60 min) e seção 2.3, Tabela 1 (5 h para confirmar); 📊 Fase 1 (~41 min). Tamanho de janela é hiperparâmetro: 📚 Turan e Jäschke (2021), p. 2 | `src/janelamento.py` (L = 1800) |
| **Passo (stride) de 60 s** | Janelas a cada segundo seriam quase idênticas (redundância e otimismo); 60 s reduz isso sem perder a dinâmica de um ciclo de ~41 min | 📚 passo fixo de janela deslizante no 3W: Marins et al. (2021), seção 5 (50 amostras) · ⚠️ o valor 60 s é nosso | `src/janelamento.py` (stride = 60) |
| **3 sensores: P-MON-CKP, P-TPT, T-JUS-CKP** | São os que estão vivos nas duas classes. P-PDG e ABER-CKP ficaram de fora porque a **presença** delas já denuncia a classe (vazamento); T-TPT só em ablação | 📊 Fase 2 (disponibilidade por classe); 📚 Kapoor e Narayanan (2023), L3 (correlação espúria) | `features` no `manifesto.json` |
| **Rótulo por instância** (janela de instância de slugging = 1, normal = 0) | Não há transição normal → slugging dentro dos arquivos | 📊 Fase 1 (sem rótulo 103) | `src/janelamento.py` |
| **Split por instância, 70/15/15, semente 42** | Janelas vizinhas da mesma instância são quase iguais; se caírem em treino e teste, o teste fica otimista | 📚 Kapoor e Narayanan (2023), L3.2 (não independência entre treino e teste) · ⚠️ proporção 70/15/15 é nossa | `src/janelamento.py` |
| **Validação e teste só com dado real; simulado só no treino** | 87% das janelas de slugging são simuladas; avaliar nelas mediria o simulador, não o poço | 📊 Fase 3 (composição das janelas); 📚 Vargas et al. (2019), seção 4.1 (o benchmark separa cenários por origem real/simulada/desenhada) | `split real-no-teste` |
| **Arrays salvos sem escala; normalização só no treino, na hora de modelar** | Ajustar a escala com dados de teste é vazamento | 📚 Kapoor e Narayanan (2023), L1.2; Rolim (2024), p. 43 | Fase 4 |

## Fase 4: modelos baseline (decisões do Caio em 28/11/2026)

| Decisão (valor) | Por quê | Fundamento |
|---|---|---|
| **Resumir cada janela em estatísticas para o XGBoost** | O XGBoost lê uma tabela, não uma sequência; "desvio-padrão da P-TPT" significa a mesma coisa em qualquer janela | 📚 Marins et al. (2021), seção 3.1; Turan e Jäschke (2021), p. 2; Fernandes Jr. et al. (2024), p. 1 |
| **10 estatísticas por sensor = 30 features**: as 9 de Marins (média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana, Q1, Q3) **+ amplitude** | As 9 são o conjunto publicado no próprio 3W. A amplitude entra porque árvores não calculam a diferença entre duas colunas sozinhas e ela separou as classes na Fase 1 | 📚 Marins et al. (2021), seção 3.1; 📊 Fase 1 (amplitude) |
| **Convenções de cálculo de Marins**: desvio com N − 1; assimetria e curtose pelos momentos da janela (curtose com −3); quartis por interpolação linear | Seguir quem já publicou o método, para ser comparável | 📚 Marins et al. (2021), seção 3.1 (equações) |
| **Estatísticas calculadas em precisão dupla (float64)**, embora as janelas estejam salvas em float32 | As pressões estão na casa de 10⁷ Pa e variam pouco em relação a esse nível; em float32, assimetria e curtose perdem dígitos (até ~2% de erro na curtose, medido em 28/11/2026). Em float64 a nossa conta bate exatamente com a SciPy | 📊 teste no notebook 04, blocos 2 e 3 (exemplo de bolso e comparação com a SciPy) |
| **Janela constante (variância zero) deixa assimetria e curtose como valor faltante**, sem inventar número | Sem variação não existe forma a medir; o XGBoost aceita valores faltantes | 📚 Chen e Guestrin (2016), p. 1 (algoritmo que trata dados esparsos); Hastie et al. (2009), Tabela 10.1 (árvores lidam bem com faltantes) |
| **Baseline dummy primeiro** | Piso de comparação: qualquer modelo precisa ganhar de quem chuta sem olhar o dado | 📚 Pedregosa et al. (2011), p. 2; Rolim (2024), p. 40 |
| **XGBoost sem normalização** | Árvores só comparam com limiares; a escala não muda o resultado | 📚 Hastie et al. (2009), seção 10.7, Tabela 10.1, p. 351 |
| **Hiperparâmetros do XGBoost = padrões ótimos para AUC de Probst et al.** (Caio, 30/11): 4.168 árvores, taxa 0,018, profundidade 13, subsample 0,839, min_child_weight 2,06, colsample_bytree 0,752, colsample_bylevel 0,585, lambda 0,982, alpha 1,113 | Vêm de 38 conjuntos de fora, então não gastam a validação (ajustar nela e depois avaliar com valores fixos dá viés otimista); ganho honesto de 0,026 de AUC sobre os valores de fábrica; as faixas publicadas viram os níveis do DOE | 📚 Probst et al. (2019), Tabela 3, p. 15, e Tabela 2, p. 13; Cawley e Talbot (2010), p. 2102 · ⚠️ padrões genéricos, não específicos de poço (Probst, p. 19) | `src/xgboost_passo2.py` |
| **Peso maior para a classe minoritária** (`scale_pos_weight` = negativos / positivos), sem descartar janelas | Desbalanceamento se trata no modelo (aprendizagem sensível ao custo), não jogando dado fora | 📚 Johnson e Khoshgoftaar (2019), p. 1 |
| **Métricas: F1 (principal), precisão, recall, PR-AUC e matriz de confusão** | F1 é a métrica do benchmark do 3W; com classes desbalanceadas a curva precisão-recall é mais informativa que a ROC | 📚 Vargas et al. (2019), seção 4.1, Regra 4; Sokolova e Lapalme (2009), seção 1; Saito e Rehmsmeier (2015), p. 1 |
| **F1 reportado de três formas: da classe slugging (binário), média macro e média micro** (Caio, 28/11) | Cada forma conta uma coisa: o F1 da classe slugging mede o acerto no evento que importa; a macro trata as duas classes por igual; a micro favorece a classe maior e, em duas classes, tende a igualar F1, precisão e recall (foi o que aconteceu no TCC do Ian). Reportar as três evita esconder um lado | 📚 Sokolova e Lapalme (2009), p. 430; Rolim (2024), p. 46 |
| **Várias sementes, reportando média e desvio-padrão** | Um número só pode ser sorte | 📚 Vargas et al. (2019), seção 4.1, Regra 4 |
| **Ablação do atalho de nível**: XGBoost só com desvio, assimetria, curtose e amplitude (12 features) | Na validação e no teste, classe = poço (normal só do WELL-00001, slugging só do WELL-00014); as estatísticas de nível podem ensinar "qual é o poço" em vez de "está oscilando". **Medido em 30/11:** o nível da temperatura separa validação e teste com AUC = 1,000 e o treino com 0,55; dentro do WELL-00001 a oscilação da P-TPT segue com AUC ≈ 0,97 | 📚 Geirhos et al. (2020), p. 667 a 670 (atalho); Kapoor e Narayanan (2023) (correlação espúria); 📊 guia 2, Parte 5 |
| **Critério de desempate fixado antes** (Caio, 30/11): se a ablação de 12 features ficar perto do modelo de 30 na validação, a ablação vira o modelo principal na Fase 6; o teste é usado uma vez só, no fim | Trocar o modelo por evidência, sem mudar a regra depois de ver o placar; escolher olhando os dados da avaliação deixa a nota otimista | 📚 Cawley e Talbot (2010), p. 2079, 2080 e 2103 · **Margem (Caio, 30/11): regra do um erro-padrão**: a versão de 12 features vira a principal se o F1 dela na validação ficar a até 1 erro-padrão do F1 da versão de 30; o erro-padrão vem das rodadas repetidas, que precisam variar os dados e não só a semente (como variar: definir junto com o DOE) · 📚 Hastie, Tibshirani e Friedman (2009), seção 7.10, p. 244 (e p. 61) |
| **Atalho na LSTM** (Caio, 30/11): duas versões lado a lado, com o sinal original e com a média de cada janela subtraída | Espelha a ablação 30 × 12 do XGBoost: sem a média, sobra só a oscilação, e a comparação entre os dois modelos fica justa | 📚 Geirhos et al. (2020), p. 667 a 670 |
| **Outra base de dados** (Caio, 30/11): não entra; vai para trabalhos futuros | Cronograma curto; a limitação classe = poço já vai declarada | 📚 Vargas et al. (2026) (limitação da base) |
| **Limitação declarada**: na validação e no teste, classe = poço | É limitação da base (o WELL-00001 só tem 1 arquivo de slugging), não do split; vai explícita no texto | 📚 Vargas et al. (2026), Tabela 6; Geirhos et al. (2020), p. 668 e 669 |
| **Z-score + PCA só como exploração** | Marins usa antes do random forest; com árvores não é obrigatório; serve para olhar distribuições | 📚 Marins et al. (2021), seção 3.2; Hastie et al. (2009), Tabela 10.1 |
| **LSTM sobre a sequência da janela**, entrada 3D [amostras, passos, sensores], normalização ajustada só no treino | É a outra metodologia da comparação; lê a ordem dos dados | 📚 Hochreiter e Schmidhuber (1997), p. 1; Greff et al. (2017), p. 1; Karim et al. (2018), p. 1; Bayazitova et al. (2024), p. 13; Kapoor e Narayanan (2023), L1.2 |
| **Ablações registradas para depois**: janela 15/30/60 min; normalização global × por instância × por poço; 2 × 3 sensores | Testar se as escolhas acima seguram quando mudadas | 📚 Turan e Jäschke (2021), p. 2 e 4 (janela como hiperparâmetro) |

## 🚩 MARCO da Fase 4: a mudança de rota (Caio, 30/11/2026)

> Decisão mais importante do TCC até aqui. Nota completa (linha do tempo, evidências, opções, bibliografia, lembretes): [`../docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md`](../docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md). Figura: `results/reports/figs/marco_mudanca_de_rota.png` (script `src/figura_marco_rota.py`).

| Decisão | Por quê (evidência) | Referência | Onde |
|---|---|---|---|
| **O problema passa a ter duas camadas: A (detecção precoce) + B (prognóstico do próximo pico)** | Nenhuma instância da classe 3 tem período normal ou transitório antes do evento (0 de 32 reais; as classes 1, 2, 5, 6, 7, 8 e 9 têm em 100%). Sem o "antes", nenhum modelo (XGBoost ou LSTM) aprende a prever o início; só reconhece o slugging em andamento | 📚 Vargas et al. (2019), p. 5 (transitório = pré-evento, para classificação antecipada) e p. 6; Marins et al. (2021), p. 9 · 📊 `results/marco_rotulos_por_classe.csv` | dossiê, seção 3.1 |
| **Camada A: detecção precoce com 30 min de sinal**, medida contra a janela de 5 h dos especialistas | Antecipar a confirmação humana em horas; o tamanho da janela vira fator do DOE (5, 10, 15 e 30 min) | 📚 Vargas et al. (2019), seção 2.3, Tabela 1, p. 4; p. 3 (agir com antecedência) | DOE |
| **Camada B, feita AGORA com o XGBoost: minutos até o próximo pico de pressão**, sempre contra a regra simples "um período depois do último pico" | Os ciclos dentro do slugging são muito regulares (variação de 4% no WELL-00014), então a regra simples é o piso a vencer (mesma lógica do dummy). É prognóstico de verdade e útil ao operador (agir no choke antes da golfada) | 📚 Vargas et al. (2019), p. 3 (periodicidade); ⚠️ física do ciclo (Pedersen et al., 2017, e revisões de 2024) a fichar; ⚠️ medida de erro de previsão (Hyndman e Koehler, 2006) a obter | a criar |
| **Nova ordem do TCC:** camada B (XGBoost) → DOE com a janela (camada A) → LSTM nas duas camadas → SHAP nas duas → teste oficial → escrita | A camada B usa as mesmas features e o mesmo modelo recém-montado; a LSTM entra já nas duas camadas; o bootstrap fica para onde de fato diferencia modelos | 📊 testes 1 a 6 (`testes/RESULTADOS_COMPILADOS.md`) | painel |
| **Descartado:** prever o início do slugging a partir de outros eventos (instabilidade, hidrato) | O 3W não rotula essa passagem; fica como trabalho futuro | 📚 Vargas et al. (2019), p. 4; Marins et al. (2021), p. 8 | conclusão |
| **Mantido:** a palavra "prognóstico" no título | A camada B é prognóstico do próximo ciclo | conversa de 30/11/2026 | |

| **Tirar as janelas da primeira hora Desconhecida e refazer tudo** (Caio, 30/11/2026) | Em todo arquivo real do 3W, os primeiros 60 min são "Desconhecido"; o pipeline os tinha rotulado pelo arquivo. Sem eles, o recall do modelo de 12 no poço novo vai de 0,89 a 1,00, e o atalho do de 30 continua | 📚 Vargas et al. (2026), p. 5 e 12; Vargas et al. (2019), p. 6 · 📊 `results/comparacao_primeira_hora.csv` | `src/filtrar_primeira_hora.py` |
| **Período real do slugging corrigido**: WELL-00014 com cerca de 80 a 89 min; simulado com cerca de 48 a 53 min; os 41 min eram harmônica | 4 métodos; a autocorrelação concorda com a FFT larga em 100% dos arquivos do WELL-00014 | 📊 `results/periodo_ciclos_por_arquivo.csv`; figura `ritmo_tira_teima_periodo.png` | `src/analise_periodo_ciclos.py` |

### Testes de generalização que sustentam o marco (30/11/2026)

| Teste | Resultado-chave | Pasta |
|---|---|---|
| Validação original | F1 = 1,000 com 30 e 12 features (teto, classe = poço) | `src/xgboost_passo2.py` |
| 1. Poço novo | recall 0,43 (30) × 0,89 (12), sem falso alarme | `testes/teste1_poco_novo_well00001` |
| 2. Impacto do simulado (benchmark do Vargas) | poço novo: 30 só real F1 0,00; 12 entre 0,93 e 0,94 | `testes/teste2_impacto_do_simulado` |
| 3. Adivinhar a origem | real × simulado distinguíveis (0,97 a 0,98) | `testes/teste3_adivinhar_a_origem` |
| 4. Normal de poço novo | alarme falso 87% → 36% (30); 45% → 12% (12) | `testes/teste4_pocos_normais_extras` |
| 5. Futuro do mesmo poço | F1 0,998 (30) × 0,972 (12) | `testes/teste5_temporal_mesmo_poco` |
| 6. Só pressões | tirar toda a temperatura não ajuda; o atalho é o nível | `testes/teste6_so_pressoes` |

## Herança do TCC do Ian (Rolim, 2024, mesmo orientador)

O TCC do Ian Ryuji Matsumoto Rolim (Engenharia Elétrica, FEG, 2024, orientador prof. Daniel) é a base de várias ideias deste trabalho. O que veio de lá, com a página:

| O que herdamos | Página no TCC do Ian |
|---|---|
| Usar o **3W** com o **benchmark de Vargas (2019)** | p. 7, 8 e 42 |
| **F1 como métrica principal**, com média e desvio-padrão entre rodadas | p. 7, 42 e 44 |
| **Dummy** como piso de comparação | p. 40 |
| **Janela deslizante** sobre a série (ele usou 180 observações) | p. 43 |
| **Normalização com média e desvio-padrão só do treino** | p. 43 |
| **Extração de características** por instância antes do modelo | p. 44 |
| Referências de base: Vargas (2019), Meglio et al. (2012), Tariq et al. (2021), Theyab (2018), Pedregosa et al. (2011) | lista de referências |

**O que é novo aqui:** o Ian **descartou as classes 3 e 4** porque elas só têm o período de anomalia, sem período normal antes (p. 42). **O severe slugging é justamente a classe 3.** Este TCC ocupa essa lacuna, e por isso precisou de outro desenho: rótulo por instância e comparação entre poços normais e com slugging. O Ian também não usou SHAP, LSTM nem XGBoost (usou Isolation Forest, One-Class SVM e Dummy); esses três vêm das referências próprias deste trabalho.

**Ponto de atenção herdado:** no TCC do Ian, o F1 foi calculado com média **micro**, e por isso F1, precisão e recall saíram iguais (p. 46). A média micro favorece as classes maiores, enquanto a macro trata as classes por igual (Sokolova e Lapalme, 2009, p. 430). Aqui a forma de calcular o F1 precisa ser escolhida de propósito (ver decisão em aberto abaixo).

## 🔭 Possíveis discussões, gráficos e resultados

O que a metodologia deve gerar, para planejar a discussão desde já. **São hipóteses e expectativas, não resultados**: cada uma será confirmada ou derrubada pelos experimentos. ✓ = base conferida na literatura · ⬜ = seção ainda a ler.

### Gráficos esperados

| Gráfico | O que mostra na discussão | Base |
|---|---|---|
| **Tabela ANOVA** (F e p de cada fator) | Quais parâmetros nossos mudam o F1 e quais são indiferentes | ✓ Lujan-Moreno et al. (2018), seção 4.1; Montgomery e Runger (2021), caps. 13 e 14 |
| **Gráfico de efeitos principais** | Quanto o F1 sobe ou desce quando cada fator muda de nível | ✓ Montgomery e Runger (2021), p. 285 |
| **Gráfico de interação** (linhas paralelas × cruzadas) | Se a melhor janela depende do passo, por exemplo | ✓ Montgomery e Runger (2021), Fig. 14.3 e 14.4, p. 287 |
| **Superfície de resposta 3D e curvas de nível** | A "paisagem" do F1 em função de dois fatores; mostra se há um **platô** (região robusta) ou um pico estreito (frágil). Mesma análise que o Caio já fez com energia em função de tempo e temperatura | ✓ Montgomery e Runger (2021), Fig. 14.2 (p. 285) e Fig. 14.5 e 14.6 (p. 287); Lujan-Moreno et al. (2018), seção 4.3 |
| **Gráfico normal dos efeitos** | Na triagem sem réplica, os fatores que fogem da reta são os que importam | ⬜ Montgomery e Runger (2021), seção 14.6 |
| **Análise de resíduos** | Se as premissas da ANOVA valem | ⬜ Montgomery e Runger (2021), seção 14.3.2 |
| **Boxplot do F1 por semente** | Variabilidade entre réplicas | ✓ Vargas et al. (2019), seção 4.1, Regra 4 |
| **Diagrama de diferença crítica (CD)** | Se XGBoost e LSTM diferem de verdade | ✓ Demšar (2006), p. 1 |
| **Curva precisão-recall** | Comportamento em cada limiar, com classes desbalanceadas | ✓ Saito e Rehmsmeier (2015), p. 1 |
| **Matriz de confusão** | Alarmes falsos × slugging perdidos | ✓ Sokolova e Lapalme (2009), seção 1 |
| **Importância SHAP** | Qual sensor e qual estatística puxaram cada alerta | ✓ Lundberg e Lee (2017), p. 1 |

### Discussões possíveis (hipóteses a testar)

1. **A escolha dos parâmetros por experimento, não por palpite.** Se o gráfico de interação mostrar linhas cruzadas (por exemplo, janela × passo), fica demonstrado que testar um fator de cada vez teria levado a outra escolha (Montgomery e Runger, 2021, p. 287).
2. **A janela de 30 min numa região estável.** Se a superfície de resposta mostrar um platô em torno de 30 min, a escolha passa a ser "região robusta" e não "o maior número", argumento mais forte para a banca. Se não mostrar, a janela muda e o motivo fica documentado.
3. **Física ou atalho?** A ablação com só oscilação e forma (12 features) contra as 30 features mostra se o modelo aprende a oscilação do slugging ou o nível de cada poço (Kapoor e Narayanan, 2023; Geirhos et al., 2020). Hipótese: se o desempenho cair pouco, a física domina. **Primeira evidência (30/11, guia 2, Parte 5):** sozinhas, desvio e amplitude da P-TPT já separam com AUC de 0,97 a 1,00 nos três conjuntos e dentro do mesmo poço, enquanto o nível da temperatura só separa onde classe = poço. Figura: `atalho_auc_nivel_vs_oscilacao.png`.
4. **XGBoost × LSTM.** Expectativa a testar: árvores costumam ir bem em dados tabulares de porte médio (Grinsztajn et al., 2022, p. 1), e a LSTM pode compensar lendo a sequência inteira (Hochreiter e Schmidhuber, 1997, p. 1). O resultado diz se o custo do deep learning vale a pena neste problema.
5. **O que denuncia o slugging.** Hipótese, a partir da Fase 1: o SHAP deve apontar o desvio-padrão da P-TPT como a pista principal, coerente com a assinatura de oscilação. Se apontar outra coisa, é discussão nova.
6. **Diferencial em relação ao TCC do Ian.** O trabalho anterior do grupo descartou a classe 3 (Rolim, 2024, p. 42); aqui ela é o foco, com explicação de cada alerta, que lá não existia.

---

## ⚠️ O que ainda precisa de referência

Decisões que são nossas e ainda não têm artigo que as sustente diretamente. Pela regra do TCC, cada uma precisa de fundamento antes da defesa ou de justificativa experimental, via planejamento de experimentos (ver [`plano-doe-opcoes.md`](../docs/dossie-metodologico/plano-doe-opcoes.md)):

1. Limiar de congelamento de **60 s** (Fase 2).
2. Limiar de interpolação de **30 s** (Fase 2).
3. Valor do passo de **60 s** (Fase 3; Marins usa passo fixo, mas de 50 amostras).
4. Proporção do split **70/15/15** (Fase 3).
5. Páginas a anotar no TCC do Rolim (2024): versões de biblioteca e regra de descarte (NaN > 10% ou coeficiente de variação < 1%).

## 🟡 Decisões em aberto (do Caio)

1. **Qual das três formas de F1 é a métrica principal** (todas serão reportadas, ver Fase 4). Decidir na Fase 6 (avaliação), com os resultados na mão.
3. ~~Como as rodadas repetidas variam os dados~~ **Fechada (Caio, 30/11):** bootstrap dos arquivos do treino (sorteio com reposição dos 161 arquivos; retreina o XGBoost de 30 e o de 12 em cada sorteio e mede na mesma validação real), **1.000 rodadas**, usadas para o erro-padrão da regra de desempate e para o intervalo de confiança de 95% da diferença de F1 · 📚 Hastie et al. (2009), seção 7.11, p. 249 (bootstrap); Kapoor e Narayanan (2023), L3.2 (sorteio por arquivo, porque janelas do mesmo arquivo não são independentes); Efron e Tibshirani (1986), p. 56 (erro-padrão: 50 a 200 rodadas bastam) e p. 72 (intervalo de confiança: 1.000 é o mínimo aproximado para os intervalos BC e BCa; 250 já dá um percentil útil). Falta decidir se o sorteio mantém a proporção normal/slugging e simulado/real; base encontrada em 30/11 (repasse com Docling): Efron e Tibshirani (1986), p. 62 e 63 (com amostras de origens diferentes, sortear cada uma separadamente, pelas mesmas regras que geraram os dados). Texto antigo: para o erro-padrão da regra de desempate (por exemplo, reamostrar instâncias do treino). Definir junto com o DOE, antes de rodar o XGBoost.

> Fechadas em 30/11 (ver tabela da Fase 4): margem = um erro-padrão (Hastie et al., 2009, p. 244); LSTM em duas versões (com e sem a média da janela); outra base fica para trabalhos futuros.
2. **Desenho do experimento (DOE) para os parâmetros nossos** (janela, passo, limiares, sensores, features, normalização): opções, bibliografia e fatores em [`docs/dossie-metodologico/plano-doe-opcoes.md`](../docs/dossie-metodologico/plano-doe-opcoes.md).

4. ✅ **Fechada (Caio, 30/11): tirar a primeira hora Desconhecida** (Vargas et al., 2026, p. 5) e refazer tudo; antes × depois no marco, seção 8.2; daqui para frente as tabelas `*_sem1h`. Texto antigo: 🚩 **Primeira hora sem rótulo** (achado do marco): em todos os 32 arquivos reais de slugging, os primeiros 60 min não têm rótulo, e o pipeline os tratou como slugging. Decidir se essas janelas saem do treino e da avaliação (Vargas et al., 2019, p. 6) e refazer os testes 1 e 2.
5. ✅ **Decidido (Caio, 30/11): os poços normais extras ENTRAM no pipeline oficial** (teste 4: alarme falso 45% → 12%). Revê o escopo da Fase 2 só para o normal; plano em `docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md`.
6. ❌ **Descartada (Caio, 30/11): versão com 6 features** (só desvio e amplitude), por causa do WELL-00006 e do WELL-00019 (forma que engana em sinal quase parado).
7. **Calibração do limiar** em poço novo, sem gastar a validação. Achado de 02/12 que reforça o tema: o modelo de 12 teve PR-AUC = 1,000 nas 1.000 rodadas do bootstrap; os erros dele vêm só do limiar 0,5 (figura `desempate_separacao_perfeita_limiar.png`). Continua opcional; se for promovida, levantar a referência antes.
8. ✅ **Fechada (Caio, 01/12): usado na regra de desempate, aplicada como combinada** (resultado na seção abaixo).
9. ✅ **Fechada:** período real do WELL-00014 de cerca de 80 a 89 min (marco, seção 8.1). **Nova decisão em aberto: níveis da janela no DOE (por exemplo, 30, 45, 60 e 90 min).** Texto antigo: **Período dos ciclos:** conciliar os 41 min da Fase 1 com os 80 a 86 min medidos agora no WELL-00014 (camada B, passo 1).

Referências citadas nas notas das fases que ainda **não têm fichamento** em `bibliografia/`: Han, Kamber e Pei (2011); Tariq et al. (2021); Di Meglio et al. (2012); Theyab (2018); Xu et al. (2023); Nair e Sarica (2018).

### 🟡 Abertas depois do tira-teima (30/11/2026), plano em [`../docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md`](../docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md)

10. ✅ **Fechada (Caio, 01/12): níveis 10, 30, 45 e 90 min.** Recomendação era: **10, 30, 45 e 90 min** (180 opcional), definidos como frações e múltiplos do período medido (cerca de 85 min). 📚 Xu et al. (2023), p. 8 e 15 (duração em múltiplos do período; reconhecimento melhora acima de um período); Casolo (2022), p. 6 (janela um pouco maior que o evento); Turan e Jäschke (2021), p. 4 (5 a 15 min; com empate, a menor); Marins et al. (2021), p. 6 e 7.
11. ✅ **Fechada (Caio, 01/12): por poço inteiro** — treino WELL-00005 e 00006, validação WELL-00004, teste WELL-00007 (`src/split_v2_pocos_extras.py`, tabelas `features_L1800_s60_30feat_v2`, base sem a 1ª hora). ⚠️ **Resultado (01/12): a validação CONTINUA no teto** (F1 1,000 com 30 e 0,999 com 12; `results/xgboost_passo2_split_v2.csv`), porque o slugging da validação ainda é o WELL-00014, o mesmo do treino; o teto vem do lado do slugging, não do normal. Texto original: **Divisão dos poços normais extras** (WELL-00004 a 00007) no pipeline oficial. Recomendação: **por poço inteiro** (validação e teste com poço normal nunca visto). 📚 Saeb et al. (2017), p. 2; Roberts et al. (2017), p. 916. Deve resolver o teto da validação.
12. ✅ **Fechada (Caio, 01/12): buscar referência** (suplementar do Grinsztajn et al., 2022, baixado da NeurIPS; em leitura pelo Docling). Texto original: **Camada B, hiperparâmetros da regressão:** os padrões do Probst et al. (2019) são de classificação (AUC). ⚠️ Usar os valores de fábrica, declarando a limitação, ou buscar referência.
13. ✅ **Fechada (Caio, 01/12): B1 e B2.** Texto original: **Camada B, variantes:** B1 (só a janela) e B2 (janela + minutos desde o último pico + último período). Recomendação: as duas. Referência (piso): regra periódica simples; medidas: MAE em minutos e MAE relativo (📚 Hyndman e Koehler, 2006, p. 684 e 687). Física do ciclo: 📚 Pedersen et al. (2017), p. 271 e 272; Banjara et al. (2025), p. 1 e 2; Alameedy et al. (2025), p. 82.

### Decisões de 01/12/2026 (Caio)

- **Teto da validação no split v2: aplicar a regra fixada antes (opção A)**, rodando o bootstrap de 1.000 rodadas; se o resultado for ruim, discute-se no texto. 📚 Hastie et al. (2009), p. 244; Cawley e Talbot (2010), p. 2080. Script `src/bootstrap_desempate.py`.
- **Sorteio do bootstrap separado por grupo** (poço × classe), mantendo o número de arquivos de cada grupo. 📚 Efron e Tibshirani (1986), p. 62 e 63. Erro-padrão = desvio das rodadas, sem dividir por raiz de B (p. 56).
- **Camada B: busca aleatória** no espaço do Grinsztajn et al. (2022, suplementar, p. 23), começando pelos valores de fábrica, **ajustada dentro do treino** (sem tocar a validação). 📚 Bergstra e Bengio (2012), p. 1; Cawley e Talbot (2010), p. 2095.

### 🏁 Resultado do desempate 30 × 12 (bootstrap de 1.000 rodadas; leitura aceita pelo Caio em 02/12/2026)

- **Decisão: o XGBoost de 30 features continua o modelo principal NA VALIDAÇÃO.** A regra fixada antes (12 vira principal se ficar a até 1 erro-padrão do melhor) deu NÃO.
- **Números** (`results/bootstrap_desempate_resumo.csv`): F1 de slugging 1,000 (30) e 0,999 (12, 2 alarmes falsos em 3.476 janelas); erro-padrão 0,0001 (30) e 0,0165 (12); limite da regra 0,9999; intervalo de 95% da diferença F1(30) − F1(12) de 0,000 a 0,047, mediana 0,002; em nenhuma rodada o 12 superou o 30.
- **Por que o limite ficou tão apertado:** o 30 tirou 1,000 em 997 das 1.000 rodadas; o erro-padrão dele é quase zero, então a faixa de empate quase some.
- **Achado:** o 12 teve PR-AUC = 1,000 em TODAS as rodadas: separa as classes sempre; quando erra (pior rodada: F1 0,774), é porque as probabilidades se deslocam em relação ao limiar 0,5.
- **Como entra no texto (Caio, 02/12): resultado e limitação.** A regra foi aplicada como pré-registrada; o desenho de validação do 3W (o slugging da validação é do mesmo poço do treino) não tem poder para discriminar as versões; a diferença entre elas aparece fora dela, nos testes de poço novo (testes 1, 4 e 6), em que o 12 foi melhor.
- **Onde vai na monografia:** o método da regra e do bootstrap na Metodologia (3.8); o resultado em Resultados (4.5), como primeiro resultado do modelo; os métodos com nome (bootstrap, regra do um erro-padrão) explicados na Revisão (2.6).
- 📚 Hastie et al. (2009), p. 244 (regra do um erro-padrão) e p. 249 (bootstrap); Efron e Tibshirani (1986), p. 56 (erro-padrão, eq. 2.4), p. 62 e 63 (sorteio por grupo), p. 72 (1.000 rodadas); Saito e Rehmsmeier (2015), p. 1 e 7 (PR-AUC).
- 🖼️ Figuras: `metodo_bootstrap_por_grupo.png` (como o sorteio funciona), `desempate_regra_um_erro_padrao.png` (a decisão), `desempate_separacao_perfeita_limiar.png` (o achado do limiar), `desempate_bootstrap_1000_rodadas.png` (saída direta do script). Scripts: `src/bootstrap_desempate.py` e `src/figura_desempate.py`.


### 📍 Camada B, passo 1: o alvo (02/12/2026)

**Como foi feito** (`src/camada_b_alvo.py`; figuras por `src/figura_camada_b_alvo.py`; guia 2, Parte 10):
- **Sinal:** P-TPT dos 106 arquivos de slugging limpos (32 reais, 74 simulados).
- **Período de cada arquivo:** pela autocorrelação calculada pela FFT. Em 6 simulados sem pico na autocorrelação, usa-se o período do AMPD.
- **D1** (`find_peaks`, 📚 Virtanen et al., 2020, p. 263): média móvel de 60 s, distância mínima de 50% do período e proeminência de 30% da amplitude.
- **D2** (AMPD, 📚 Scholkmann et al., 2012, p. 589 e 590): sem nenhum parâmetro.
- **Conferência:** período pelos picos × autocorrelação, concordância D1 × D2 e uma grade de 45 combinações de parâmetros do D1.
- **Alvo:** minutos do fim da janela até o próximo pico do D1.
- **Sem olhar o futuro:** um pico só vale depois de confirmado, quando a pressão já caiu 30% da amplitude abaixo dele (de 10 a 13 min depois).
- **Regra periódica simples:** último pico confirmado + último período (📚 Hyndman e Koehler, 2006, p. 684).

**Resultados:**
- **WELL-00014:** período de 80,6 min pelos picos e 79,7 min pela autocorrelação; concordância de 1,00; o ciclo varia só 4%.
- **Parâmetros:** quase não importam; de 68% a 73% dos arquivos ficam com concordância ≥ 0,9 em quase toda a grade.
- **Alvo:** 67.580 janelas com alvo; mediana de 32 min no real (máximo de 99) e de 19 min no simulado (cauda até 526).
- **Regra simples:** erra cerca de 14 min quando o período muda de um ciclo para o outro.
- **Detecção duvidosa:** 15 arquivos (12 simulados com "corcova", 3 do WELL-00014 com poucos picos), nenhum no teste.

📚 **Bibliografia lida pelo Docling** (02/12): Scholkmann et al. (2012); Virtanen et al. (2020); Frénay e Verleysen (2014). Fichamentos em `bibliografia/fichamentos/`.

### 🟡 Abertas em 02/12/2026 (camada B, passo 1)

14. ✅ **Fechada (Caio, 02/12): parâmetros do D1 mantidos (60 s, 50% e 30%).** Justificativa no texto: a grade de sensibilidade e a concordância com o AMPD. Texto original: **Parâmetros do D1.**
    - Recomendação: manter 60 s, 50% e 30%.
    - O artigo do SciPy não define esses valores. A justificativa é a grade de sensibilidade (`results/camada_b_sensibilidade.csv`) mais a concordância com o AMPD, que não tem parâmetros.
    - 📚 Scholkmann et al. (2012), p. 589: a escolha de parâmetros é o ponto fraco dos detectores gerais.
15. ✅ **Fechada (Caio, 02/12): opção (d), consenso por pico, na análise principal (treino e avaliação), com a opção (a), todas as janelas, rodada à parte como checagem.** Aplicada em `src/camada_b_alvo.py` (coluna `proximo_pico_consenso` em `data/processed/camada_b_alvo_sem1h.parquet`; coluna `consenso_D1_D2` em `results/camada_b_picos.csv`). Ficam 58.897 janelas simuladas e 4.359 reais no treino, 899 na validação e 728 no teste. Texto original: **Arquivos com detecção duvidosa.**
    - Opções: (a) manter tudo; (b) tirar os 15 arquivos; (c) manter e reportar separado; (d) tirar só as janelas cujo próximo pico os dois detectores não confirmam (consenso por pico).
    - Recomendação: **(d)** no treino e na avaliação, mais a (a) rodada à parte como checagem.
    - Janelas com alvo:

      | | (a) e (c) | (b) | (d) |
      |---|---|---|---|
      | Simulado, treino | 61.115 | 51.694 | 58.897 |
      | Real, treino | 4.685 | 4.255 | 4.359 |
      | Real, validação | 1.052 | 876 | 899 |
      | Real, teste | 728 | 728 | 728 |

    - 📚 Frénay e Verleysen (2014), p. 849 e 851 (boosting é sensível a rótulo errado), p. 850 e 862 (rótulo errado na avaliação engana o erro), p. 854 a 856 (consenso é conservador; tirar é melhor que corrigir, mas sem exagero). Ressalva: o artigo é de classificação, e o uso aqui é por analogia.
