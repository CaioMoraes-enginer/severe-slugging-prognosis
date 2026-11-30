# =============================================================================
# features_janela.py
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
# Transforma cada janela de 30 min (1.800 instantes × 3 sensores) em 30 números
# (10 estatísticas × 3 sensores), que viram uma linha da tabela do XGBoost.
#
# Por que resumir a janela: o XGBoost recebe uma tabela, não uma sequência;
# "desvio-padrão da P-TPT" significa a mesma coisa em qualquer janela.
#   Marins et al. (2021), seção 3.1; Turan e Jäschke (2021), p. 2.
#
# As 10 estatísticas (decisão do Caio em 28/11/2026, ver 00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md):
#   9 de Marins et al. (2021, seção 3.1): média, desvio-padrão, assimetria,
#   curtose, mínimo, máximo, mediana, 1º quartil e 3º quartil;
#   + amplitude (máximo − mínimo), porque árvores não calculam sozinhas a
#   diferença entre duas colunas e ela separou as classes na Fase 1.
#
# Convenções de cálculo (as mesmas de Marins et al., 2021, seção 3.1):
#   - desvio-padrão amostral, com N − 1 no denominador;
#   - assimetria g1 = m3 / m2^(3/2), com momentos centrais da janela;
#   - curtose em excesso g2 = m4 / m2^2 − 3 (a distribuição normal dá zero);
#   - quartis e mediana por interpolação linear (padrão do NumPy).
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas
# -----------------------------------------------------------------------------
import numpy as np  # NumPy: contas com vetores e matrizes (as janelas são matrizes)


# -----------------------------------------------------------------------------
# BLOCO 2 — Nomes das estatísticas, na ordem em que viram colunas
# -----------------------------------------------------------------------------
ESTATISTICAS = [  # lista com o nome curto de cada estatística (vira parte do nome da coluna)
    "media",       # 1. média: o "nível" da janela
    "desvio",      # 2. desvio-padrão: o quanto o sinal oscila (assinatura do slugging)
    "assimetria",  # 3. assimetria: se o sinal tem cauda para cima ou para baixo
    "curtose",     # 4. curtose em excesso: picos raros e caudas pesadas
    "minimo",      # 5. mínimo: o vale da janela
    "maximo",      # 6. máximo: o pico da janela
    "mediana",     # 7. mediana: o valor do meio, que não se deixa puxar por picos
    "q1",          # 8. 1º quartil: abaixo dele ficam 25% dos valores
    "q3",          # 9. 3º quartil: abaixo dele ficam 75% dos valores
    "amplitude",   # 10. amplitude = máximo − mínimo (acrescentada pelo Caio)
]  # fim da lista de estatísticas

# Grupos usados na ablação do "atalho de nível" (00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md, Fase 4):
ESTATISTICAS_NIVEL = ["media", "minimo", "maximo", "mediana", "q1", "q3"]  # as 6 que medem nível (podem denunciar o poço)
ESTATISTICAS_OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # as 4 que medem oscilação e forma


# -----------------------------------------------------------------------------
# BLOCO 3 — Nomes das colunas finais (estatística + sensor)
# -----------------------------------------------------------------------------
def nomes_das_colunas(sensores):  # recebe a lista de sensores, por exemplo ["P-MON-CKP", "P-TPT", "T-JUS-CKP"]
    """Devolve os 30 nomes de coluna, no formato 'estatistica__SENSOR'."""  # explicação curta da função
    nomes = []  # lista vazia que vai receber os nomes
    for sensor in sensores:  # percorre os sensores na mesma ordem das colunas do array
        for est in ESTATISTICAS:  # para cada sensor, percorre as 10 estatísticas
            nomes.append(f"{est}__{sensor}")  # junta estatística e sensor com dois sublinhados (ex.: desvio__P-TPT)
    return nomes  # devolve a lista completa (3 sensores × 10 estatísticas = 30 nomes)


# -----------------------------------------------------------------------------
# BLOCO 4 — O cálculo das 10 estatísticas para um LOTE de janelas
# -----------------------------------------------------------------------------
def estatisticas_do_lote(lote):  # 'lote' é um array com formato (n_janelas, 1800, n_sensores)
    """Calcula as 10 estatísticas de cada sensor em cada janela do lote.

    Entrada: array (n_janelas, n_instantes, n_sensores).
    Saída:   array (n_janelas, n_sensores * 10), na ordem de nomes_das_colunas().
    """  # documentação da função
    x = np.asarray(lote, dtype=np.float64)  # converte para float64 (precisão dupla) para as potências 3 e 4 não perderem precisão
    n = x.shape[1]  # número de instantes em cada janela (N = 1.800 para 30 min a 1 Hz)

    media = x.mean(axis=1)  # média de cada sensor em cada janela (soma dos valores dividida por N), eixo 1 = tempo
    desvio_centro = x - media[:, None, :]  # desvios em relação à média: (x_i − média), repetindo a média ao longo do tempo
    m2 = (desvio_centro ** 2).mean(axis=1)  # 2º momento central: média dos desvios ao quadrado (variância com N)
    m3 = (desvio_centro ** 3).mean(axis=1)  # 3º momento central: média dos desvios ao cubo (base da assimetria)
    m4 = (desvio_centro ** 4).mean(axis=1)  # 4º momento central: média dos desvios à quarta (base da curtose)

    desvio = np.sqrt(m2 * n / (n - 1))  # desvio-padrão amostral: troca o denominador N por N − 1 (convenção de Marins)

    with np.errstate(divide="ignore", invalid="ignore"):  # evita aviso quando a janela é constante (m2 = 0 → divisão por zero)
        assimetria = m3 / m2 ** 1.5  # assimetria g1 = m3 / m2^(3/2); janela constante vira NaN (não há forma a medir)
        curtose = m4 / m2 ** 2 - 3.0  # curtose em excesso g2 = m4 / m2^2 − 3; janela constante também vira NaN

    minimo = x.min(axis=1)  # menor valor de cada sensor na janela
    maximo = x.max(axis=1)  # maior valor de cada sensor na janela
    q1, mediana, q3 = np.percentile(x, [25, 50, 75], axis=1)  # quartis e mediana de uma vez, por interpolação linear
    amplitude = maximo - minimo  # amplitude (faixa) da janela: pico menos vale

    blocos = [media, desvio, assimetria, curtose, minimo, maximo, mediana, q1, q3, amplitude]  # as 10 estatísticas, na ordem de ESTATISTICAS
    empilhado = np.stack(blocos, axis=2)  # junta num array (n_janelas, n_sensores, 10): estatísticas lado a lado por sensor
    return empilhado.reshape(x.shape[0], -1)  # achata para (n_janelas, n_sensores × 10), sensor por sensor, igual aos nomes das colunas


# -----------------------------------------------------------------------------
# BLOCO 5 — Rodar em lotes, para não estourar a memória
# -----------------------------------------------------------------------------
def extrair_features(X, tamanho_lote=2000, mostrar_progresso=True):  # X: (n_janelas, 1800, n_sensores); pode vir de np.load(..., mmap_mode="r")
    """Aplica estatisticas_do_lote() em pedaços de 'tamanho_lote' janelas e junta tudo."""  # documentação da função
    total = X.shape[0]  # número total de janelas do conjunto (treino, validação ou teste)
    saidas = []  # lista que vai guardar o resultado de cada lote
    for inicio in range(0, total, tamanho_lote):  # anda de 'tamanho_lote' em 'tamanho_lote' janelas (0, 2000, 4000, ...)
        fim = min(inicio + tamanho_lote, total)  # última janela do lote, sem passar do total
        saidas.append(estatisticas_do_lote(X[inicio:fim]))  # calcula as estatísticas do lote e guarda
        if mostrar_progresso:  # se pediu para mostrar o andamento
            print(f"  janelas {fim:>6} de {total} ({100 * fim / total:5.1f}%)", end="\r")  # imprime o progresso na mesma linha
    if mostrar_progresso:  # depois do laço
        print()  # pula uma linha para o próximo print não ficar em cima do progresso
    return np.vstack(saidas).astype(np.float32)  # junta os lotes em uma tabela só e volta para float32 (metade da memória)
