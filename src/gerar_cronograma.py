"""
Painel de CRONOGRAMA / CONTROLE do TCC (Severe Slugging) — gera um HTML em
00_GUIAS_DO_TCC/1_onde_estamos_progresso.html com as fases, subetapas, status e o "onde estamos".

Data-driven: para atualizar, edite a lista PHASES (status: 'done' | 'doing' |
'todo') e rode:  python src/gerar_cronograma.py

Regra do projeto: sempre que finalizarmos uma análise profunda, atualizar este
painel E a memória (tcc-progress-log).
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "00_GUIAS_DO_TCC" / "1_onde_estamos_progresso.html"

# --------------------------------------------------------------------------- #
# Modelo de dados: fases e subetapas. status ∈ {done, doing, todo}
# --------------------------------------------------------------------------- #
PHASES = [
    {
        "id": "0", "nome": "Preparação", "prazo": "concluída",
        "sub": [
            ("Estrutura de pastas do projeto", "done"),
            ("Ambiente virtual (venv) + dependências", "done"),
            ("requirements.txt travado", "done"),
            ("Git + repositório privado no GitHub", "done"),
            ("Clonar o 3W dataset (data/raw)", "done"),
        ],
    },
    {
        "id": "1", "nome": "EDA / Caracterização de Amostra", "prazo": "concluída",
        "sub": [
            ("Inventário (contagem, origem, poços, duração)", "done"),
            ("Qualidade: NaN e congelamento (29 variáveis)", "done"),
            ("Assinatura do slugging (variabilidade, amplitude)", "done"),
            ("Ritmo por FFT / autocorrelação / espectro", "done"),
            ("Propagação entre sensores (fundo→superfície)", "done"),
            ("Real × Simulado", "done"),
            ("Seleção de variáveis (regra do benchmark)", "done"),
            ("Relatório HTML de caracterização", "done"),
            ("Análise comportamental crítica (gráfico a gráfico, P2.4)", "done"),
            ("Decisão de descartes por qualidade (rota da limpeza)", "done"),
            ("Desenho do prognóstico (rótulo 103 → entre instâncias)", "done"),
            ("Definir poço-foco (WELL-00014) e poço-controle (WELL-00001)", "done"),
            ("Corrigir 4 figuras sinalizadas (f09, f11, f12, f13)", "done"),
        ],
    },
    {
        "id": "2", "nome": "Limpeza", "prazo": "concluída",
        "sub": [
            ("Escopo: WELL-00014 + WELL-00001 + simuladas (classes 0/3)", "done"),
            ("P-PDG=0/congelados → ausente; NaN só gaps curtos (<30s)", "done"),
            ("Disponibilidade por instância (var >50% ausente = fora)", "done"),
            ("Salvar limpo em data/interim/limpo + sumário CSV", "done"),
            ("(normalização movida p/ Fase 3 — train-only)", "done"),
        ],
    },
    {
        "id": "3", "nome": "Janelamento (sliding window)", "prazo": "concluída",
        "sub": [
            ("Look-back 30 min (1800) + stride 60 s definidos", "done"),
            ("Rótulo por instância (sem 103 → entre instâncias)", "done"),
            ("Features núcleo: P-MON-CKP + P-TPT + T-JUS-CKP", "done"),
            ("Split honesto real-no-teste (val/test 100% real; sim → treino)", "done"),
            ("Arrays SEM escala (scaler adiado p/ Fase 4, train-only)", "done"),
            ("Salvar X/y + manifesto em data/processed", "done"),
            ("Ablações registradas: normalização 3-braços + 2×3 features", "done"),
        ],
    },
    {
        "id": "4", "nome": "Modelos Baseline", "prazo": "em andamento",
        "sub": [
            ("Carregar as janelas no notebook 04 (xgboost instalado)", "done"),
            ("Bibliografia de cada etapa (bibliografia/: BibTeX + 17 fichamentos conferidos, PDFs na pasta Bibliografias)", "done"),
            ("30 features por janela (src/features_janela.py + notebook 04, blocos 1 a 6; conferido à mão e com a SciPy)", "done"),
            ("Baseline burro (dummy): o piso de comparação (src/baseline_dummy.py)", "done"),
            ("Diagnóstico do atalho de nível: AUC de cada feature + checagem no mesmo poço (src/figura_atalho_nivel.py; guia 2, Parte 5)", "done"),
            ("XGBoost baseline com 30 features (padrões de Probst et al. 2019): F1 = 1,000 na validação (teto, classe = poço)", "done"),
            ("Ablação: XGBoost só com oscilação e forma (12 features): também 1,000 na validação", "done"),
            ("Testes de generalização 1 a 6 (testes/; compilado em testes/RESULTADOS_COMPILADOS.md)", "done"),
            ("🚩 MARCO: rótulos do 3W conferidos (classe 3 sem o antes) e decisão A + B (docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md)", "done"),
            ("Camada B, passo 0a: referência de erro de previsão (Hyndman e Koehler, 2006) lida e fichada", "done"),
            ("Camada B, passo 0b: física do ciclo fichada pelo Docling (Pedersen 2017; Banjara 2025; Alameedy 2025; De Maman 2024; Casolo 2022; Xu 2023; Chen 2025): 40 referências", "done"),
            ("Plano pós-tira-teima: janela com método, desenho da camada B e poços extras (docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md)", "done"),
            ("Poços normais extras no pipeline oficial: split v2 por poço inteiro (src/split_v2_pocos_extras.py); dummy e XGBoost refeitos: validação AINDA no teto (1,000 × 0,999)", "done"),
            ("Tira-teima do período: 41 min era harmônica; WELL-00014 ≈ 80 a 89 min (src/analise_periodo_ciclos.py)", "done"),
            ("Desempate 30 × 12 por bootstrap de 1.000 rodadas, sorteio por grupo: a regra deu NÃO, o de 30 continua principal na validação; entra como resultado e limitação (src/bootstrap_desempate.py, src/figura_desempate.py; guia 2, Parte 9)", "done"),
            ("Camada B, passo 1: alvo montado (picos por D1 find_peaks e D2 AMPD, conferidos pela autocorrelação); faltam as decisões 14 e 15 do Caio", "doing"),
            ("Camada B, passo 2: XGBoost × regra simples (um período depois do último pico), por arquivo", "todo"),
            ("Primeira hora Desconhecida retirada e TODOS os experimentos refeitos, antes × depois (src/filtrar_primeira_hora.py, src/comparar_primeira_hora.py)", "done"),
            ("Exploração: z-score + PCA e distribuições das features (fora do texto principal)", "todo"),
            ("LSTM baseline (instalar TensorFlow; scaler train-only)", "todo"),
            ("Registrar F1/precisão/recall/PR-AUC em results", "done"),
            ("DOE: bibliografia de planejamento de experimentos (Montgomery e Runger 2021; Lujan-Moreno et al. 2018; Bergstra; Probst; Demšar; Bartz)", "done"),
            ("DOE: escolher o desenho (opção 1 clássica, 2 ML ou 3 meio-termo), fatores e níveis, incluindo a janela 5/10/15/30 min (camada A)", "todo"),
            ("DOE: montar a matriz de testes e rodar a triagem (screening) com o XGBoost", "todo"),
            ("DOE: ANOVA dos efeitos e interações; fixar os parâmetros nossos com base no resultado", "todo"),
        ],
    },
    {
        "id": "5", "nome": "Otimização de Hiperparâmetros", "prazo": "a iniciar",
        "sub": [
            ("Busca (Optuna) para LSTM", "todo"),
            ("Busca (Optuna) para XGBoost", "todo"),
            ("Validação cruzada temporal (dentro do poço-foco)", "todo"),
        ],
    },
    {
        "id": "6", "nome": "Avaliação e Generalização", "prazo": "a iniciar",
        "sub": [
            ("Métricas + curva Precision-Recall", "todo"),
            ("Análise de lead time (diferencial)", "todo"),
            ("Validação no WELL-00001 (controle) e nas simuladas", "todo"),
            ("Comparação com a literatura", "todo"),
        ],
    },
    {
        "id": "7", "nome": "Explicabilidade (SHAP)", "prazo": "a iniciar",
        "sub": [
            ("SHAP do melhor modelo", "todo"),
            ("Checar coerência físico-operacional", "todo"),
            ("Figuras + discussão para o Cap. 4", "todo"),
        ],
    },
    {
        "id": "8", "nome": "Persona do Poço Propenso & Generalização", "prazo": "a iniciar",
        "sub": [
            ("Extrair características do poço propenso (pressões, gradientes, ABER-CKP, variabilidade)", "todo"),
            ("Contraste normal × slugging no WELL-00001 (validação da persona)", "todo"),
            ("Montar o perfil/persona de risco (fingerprint transferível)", "todo"),
            ("Gráficos ANTES × DEPOIS (assinatura visual do poço propenso)", "todo"),
            ("Argumentar generalização da característica (coerência física + SHAP)", "todo"),
        ],
    },
    {
        "id": "9", "nome": "Escrita e Defesa", "prazo": "a iniciar",
        "sub": [
            ("Redação contínua (Cap. 1–5)", "todo"),
            ("Exame de qualificação", "todo"),
            ("Monografia final", "todo"),
            ("Defesa (slides + ensaio)", "todo"),
            ("Trabalho futuro: proposta de bancada experimental de mitigação", "todo"),
            ("Entrega do relatório final", "todo"),
        ],
    },
]

FOCO_ATUAL = "Fase 4, camada B, passo 1 (o alvo): os picos da P-TPT foram achados por dois detectores independentes e conferidos pela autocorrelação; 67.580 janelas têm alvo (minutos até o próximo pico). Falta o Caio decidir os parâmetros do detector (decisão 14) e o que fazer com os 15 arquivos de detecção duvidosa (decisão 15). Detalhes no guia 2, Parte 10."
META_IMEDIATA = "Decisões 14 e 15 → aplicar o filtro escolhido e salvar o alvo final → camada B, passo 2: regressão XGBoost (B1 e B2) com busca aleatória dentro do treino, contra a regra periódica simples, com MAE em minutos e MAE relativo por arquivo."

# --------------------------------------------------------------------------- #
# FASE ATUAL EM TÓPICOS (pedido do Caio, 02/12/2026): o que foi feito, o que
# está em andamento e o que vem, em blocos, com ✓ / ▶ / ○ em cada passo.
# --------------------------------------------------------------------------- #
FASE_ATUAL_TITULO = "Fase 4 (Modelos baseline e camadas A e B), passo a passo"  # título do painel
FASE_ATUAL_DETALHE = [  # lista de blocos: (título do bloco, [(passo, status), ...])
    ("1. Baseline e o teto da validação (28 a 30/11)", [  # bloco 1
        ("30 features por janela: 9 estatísticas de Marins et al. (2021) + amplitude, nos 3 sensores", "done"),  # passo
        ("Dummy como piso (F1 de slugging 0,70; PR-AUC 0,538)", "done"),  # passo
        ("XGBoost com os padrões de Probst et al. (2019): F1 = 1,000 na validação (teto)", "done"),  # passo
        ("Ablação com 12 features (só oscilação): também no teto", "done"),  # passo
        ("Diagnóstico do atalho de nível: a temperatura identifica o poço (guia 2, Parte 5)", "done"),  # passo
    ]),  # fim do bloco 1
    ("2. Testes de generalização (30/11, pasta testes/)", [  # bloco 2
        ("Teste 1, poço novo: recall 0,43 (30) × 0,89 (12)", "done"),  # passo
        ("Teste 2, impacto do simulado (benchmark do 3W)", "done"),  # passo
        ("Teste 3, adivinhar a origem: real e simulado distinguíveis", "done"),  # passo
        ("Teste 4, normais de poço novo: alarme falso 45% → 12% com outros poços", "done"),  # passo
        ("Teste 5, futuro do mesmo poço: F1 0,998 (30) × 0,972 (12)", "done"),  # passo
        ("Teste 6, só pressões: o atalho é o nível da temperatura", "done"),  # passo
    ]),  # fim do bloco 2
    ("3. 🚩 Marco e tira-teima (30/11)", [  # bloco 3
        ("Rótulos do 3W conferidos: a classe 3 não tem o período antes do evento (0 de 32)", "done"),  # passo
        ("Decisão do Caio: duas camadas, A (detecção precoce) e B (próximo pico)", "done"),  # passo
        ("Período corrigido: 41 min era harmônica; WELL-00014 com cerca de 85 min", "done"),  # passo
        ("Primeira hora Desconhecida retirada e todos os experimentos refeitos", "done"),  # passo
        ("Física do ciclo fichada pelo Docling (7 referências)", "done"),  # passo
    ]),  # fim do bloco 3
    ("4. Planejamento e split v2 (01/12)", [  # bloco 4
        ("Níveis da janela para o DOE: 10, 30, 45 e 90 min", "done"),  # passo
        ("Poços normais extras por poço inteiro (split v2): a validação continua no teto", "done"),  # passo
        ("Hiperparâmetros da regressão: espaço do Grinsztajn et al. (2022), busca dentro do treino", "done"),  # passo
        ("Camada B com duas variantes, B1 e B2", "done"),  # passo
    ]),  # fim do bloco 4
    ("5. Desempate 30 × 12 (01 e 02/12, guia 2 Parte 9)", [  # bloco 5
        ("Bootstrap de 1.000 rodadas com sorteio por grupo", "done"),  # passo
        ("Regra do um erro-padrão: NÃO; o 30 continua principal na validação", "done"),  # passo
        ("Achado: o 12 separa sempre (PR-AUC = 1); os erros dele são do limiar", "done"),  # passo
        ("Figuras e registro em todos os guias", "done"),  # passo
    ]),  # fim do bloco 5
    ("6. Camada B, passo 1: o alvo (02/12, guia 2 Parte 10)", [  # bloco 6 (o atual)
        ("Detector D1 (find_peaks) com os parâmetros do plano", "done"),  # passo
        ("Detector D2 (AMPD, sem parâmetros) para conferir", "done"),  # passo
        ("Conferência com a autocorrelação: 9 de 106 arquivos fora de ± 15%", "done"),  # passo
        ("Grade de sensibilidade (45 combinações): os parâmetros quase não importam", "done"),  # passo
        ("Alvo de 67.580 janelas + confirmação do pico sem olhar o futuro + regra simples", "done"),  # passo
        ("Bibliografia lida pelo Docling: Scholkmann 2012, Virtanen 2020, Frénay 2014", "done"),  # passo
        ("Figuras e registro em todos os guias", "done"),  # passo
        ("Decisão 14 do Caio: parâmetros do D1", "doing"),  # passo
        ("Decisão 15 do Caio: o que fazer com os 15 arquivos de detecção duvidosa", "doing"),  # passo
        ("Aplicar o filtro escolhido e salvar o alvo final", "todo"),  # passo
    ]),  # fim do bloco 6
    ("7. Camada B, passo 2: a regressão", [  # bloco 7
        ("Regra periódica simples como piso (MAE em minutos por arquivo)", "todo"),  # passo
        ("B1: XGBoost só com a janela, busca aleatória dentro do treino", "todo"),  # passo
        ("B2: B1 + minutos desde o último pico confirmado + último período", "todo"),  # passo
        ("MAE e MAE relativo, por arquivo, real e simulado separados (Hyndman e Koehler, 2006)", "todo"),  # passo
        ("Checagem com todos os arquivos (opção a), se a decisão 15 for d", "todo"),  # passo
        ("Figuras, discussão e registro (guia 2, Parte 11)", "todo"),  # passo
    ]),  # fim do bloco 7
    ("8. Camada A: DOE da janela", [  # bloco 8
        ("Gerar as features para as janelas de 10, 45 e 90 min", "todo"),  # passo
        ("Escolher o desenho do DOE (opção 1, 2 ou 3) e montar a matriz de testes", "todo"),  # passo
        ("Rodar a triagem com o XGBoost e a ANOVA dos efeitos", "todo"),  # passo
        ("Com quantos minutos o modelo reconhece o slugging, frente às 5 h dos especialistas", "todo"),  # passo
    ]),  # fim do bloco 8
    ("9. Fechamento da Fase 4", [  # bloco 9
        ("Métricas por arquivo nas duas camadas", "todo"),  # passo
        ("Calibração do limiar (opcional)", "todo"),  # passo
        ("Conferir os volumes de Banjara (2025) e Chen (2025)", "todo"),  # passo
        ("Depois: LSTM (Fase 5), SHAP (Fase 7) e o teste oficial, uma vez só", "todo"),  # passo
    ]),  # fim do bloco 9
]  # fim da fase atual em tópicos

# Painel "Onde estamos": tem que estar SEMPRE completo (é a base do Caio para retomar o TCC).
# Atualizar a cada sessão: fase atual, feito, decisões, próximos passos, pendências, paralelo, caminhos.
ONDE_ESTAMOS = {
    "Fase atual": [
        "Fase 4 em andamento. 🚩 MARCO (30/11): duas camadas, A (detecção precoce) + B (prognóstico do próximo pico); nota completa em docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md, figura results/reports/figs/marco_mudanca_de_rota.png, guia 2 Parte 6.",
        "Testes de generalização 1 a 6 (testes/): poço novo recall 0,43 (30 features) × 0,89 (12); alarme falso em normal novo 0,36 × 0,12; futuro do mesmo poço 0,998 × 0,972; simulado não substitui o real; tirar toda a temperatura não ajuda.",
        "Desempate 30 × 12 resolvido (02/12, guia 2 Parte 9): bootstrap de 1.000 rodadas; erro-padrão 0,0001 (30) e 0,0165 (12); a regra mantém o de 30 como principal NA VALIDAÇÃO; IC 95% da diferença 0,000 a 0,047. O 12 separa sempre (PR-AUC = 1) e erra só pelo limiar. No texto: resultado e limitação (a validação não discrimina; a diferença aparece nos testes de poço novo).",
        "Primeira hora Desconhecida: retirada em 30/11 (tabelas *_sem1h) e tudo refeito; nenhuma conclusão se inverteu.",
        "Camada B, passo 1 (02/12, guia 2 Parte 10): picos da P-TPT por D1 (find_peaks) e D2 (AMPD, sem parâmetros); no WELL-00014 período 80,6 min pelos picos × 79,7 pela autocorrelação, concordância 1,00, ciclo varia 4%; parâmetros quase não importam (grade de 45 combinações); 67.580 janelas com alvo; 15 arquivos de detecção duvidosa (nenhum no teste).",
        "Passo 1 feito (30/11): 30 features por janela em data/processed/features_L1800_s60_30feat (src/features_janela.py + notebook 04). Zero faltantes; desvio da P-TPT na validação: mediana 15 kPa (normal) × 505 kPa (slugging).",
        "Bibliografia: 43 referências em bibliografia/ (todas lidas pelo Docling; as 3 mais novas em 02/12: Scholkmann 2012, Virtanen 2020, Frénay 2014). Antes: 27 referências em bibliografia/ (BibTeX + fichamento com página; PDFs em PRH bolsa/Bibliografias). Plano da Fase 4 com cada decisão referenciada em docs/dossie-metodologico/fase-4-baseline-plano.md.",
        "Atalho de nível medido (30/11, guia 2, Parte 5): na validação e no teste classe = poço; o nível da temperatura separa ali com AUC = 1,000 (0,55 no treino), enquanto desvio e amplitude da P-TPT separam nos três conjuntos e dentro do mesmo poço (AUC ≈ 0,97). Temperatura do WELL-00001 conferida: não está travada.",
        "DOE: bibliografia pronta (Montgomery e Runger 2021, cap. 14 lido nas p. 283 a 287; Lujan-Moreno et al. 2018) e chutes iniciais em docs/dossie-metodologico/plano-doe-opcoes.md; escolha do desenho ainda em aberto.",
    ],
    "Já concluído": [
        "Fase 0 (Setup): venv Python 3.13, repositório no GitHub, dataset 3W clonado; só classes 0 (Normal) e 3 (Severe Slugging).",
        "Fase 1 (EDA): 594 instâncias normais + 106 de slugging (32 reais, 74 simuladas); ~97% do slugging real vem de um único poço (WELL-00014); período dominante ≈ 41 min pela FFT de teto 60 min (CORRIGIDO em 30/11: era harmônica; WELL-00014 ≈ 80 a 89 min); a assinatura é a variabilidade da pressão, não o nível.",
        "Fase 2 (Limpeza): 199 instâncias limpas; sensor congelado ou zerado vira ausente; só lacunas de até 30 s são interpoladas (bug de interpolação corrigido e verificado 199/199).",
        "Fase 3 (Janelamento): janelas de 30 min, passo de 60 s, 3 variáveis; treino 79.021 (93,6% slugging), validação 2.918 e teste 2.873, ambos 100% reais.",
        "Documentação (28/11): Obsidian migrado para o repositório; 00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md com o porquê de cada decisão, a herança do TCC do Ian (que descartou a classe 3), o que ainda falta referenciar e as possíveis discussões, gráficos e resultados.",
    ],
    "Decisões travadas": [
        "Features do XGBoost (Caio, 28/11): 9 estatísticas de Marins et al. (2021) + amplitude = 30 por janela, com as convenções de Marins; ablação só com oscilação e forma; z-score + PCA só exploratório.",
        "Look-back de 30 min (1.800 amostras a 1 Hz): JUSTIFICATIVA EM REVISÃO (30/11): o ciclo real do WELL-00014 tem cerca de 85 min, e 30 min cobrem cerca de 1/3 dele; o tamanho da janela vai para o DOE (níveis a decidir pelo Caio, por exemplo 30, 45, 60 e 90 min).",
        "Variáveis de entrada: P-MON-CKP, P-TPT e T-JUS-CKP (P-PDG e ABER-CKP fora por vazamento de classe; T-TPT só em ablação).",
        "Rótulo por instância (não existe rótulo 103 de transição no subconjunto); split por instância, val e teste só com dado real.",
        "Scaler ajustado só no treino (importa para a LSTM; árvores do XGBoost não precisam de escala).",
        "Métricas: F1 reportado de três formas (classe slugging, macro e micro; qual é a principal está em aberto), PR-AUC, precisão, recall e matriz de confusão, em várias sementes.",
        "Ablações registradas: normalização (global × por instância × por poço) e variáveis (2 × 3).",
        "Atalho de nível (Caio, 30/11): XGBoost com 30 e com 12 features (só oscilação) lado a lado; limitação classe = poço declarada no texto; critério de desempate fixado antes: a ablação vira principal se o F1 dela na validação ficar a até 1 erro-padrão do de 30 (regra do um erro-padrão, Hastie et al. 2009, p. 244). Base: Geirhos et al. (2020); Cawley e Talbot (2010).",
        "LSTM (Caio, 30/11): duas versões lado a lado, com o sinal original e com a média de cada janela subtraída (mesma ideia da ablação 30 × 12).",
        "Outra base de dados (Caio, 30/11): não entra; fica em trabalhos futuros.",
        "🚩 MARCO (Caio, 30/11): A + B, com B agora; prever minutos até o próximo pico, sempre contra a regra simples; título mantido. Base: Vargas et al. (2019), p. 3, 4, 5 e 6.",
        "Desempate (Caio, 02/12): a regra fixada antes foi aplicada e deu NÃO; o XGBoost de 30 features é o principal na validação, e o de 12 é discutido pelos testes de generalização. Métodos com nome (bootstrap, regra do um erro-padrão) explicados na Revisão.",
        "Hiperparâmetros do XGBoost (Caio, 30/11): padrões ótimos para AUC de Probst et al. (2019, Tabela 3, p. 15).",
        "Caso de uso (Caio, 30/11): poços novos e monitoramento dos mesmos poços.",
        "SHAP mantido na Fase 7 para explicar cada alerta (Lundberg e Lee 2017: Kernel SHAP serve para o XGBoost e Deep SHAP para a LSTM).",
    ],
    "Próximos passos (em ordem)": [
        "1. Camada B: decisões 14 e 15 do Caio; aplicar o filtro; passo 2, regressão XGBoost (B1 e B2) com busca aleatória dentro do treino contra a regra periódica simples (MAE e MAE relativo por arquivo, real e simulado separados).",
        "2. DOE, incluindo a janela 5/10/15/30 min (camada A: com quantos minutos o modelo reconhece o slugging, frente às 5 h dos especialistas).",
        "3. LSTM (Fase 5) nas duas camadas (instalar TensorFlow com GPU; no Windows, via WSL2).",
        "4. SHAP (Fase 7) nas duas camadas.",
        "5. Teste oficial, uma vez só, e escrita.",
    ],
    "Pendências e pontos em aberto": [
        "🟡 Decisão 14 (camada B): parâmetros do D1 (recomendação: manter 60 s, 50% e 30%, justificando pela grade e pelo AMPD).",
        "🟡 Decisão 15 (camada B): 15 arquivos de detecção duvidosa: (a) manter, (b) tirar, (c) reportar separado, (d) consenso por pico (recomendação: d + a como checagem).",
        "Escolher o desenho do DOE (opção 1, 2 ou 3), os fatores e os níveis; ler antes as seções 14.5, 14.6, 14.8, 14.10 e 14.11 de Montgomery e Runger (2021).",
        "Baixar o PDF do Lujan-Moreno et al. (2018) (Elsevier, pede CAPTCHA no download).",
        "Quatro parâmetros ainda sem referência (congelamento 60 s, interpolação 30 s, passo 60 s, split 70/15/15): serão justificados pelo DOE.",
        "Bootstrap de 1.000 rodadas: FEITO (02/12), sorteio por grupo (Efron e Tibshirani, 1986, p. 62 e 63).",
        "Qual forma de F1 é a principal: decidir na Fase 6 (avaliação).",
        "TensorFlow ainda não instalado no venv.",
        "Limitação de validade externa: praticamente um único poço real com slugging.",
        "🚩 Resolvido pelo marco: não há início de slugging nos arquivos; o prognóstico passa a ser o próximo pico (camada B).",
        "Daqui para frente, os experimentos usam as tabelas *_sem1h (primeira hora Desconhecida retirada; decisão do Caio, 30/11).",
        "Decididos em 01/12: janela 10, 30, 45 e 90 min; poços extras por poço inteiro; hiperparâmetros da regressão com referência (Grinsztajn, suplementar); camada B com B1 e B2. O teto da validação no split v2 foi tratado pela regra de desempate (Parte 9).",
        "Poços normais extras ENTRAM no pipeline oficial (decisão do Caio, 30/11): plano em docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md.",
        "Calibração do limiar (ainda não feita; opcional; o achado da Parte 9 mostra que os erros do 12 são de limiar); métricas por arquivo. Versão com 6 features descartada (Caio, 30/11).",

    ],
    "Trabalho paralelo (fora do núcleo)": [
        "CIC 2026: resumo (DOCX), pôster (90×120 cm) e apresentação oral de 11 slides entregues.",
        "Texto do TCC no Overleaf do Latex UNESP (projeto TCC_Texto_Overleaf, classe abntex2): https://latex.unesp.br/project/6a8e35c1820a3bcf4ba460b8",
    ],
    "Onde ficam as coisas": [
        "Os 4 guias: este painel (00_GUIAS_DO_TCC/1_onde_estamos_progresso.html) · discussões, decisões e resultados com referência (00_GUIAS_DO_TCC/2_discussoes_e_resultados.html, Partes 1 a 10) · roteiro do texto, parágrafo por parágrafo com o que citar (00_GUIAS_DO_TCC/3_roteiro_do_texto.html) · o porquê de cada decisão com referência (00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md)",
        "Código: Projeto/algoritmo/src · Notebooks: Projeto/algoritmo/notebooks · Janelas: data/processed/janelas_L1800_s60_3feat",
        "Tudo no repositório (fonte única desde 28/11/2026; Obsidian aposentado). Por que de cada decisão: 00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md · referências com página: bibliografia/ · índice: docs/README.md · detalhe por fase: docs/dossie-metodologico · explicações didáticas: docs/explicacoes · memória espelhada: docs/estado-do-projeto",
        "Repositório: github.com/CaioMoraes-enginer/severe-slugging-prognosis (público, branch master)",
    ],
}

ST = {
    "done": ("✓", "#2a9d8f", "Concluído"),
    "doing": ("▶", "#e9a72c", "Em andamento"),
    "todo": ("○", "#adb5bd", "A fazer"),
}


def _pct(sub):
    if not sub:
        return 0
    return round(100 * sum(1 for _, s in sub if s == "done") / len(sub))


def _phase_status(sub):
    if all(s == "done" for _, s in sub):
        return "done"
    if any(s in ("done", "doing") for _, s in sub):
        return "doing"
    return "todo"


def build_html():
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    total = sum(len(p["sub"]) for p in PHASES)
    feitas = sum(1 for p in PHASES for _, s in p["sub"] if s == "done")
    overall = round(100 * feitas / total)

    # trilha (roadmap strip)
    trilha = []
    for p in PHASES:
        st = _phase_status(p["sub"])
        cor = ST[st][1]
        atual = " atual" if st == "doing" else ""
        trilha.append(
            f'<div class="node{atual}"><div class="dot" style="background:{cor}">{p["id"]}</div>'
            f'<div class="nlbl">{p["nome"].split(" ")[0] if len(p["nome"])>16 else p["nome"]}</div></div>'
        )
    trilha_html = '<div class="trilha">' + '<div class="line"></div>'.join(trilha) + "</div>"

    # cards de fase
    cards = []
    for p in PHASES:
        st = _phase_status(p["sub"])
        pct = _pct(p["sub"])
        ico, cor, lbl = ST[st]
        subitems = "".join(
            f'<li class="s-{s}"><span class="mk" style="color:{ST[s][1]}">{ST[s][0]}</span> {txt}</li>'
            for txt, s in p["sub"]
        )
        cards.append(f"""
        <div class="card {st}">
          <div class="chead">
            <div class="badge" style="background:{cor}">{ico}</div>
            <div class="ctitle"><b>Fase {p['id']} — {p['nome']}</b>
              <span class="prazo">{p['prazo']}</span></div>
            <div class="cpct">{pct}%</div>
          </div>
          <div class="bar"><div class="fill" style="width:{pct}%;background:{cor}"></div></div>
          <ul class="subs">{subitems}</ul>
        </div>""")
    cards_html = "\n".join(cards)

    # painel da fase atual em tópicos (blocos com ✓ / ▶ / ○)
    blocos = []  # um <div> por bloco
    for titulo_bloco, passos in FASE_ATUAL_DETALHE:  # cada bloco da fase atual
        feitos = sum(1 for _, st_ in passos if st_ == "done")  # quantos passos prontos no bloco
        itens = "".join(  # um <li> por passo, com a marca e a cor do status
            f'<li class="s-{st_}"><span class="mk" style="color:{ST[st_][1]}">{ST[st_][0]}</span> {txt}</li>'  # passo
            for txt, st_ in passos)  # percorre os passos
        blocos.append(f'<div class="bloco"><h4>{titulo_bloco} <span class="bcont">{feitos}/{len(passos)}</span></h4>'  # título e contagem
                      f'<ul class="passos">{itens}</ul></div>')  # lista de passos
    fase_atual_html = "".join(blocos)  # junta os blocos

    # painel "Onde estamos" completo
    estamos = "".join(
        f'<div class="est"><h3>{titulo}</h3><ul>' + "".join(f"<li>{i}</li>" for i in itens) + "</ul></div>"
        for titulo, itens in ONDE_ESTAMOS.items()
    )

    css = """
    *{box-sizing:border-box} body{margin:0;font-family:'Segoe UI',system-ui,sans-serif;background:#f4f6fa;color:#233}
    header{background:linear-gradient(135deg,#1d3557,#2a9d8f);color:#fff;padding:36px 20px;text-align:center}
    header h1{margin:0;font-size:1.7rem} header p{opacity:.9;margin:.3rem 0 0;font-size:.95rem}
    .wrap{max-width:1000px;margin:0 auto;padding:22px}
    .panel{background:#fff;border-radius:14px;padding:20px 24px;margin:18px 0;box-shadow:0 3px 14px rgba(0,0,0,.06)}
    .ov{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
    .ov .big{font-size:2.6rem;font-weight:800;color:#2a9d8f}
    .ovbar{flex:1;min-width:220px} .ovbar .bar{height:16px}
    .foco{background:#fff7ed;border-left:5px solid #e9a72c;padding:12px 16px;border-radius:10px;margin-top:12px}
    .meta{background:#eafaf1;border-left:5px solid #2a9d8f;padding:12px 16px;border-radius:10px;margin-top:10px}
    .trilha{display:flex;align-items:flex-start;justify-content:space-between;margin:6px 0;overflow-x:auto;gap:2px}
    .trilha .line{flex:1;height:3px;background:#dde3ea;margin-top:19px;min-width:10px}
    .node{display:flex;flex-direction:column;align-items:center;min-width:60px}
    .node .dot{width:40px;height:40px;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
    .node .nlbl{font-size:.66rem;text-align:center;margin-top:4px;color:#555;max-width:74px}
    .node.atual .dot{box-shadow:0 0 0 4px rgba(233,167,44,.35)}
    .node.atual .nlbl{font-weight:700;color:#222}
    .bar{height:9px;background:#e9edf2;border-radius:6px;overflow:hidden;margin:8px 0}
    .bar .fill{height:100%;border-radius:6px}
    .card{background:#fff;border:1px solid #eef1f5;border-radius:12px;padding:14px 18px;margin:12px 0;box-shadow:0 2px 8px rgba(0,0,0,.04)}
    .card.done{opacity:.86}
    .chead{display:flex;align-items:center;gap:12px}
    .badge{width:30px;height:30px;border-radius:8px;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;flex:none}
    .ctitle{flex:1} .ctitle .prazo{display:inline-block;margin-left:8px;font-size:.72rem;color:#fff;background:#8895a7;border-radius:20px;padding:1px 9px;vertical-align:middle}
    .cpct{font-weight:800;color:#334}
    ul.subs{list-style:none;padding:0;margin:8px 0 0;columns:2;column-gap:26px}
    ul.subs li{font-size:.88rem;padding:3px 0;break-inside:avoid}
    ul.subs li .mk{font-weight:800;margin-right:5px}
    li.s-done{color:#7a8590;text-decoration:line-through}
    .legend{font-size:.82rem;color:#666;margin-top:6px}
    .legend b{margin:0 4px}
    .bloco{border-left:4px solid #e9a72c;background:#fffdf8;border-radius:8px;padding:8px 14px;margin:10px 0}
    .bloco h4{margin:0 0 4px;font-size:.95rem;color:#1d3557} .bloco .bcont{font-size:.78rem;color:#888;font-weight:400;margin-left:6px}
    ul.passos{list-style:none;padding:0;margin:0} ul.passos li{font-size:.88rem;padding:2px 0}
    ul.passos li .mk{font-weight:800;margin-right:6px}
    ul.passos li.s-done{text-decoration:none;color:#55616c} ul.passos li.s-doing{font-weight:600;color:#9a6200}
    .estamos{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:12px}
    .est{background:#f8fafc;border:1px solid #e6ebf1;border-radius:10px;padding:10px 14px}
    .est h3{margin:0 0 6px;font-size:.95rem;color:#1d3557}
    .est ul{margin:0;padding-left:18px} .est li{font-size:.86rem;margin:3px 0;line-height:1.35}
    @media(max-width:720px){.estamos{grid-template-columns:1fr}}
    footer{text-align:center;color:#888;padding:26px;font-size:.82rem}
    @media(max-width:640px){ul.subs{columns:1}}
    """

    return f"""<!doctype html><html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cronograma — TCC Severe Slugging</title><style>{css}</style></head><body>
<header>
  <h1>🗺️ Cronograma & Controle — TCC Severe Slugging</h1>
  <p>Prognóstico de Intermitência Severa · Caio Leandro de Moraes · atualizado em {now}</p>
</header>
<div class="wrap">

  <div class="panel">
    <div class="ov">
      <div class="big">{overall}%</div>
      <div class="ovbar">
        <div><b>Progresso geral</b> — {feitas} de {total} subetapas concluídas</div>
        <div class="bar"><div class="fill" style="width:{overall}%;background:#2a9d8f"></div></div>
        <div class="legend">Legenda: <b style="color:#2a9d8f">✓ concluído</b> ·
          <b style="color:#e9a72c">▶ em andamento</b> · <b style="color:#adb5bd">○ a fazer</b></div>
      </div>
    </div>
    <div class="foco">🎯 <b>Onde estamos (foco atual):</b> {FOCO_ATUAL}</div>
    <div class="meta">🏁 <b>Onde devemos chegar (meta imediata):</b> {META_IMEDIATA}</div>
  </div>

  <div class="panel">
    <b>🧭 {FASE_ATUAL_TITULO}</b> <span class="legend">(✓ feito · ▶ em andamento · ○ a fazer)</span>
    {fase_atual_html}
  </div>

  <div class="panel">
    <b>📌 Onde estamos, completo</b> <span class="legend">(atualizado em {now})</span>
    <div class="estamos">{estamos}</div>
  </div>

  <div class="panel">
    <b>Trilha das fases</b>
    {trilha_html}
  </div>

  {cards_html}

</div>
<footer>Painel gerado por <code>src/gerar_cronograma.py</code> · atualizar a cada análise profunda concluída · PRH-ANP/MCT nº 34 · UNESP</footer>
</body></html>"""


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_html(), encoding="utf-8")
    total = sum(len(p["sub"]) for p in PHASES)
    feitas = sum(1 for p in PHASES for _, s in p["sub"] if s == "done")
    print(f"OK -> {OUT}  ({feitas}/{total} subetapas = {round(100*feitas/total)}%)")


if __name__ == "__main__":
    main()
