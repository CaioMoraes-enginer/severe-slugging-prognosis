# Figuras do TCC

Nomes por tema: `dados_` (amostra), `qualidade_` (faltantes e travamentos), `assinatura_` (oscilação), `ritmo_` (período), `rotulo_` (rótulos do 3W), `origem_` (real x simulado), `sensores_` (relação entre sensores), `metodo_` (esquemas do método), `atalho_` (pista errada: nível × oscilação), `marco_` (marco da mudança de rota), `desempate_` (regra de desempate 30 × 12), `camada_b_` (camada B: picos e alvo), `ilustracao_` (desenhos), `logo_`.

Renomeadas em 30/11/2026. Regra das figuras (Caio, 02/12/2026): nome com o prefixo do tema e o conteúdo; cada figura mostra UMA ideia e, quando apoia uma decisão, o título já diz a decisão. O roteiro do texto (`00_GUIAS_DO_TCC/3_roteiro_do_texto.html`) indica onde cada uma entra.

| Arquivo | O que mostra | Nome antigo |
|---|---|---|
| `camada_b_picos_sobre_sinal.png` | Camada B, passo 1: picos da P-TPT pelo D1 (find_peaks) e pelo D2 (AMPD) em 4 arquivos típicos (WELL-00014 regular, WELL-00001, simulado regular, simulado irregular com 'corcova'). Gerada por `src/figura_camada_b_alvo.py` (02/12/2026) | `(nova)` |
| `camada_b_alvo_dente_de_serra.png` | O alvo (minutos até o próximo pico) ao longo de um arquivo do WELL-00014 e a regra periódica simples, que só usa picos confirmados. Gerada por `src/figura_camada_b_alvo.py` (02/12/2026) | `(nova)` |
| `camada_b_conferencia_detectores.png` | Conferência dos picos: (a) período pelos picos × autocorrelação; (b) concordância D1 × D2; (c) grade de sensibilidade do D1 (a proposta do plano marcada). Gerada por `src/figura_camada_b_alvo.py` (02/12/2026) | `(nova)` |
| `camada_b_distribuicao_alvo.png` | O alvo no real e no simulado, e a regularidade de cada arquivo, com os 15 arquivos de detecção duvidosa em cinza (decisão 15 em aberto). Gerada por `src/figura_camada_b_alvo.py` (02/12/2026) | `(nova)` |
| `desempate_regra_um_erro_padrao.png` | 🏁 Decisão de 02/12: (a) F1 ± 1 erro-padrão e a faixa de empate da regra (Hastie et al., 2009, p. 244), o 12 fica fora; (b) as 1.000 rodadas; (c) a diferença e o IC de 95%. Gerada por `src/figura_desempate.py` (02/12/2026) | `(nova)` |
| `desempate_separacao_perfeita_limiar.png` | Achado: o modelo de 12 separa as classes sempre (PR-AUC = 1); os erros vêm do limiar 0,5 (ajuste completo × pior rodada). Gerada por `src/figura_desempate.py` (02/12/2026) | `(nova)` |
| `desempate_bootstrap_1000_rodadas.png` | Saída direta do bootstrap: F1 por rodada e diferença 30 − 12. Gerada por `src/bootstrap_desempate.py` (02/12/2026) | `bootstrap_desempate.png` |
| `metodo_bootstrap_por_grupo.png` | Esquema do bootstrap por grupo (poço × classe) com a rodada 0 real: quais arquivos entram e quantas vezes (Efron e Tibshirani, 1986, p. 62 e 63). Gerada por `src/figura_desempate.py` (02/12/2026) | `(nova)` |
| `ritmo_tira_teima_periodo.png` | Tira-teima do período: FFT da Fase 1 (teto 60 min) × FFT larga × autocorrelação × picos; os 41 min eram harmônica; WELL-00014 ≈ 80 a 89 min. Gerada por `src/analise_periodo_ciclos.py` (30/11/2026) | `(nova)` |
| `rotulo_primeira_hora_desconhecida.png` | A primeira hora Desconhecida: oscilação ao longo do arquivo e probabilidade do modelo no WELL-00001. Gerada por `src/analise_primeira_hora.py` (30/11/2026) | `(nova)` |
| `rotulo_antes_depois_primeira_hora.png` | Antes × depois de tirar a primeira hora, em todos os experimentos. Gerada por `src/comparar_primeira_hora.py` (30/11/2026) | `(nova)` |
| `marco_mudanca_de_rota.png` | 🚩 MARCO da Fase 4: (a1) classe com o antes × (a2) classe 3 só com o durante (primeira hora sem rótulo); (b) ciclos de pressão dentro do slugging; (c) teto da validação × testes de poço novo. Gerada por `src/figura_marco_rota.py` (30/11/2026) | `(nova)` |
| `atalho_auc_nivel_vs_oscilacao.png` | Atalho de nível: AUC de cada feature sozinha (treino × validação) e dentro do mesmo poço; gerada por `src/figura_atalho_nivel.py` (30/11/2026) | `(nova)` |
| `assinatura_amplitude_pico_a_pico.png` | Amplitude pico a pico da pressão: normal x slugging | `f08_amplitude.png` |
| `assinatura_desvio_padrao_pressoes.png` | Desvio-padrão das pressões: normal x slugging (versão do relatório) | `f05_std.png` |
| `assinatura_desvio_ptpt_pmonckp_cic.png` | Desvio-padrão da P-TPT e da P-MON-CKP: normal x slugging (versão do pôster do CIC) | `figura1_cic.png` |
| `assinatura_detector_janela_5min.png` | Coeficiente de variação numa janela de 5 min separa as classes | `f11_detector.png` |
| `assinatura_detector_janelas_3e5min.png` | Detector com janelas de 3 e 5 min (comparação com o benchmark) | `f21_detector_180.png` |
| `assinatura_distribuicao_ptpt.png` | Distribuição dos valores de P-TPT: normal x slugging | `f06_dist.png` |
| `dados_contagem_instancias_classe_origem.png` | Quantas instâncias há de cada classe e origem (real, simulada) | `f01_contagem.png` |
| `dados_duracao_gravacoes.png` | Duração das gravações por classe | `f02_duracao.png` |
| `ilustracao_ciclo_severe_slugging_ia.png` | Ilustração do ciclo do severe slugging no riser (gerada com IA para fins didáticos; declarar na legenda) | `(nova)` |
| `ilustracao_sensores_3w_ia.png` | Ilustração da posição dos sensores do 3W (gerada com IA para fins didáticos; declarar na legenda) | `(nova)` |
| `logo_prh_anp.jpg` | Logo do PRH-ANP | `prh_extraida_1_Im1.jpg` |
| `metodo_fluxograma_pipeline.png` | Fluxograma do pipeline do trabalho | `figura_fluxograma.png` |
| `metodo_janela_deslizante_30min.png` | Janela deslizante de 30 min sobre a pressão real | `figura2_metodo.png` |
| `origem_amplitude_real_vs_simulado.png` | Amplitude do slugging: poços reais x instâncias simuladas | `f16_amplitude_origem.png` |
| `origem_periodo_real_vs_simulado.png` | Período do slugging: poços reais x instâncias simuladas | `f15_periodo_origem.png` |
| `qualidade_buracos_nan_29_variaveis.png` | Valores faltantes nas 29 variáveis do 3W | `f17_nan_todas.png` |
| `qualidade_buracos_nan_sensores_principais.png` | Percentual de valores faltantes (NaN) nos sensores principais | `f03_nan.png` |
| `qualidade_congelados_29_variaveis.png` | Sensores travados nas 29 variáveis do 3W | `f18_frozen_todas.png` |
| `qualidade_selecao_variaveis_benchmark.png` | Seleção de variáveis pela regra do benchmark (NaN > 10% ou CV < 1%) | `f19_selecao_variaveis.png` |
| `qualidade_sensores_congelados_principais.png` | Percentual de tempo com sensor travado nos sensores principais | `f04_frozen.png` |
| `ritmo_autocorrelacao.png` | Autocorrelação: picos regulares confirmam a periodicidade | `f10_autocorr.png` |
| `ritmo_checagem_fft_banda_larga.png` | Checagem da FFT com banda larga (até 3 h) | `f20_fft_checagem.png` |
| `ritmo_crescendo_envelope_ptpt.png` | Envelope da P-TPT: a oscilação do slugging crescendo ao longo das horas | `f14_crescendo.png` |
| `ritmo_espectro_frequencia.png` | Espectro de frequência: pico do slugging na faixa de 30 a 60 min | `f09_espectro.png` |
| `ritmo_periodo_dominante_cic.png` | ⚠️ Mostra 41 min, que é a harmônica; o período real do WELL-00014 é de cerca de 80 a 89 min (ver `ritmo_tira_teima_periodo.png`). Não usar no texto | `figura_periodo.png` |
| `ritmo_periodo_dominante_fft.png` | Período dominante de cada instância de slugging (FFT) | `f07_periodo.png` |
| `sensores_correlacao_por_classe.png` | Correlação entre sensores dentro de cada instância, por classe | `f13_correlacao.png` |
| `sensores_propagacao_fundo_superficie.png` | Defasagem entre o sensor de fundo (P-PDG) e o de superfície (P-MON-CKP) | `f12_propagacao.png` |
