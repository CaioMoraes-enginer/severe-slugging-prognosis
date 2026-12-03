# =============================================================================
# camada_b_alvo.py — Camada B, passo 1: detectar os picos da P-TPT e montar o alvo
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# O que faz:
#   1. Em cada arquivo de slugging limpo (Fase 2), detecta os picos de pressão
#      da P-TPT com DOIS detectores independentes (regra: período e picos sempre
#      conferidos por pelo menos 2 métodos, erro nº 17/18 da memória):
#        - D1: find_peaks do SciPy no sinal suavizado, com distância mínima de
#              meio período do arquivo e proeminência de 30% da amplitude
#              (parâmetros propostos no plano, seção 2.2; EM AVALIAÇÃO);
#        - D2: AMPD (detecção automática de picos em várias escalas), que não
#              tem parâmetro nenhum e foi feito para sinais quase periódicos
#              (Scholkmann et al., 2012, referência ainda a obter e ler).
#   2. Confere: período pelos picos × período pela autocorrelação, e quantos
#      picos os dois detectores concordam.
#   3. Monta o alvo de cada janela de slugging (tabelas sem a primeira hora):
#      minutos entre o FIM da janela e o próximo pico (D1).
#   4. Guarda, para o passo 2, o que a regra periódica simples e a variante B2
#      podem usar SEM olhar o futuro: o último pico JÁ CONFIRMADO no fim da
#      janela (um pico só é confirmado quando a pressão já caiu o bastante
#      depois dele) e o último período entre picos confirmados.
#   4b. Marca, em cada janela, se o próximo pico é confirmado pelos DOIS
#      detectores (coluna proximo_pico_consenso). Decisão 15 do Caio (02/12/2026):
#      a análise principal usa só essas janelas (consenso por pico, opção d) e a
#      opção a (todas as janelas) roda à parte como checagem (Frénay e
#      Verleysen, 2014, p. 849 a 856 e 862). Decisão 14: parâmetros do D1 mantidos.
#   5. Mede a sensibilidade de D1 aos parâmetros (suavização, distância,
#      proeminência), para o Caio decidir olhando as figuras.
#
# Física: o pico é o fim do acúmulo de líquido, logo antes do blowout
# (Pedersen et al., 2017, p. 271 e 272; Alameedy et al., 2025, p. 82; Casolo,
# 2022, p. 2: a pressão do gás chega ao máximo quando o líquido enche o riser).
#
# Saídas: results/camada_b_picos.csv            (um pico por linha)
#         results/camada_b_picos_por_arquivo.csv (conferência por arquivo)
#         results/camada_b_sensibilidade.csv     (grade de parâmetros)
#         data/processed/camada_b_alvo_sem1h.parquet (uma janela por linha)
# As figuras são feitas por src/figura_camada_b_alvo.py.
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e parâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy: contas com vetores
import pandas as pd  # pandas: tabelas
from scipy.signal import find_peaks  # detector de picos D1

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
LIMPO = RAIZ / "data" / "interim" / "limpo" / "3"  # arquivos de slugging limpos (Fase 2)
FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat_sem1h"  # janelas sem a primeira hora
L = 1800  # tamanho da janela em amostras (30 min a 1 Hz)

SUAVE_S = 60  # D1: média móvel de 60 s (proposta do plano)
FRAC_DIST = 0.5  # D1: distância mínima entre picos = metade do período do arquivo
FRAC_PROM = 0.3  # D1: proeminência mínima = 30% da amplitude típica
PASSO_AMPD = 30  # D2: o AMPD roda num sinal reamostrado a 1 ponto a cada 30 s (a matriz dele cresce com N²)
TOL = 0.15  # dois picos (D1 e D2) são "o mesmo" se distam menos de 15% do período


# -----------------------------------------------------------------------------
# BLOCO 2 — Funções de sinal
# -----------------------------------------------------------------------------
def preparar(s):  # sinal pronto para os detectores
    """Preenche buracos curtos por interpolação e devolve um vetor a 1 Hz."""  # documentação
    return s.interpolate(limit_area="inside").bfill().ffill().to_numpy(dtype=float)  # sem NaN


def suavizar(x, seg):  # média móvel centrada
    """Média móvel de 'seg' segundos (centrada)."""  # documentação
    return pd.Series(x).rolling(seg, center=True, min_periods=1).mean().to_numpy()  # sinal suavizado


def periodo_autocorr(x):  # período independente dos picos (mesmo método do tira-teima)
    """Primeiro pico da autocorrelação (minutos), calculada pela FFT."""  # documentação
    y = x - np.polyval(np.polyfit(np.arange(len(x)), x, 1), np.arange(len(x)))  # tira a tendência linear
    n = 2 ** int(np.ceil(np.log2(2 * len(y))))  # tamanho com folga para não dar volta
    f = np.fft.rfft(y, n)  # transformada
    ac = np.fft.irfft(f * np.conj(f))[: len(y)]  # autocorrelação (Wiener-Khinchin)
    ac = ac / ac[0]  # normaliza: 1 no lag zero
    ac = ac[: min(len(ac), 3 * 3600)]  # só até 3 h de atraso
    pk, _ = find_peaks(ac, distance=5 * 60, height=0.1)  # picos da autocorrelação
    return pk[0] / 60 if len(pk) else np.nan  # primeiro pico, em minutos


def amplitude(xs):  # amplitude típica do sinal suavizado
    """Diferença entre os percentis 95 e 5 (robusta a pontas)."""  # documentação
    return np.percentile(xs, 95) - np.percentile(xs, 5)  # amplitude típica


def d1_picos(x, periodo_min, seg=SUAVE_S, fdist=FRAC_DIST, fprom=FRAC_PROM):  # detector D1
    """Picos pelo find_peaks no sinal suavizado; devolve índices (amostras) e o sinal suavizado."""  # documentação
    xs = suavizar(x, seg)  # suaviza
    dist = max(int(fdist * periodo_min * 60), 60)  # distância mínima em amostras (no mínimo 1 min)
    pk, _ = find_peaks(xs, distance=dist, prominence=fprom * amplitude(xs))  # picos
    return pk, xs  # índices e sinal suavizado


def d2_ampd(x):  # detector D2 (AMPD, Scholkmann et al., 2012)
    """AMPD no sinal reamostrado a cada PASSO_AMPD s; devolve índices em amostras de 1 Hz."""  # documentação
    xr = suavizar(x, PASSO_AMPD)[::PASSO_AMPD]  # reamostra (média de 30 s, 1 ponto a cada 30 s)
    t = np.arange(len(xr))  # tempo reamostrado
    y = xr - np.polyval(np.polyfit(t, xr, 1), t)  # o AMPD pede o sinal sem tendência linear
    n = len(y)  # número de pontos
    escalas = n // 2 - 1  # escalas possíveis (k = 1 ... n/2 - 1)
    m = np.ones((escalas, n), dtype=bool)  # matriz: True = "não é máximo local nesta escala"
    for k in range(1, escalas + 1):  # para cada escala k
        meio = y[k:n - k]  # pontos que têm vizinho k à esquerda e à direita
        m[k - 1, k:n - k] = ~((meio > y[: n - 2 * k]) & (meio > y[2 * k:]))  # False onde é máximo nessa escala
    gama = m.sum(axis=1)  # quantos "não máximos" em cada escala
    lam = int(np.argmin(gama)) + 1  # escala com mais máximos: a escala natural do sinal
    pk = np.where(~m[:lam].any(axis=0))[0]  # picos = máximos em TODAS as escalas até lam
    return pk * PASSO_AMPD + PASSO_AMPD // 2, lam * PASSO_AMPD / 60  # índices a 1 Hz e escala em minutos


def concordancia(a, b, tol_amostras):  # quantos picos dos dois detectores batem
    """Pareia picos de a e b que distam menos que tol; devolve o número de pares."""  # documentação
    usados, pares = set(), 0  # picos de b já pareados e contador
    for p in a:  # cada pico de a
        d = np.abs(b - p)  # distância a todos os picos de b
        livres = [i for i in np.argsort(d) if i not in usados and d[i] <= tol_amostras]  # candidatos livres dentro da tolerância
        if livres:  # achou par
            usados.add(livres[0]); pares += 1  # marca e conta
    return pares  # número de pares


def confirmacao(pk, xs, prom):  # quando cada pico pode ser reconhecido sem olhar o futuro
    """Índice em que a pressão suavizada cai 'prom' abaixo do pico (momento em que o pico fica confirmado)."""  # documentação
    conf = []  # instante de confirmação de cada pico
    for p in pk:  # cada pico
        abaixo = np.where(xs[p:] <= xs[p] - prom)[0]  # amostras depois do pico já 'prom' abaixo dele
        conf.append(p + abaixo[0] if len(abaixo) else len(xs))  # primeira delas (ou nunca, se o arquivo acaba antes)
    return np.array(conf)  # vetor de instantes


# -----------------------------------------------------------------------------
# BLOCO 3 — Detectar os picos em cada arquivo e conferir
# -----------------------------------------------------------------------------
janelas = pd.concat([pd.read_parquet(FEAT / f"features_{n}.parquet").assign(conjunto=n)  # janelas sem a 1ª hora
                     for n in ["train", "val", "test"]], ignore_index=True)  # os três conjuntos
janelas = janelas[janelas["y"] == 1]  # só slugging (a camada B só existe durante o slugging)
conj_arq = janelas.groupby("arquivo")["conjunto"].first()  # conjunto de cada arquivo

picos, conf_arq, sinais = [], [], {}  # tabela de picos, conferência por arquivo, sinais guardados
for f in sorted(LIMPO.glob("*.parquet")):  # cada arquivo de slugging
    bruto = pd.read_parquet(f, columns=["P-TPT", "origem"])  # P-TPT e origem
    x = preparar(bruto["P-TPT"])  # sinal sem buracos
    per_ac = periodo_autocorr(x)  # período pela autocorrelação
    pk2, escala = d2_ampd(x)  # D2 (não depende do período)
    fonte = "autocorrelação"  # de onde veio o período usado na distância mínima do D1
    if np.isnan(per_ac):  # autocorrelação sem pico claro (ciclo irregular)
        per_ac = np.median(np.diff(pk2)) / 60 if len(pk2) > 1 else 60.0  # usa o período do D2 (ou 60 min, se nem ele tiver)
        fonte = "D2 (autocorrelação sem pico)"  # registra a troca
    pk1, xs = d1_picos(x, per_ac)  # D1
    prom = FRAC_PROM * amplitude(xs)  # proeminência usada (para confirmar os picos)
    conf = confirmacao(pk1, xs, prom)  # instante de confirmação de cada pico de D1
    tol_amostras = TOL * per_ac * 60  # tolerância de pareamento em amostras (15% do período)
    consenso = np.array([len(pk2) > 0 and np.min(np.abs(pk2 - p)) <= tol_amostras for p in pk1], dtype=bool)  # True = o D2 também acha este pico (consenso, decisão 15 do Caio)
    sinais[f.name] = (x, xs, pk1, pk2, conf, consenso)  # guarda para o alvo
    pares = concordancia(pk1, pk2, TOL * per_ac * 60)  # picos em comum
    conf_arq.append({"arquivo": f.name, "poco": f.name.split("_")[0],  # identificação
                     "origem": bruto["origem"].iloc[0], "conjunto": conj_arq.get(f.name, "fora"),  # origem e conjunto
                     "horas": len(x) / 3600, "nan_ptpt": bruto["P-TPT"].isna().mean(),  # duração e buracos
                     "periodo_autocorr_min": per_ac, "fonte_periodo": fonte,  # período usado e de onde veio
                     "periodo_D1_min": np.median(np.diff(pk1)) / 60 if len(pk1) > 1 else np.nan,  # período pelos picos D1
                     "periodo_D2_min": np.median(np.diff(pk2)) / 60 if len(pk2) > 1 else np.nan,  # período pelos picos D2
                     "escala_AMPD_min": escala,  # escala natural achada pelo AMPD
                     "n_D1": len(pk1), "n_D2": len(pk2), "pares": pares,  # contagens
                     "concordancia": 2 * pares / (len(pk1) + len(pk2)) if len(pk1) + len(pk2) else np.nan,  # 1 = mesmos picos
                     "cv_periodo_D1": np.std(np.diff(pk1)) / np.mean(np.diff(pk1)) if len(pk1) > 2 else np.nan,  # regularidade do ciclo
                     "atraso_confirmacao_min": np.median(conf - pk1) / 60 if len(pk1) else np.nan})  # quanto tempo depois do pico ele fica confirmado
    for p, c, ok in zip(pk1, conf, consenso):  # registra cada pico
        picos.append({"arquivo": f.name, "indice": int(p), "minuto": p / 60, "confirmado_em": int(c), "pressao": xs[p],  # um pico
                      "consenso_D1_D2": bool(ok)})  # se o D2 confirma este pico
    print(f"{f.name}: autocorr {per_ac:.1f} min | D1 {len(pk1)} picos | D2 {len(pk2)} | pares {pares}", flush=True)  # andamento

conf_arq = pd.DataFrame(conf_arq)  # tabela de conferência
conf_arq.round(4).to_csv(RAIZ / "results" / "camada_b_picos_por_arquivo.csv", index=False)  # salva
pd.DataFrame(picos).round(3).to_csv(RAIZ / "results" / "camada_b_picos.csv", index=False)  # salva


# -----------------------------------------------------------------------------
# BLOCO 4 — O alvo de cada janela (e o que o passo 2 pode usar sem olhar o futuro)
# -----------------------------------------------------------------------------
linhas = []  # uma linha por janela
for arq, g in janelas.groupby("arquivo"):  # cada arquivo
    x, xs, pk, pk2, conf, consenso = sinais[arq]  # picos, confirmações e consenso do arquivo
    fim = g["start_idx"].to_numpy() + L  # amostra logo depois do fim de cada janela
    prox = np.searchsorted(pk, fim)  # posição do primeiro pico em ou depois do fim
    alvo = np.where(prox < len(pk), (pk[np.minimum(prox, len(pk) - 1)] - fim) / 60, np.nan)  # minutos até o próximo pico (NaN se o arquivo acaba antes)
    alvo_consenso = np.where(prox < len(pk), consenso[np.minimum(prox, len(pk) - 1)], False)  # o próximo pico é confirmado pelos dois detectores?
    ult, per, desde = [], [], []  # último pico confirmado, último período e minutos desde ele
    for e in fim:  # cada janela
        ok = pk[conf <= e]  # picos já confirmados no fim da janela (sem futuro)
        ult.append(ok[-1] if len(ok) else np.nan)  # último pico confirmado
        per.append((ok[-1] - ok[-2]) / 60 if len(ok) > 1 else np.nan)  # último período confirmado (min)
        desde.append((e - ok[-1]) / 60 if len(ok) else np.nan)  # minutos desde o último pico confirmado
    desde, per = np.array(desde), np.array(per)  # vetores
    resto = np.where(per > 0, (per - np.mod(desde, per)), np.nan)  # regra simples: quanto falta para "último pico + k períodos" passar do fim
    linhas.append(pd.DataFrame({"arquivo": arq, "start_idx": g["start_idx"].to_numpy(),  # identificação
                                "alvo_min_ate_proximo_pico": alvo,  # o ALVO
                                "min_desde_ultimo_pico_confirmado": desde,  # entrada da B2
                                "ultimo_periodo_confirmado_min": per,  # entrada da B2
                                "regra_simples_min": resto,  # previsão da regra periódica simples (ingênuo sazonal)
                                "proximo_pico_consenso": alvo_consenso}))  # filtro da decisão 15 (opção d): True = janela entra na análise principal
alvo = pd.concat(linhas, ignore_index=True)  # junta
alvo = alvo.merge(janelas.drop(columns=["y", "classe"]), on=["arquivo", "start_idx"])  # junta com as features e o conjunto
alvo.to_parquet(RAIZ / "data" / "processed" / "camada_b_alvo_sem1h.parquet", index=False)  # salva
com = alvo["alvo_min_ate_proximo_pico"].notna()  # janelas com alvo
print("janelas com alvo, todas (opção a):", alvo[com].groupby(["origem", "conjunto"]).size().to_dict())  # checagem
print("janelas com alvo e consenso (opção d):", alvo[com & alvo["proximo_pico_consenso"]].groupby(["origem", "conjunto"]).size().to_dict())  # análise principal
print(f"janelas: {len(alvo)} | com alvo: {alvo['alvo_min_ate_proximo_pico'].notna().sum()} | "  # resumo do alvo
      f"com regra simples: {alvo['regra_simples_min'].notna().sum()}")  # quantas têm o que a regra precisa


# -----------------------------------------------------------------------------
# BLOCO 5 — Sensibilidade do D1 aos parâmetros (para a decisão do Caio)
# -----------------------------------------------------------------------------
grade = []  # resultados da grade
for seg in [30, 60, 120]:  # suavização (s)
    for fd in [0.3, 0.5, 0.7]:  # distância mínima (fração do período)
        for fp in [0.1, 0.2, 0.3, 0.4, 0.5]:  # proeminência (fração da amplitude)
            for _, r in conf_arq.iterrows():  # cada arquivo
                x, _, pk_ref, pk2, _, _ = sinais[r["arquivo"]]  # sinal, picos de referência (proposta) e do AMPD
                pk, _ = d1_picos(x, r["periodo_autocorr_min"], seg, fd, fp)  # D1 com estes parâmetros
                tol = TOL * r["periodo_autocorr_min"] * 60  # tolerância de pareamento
                grade.append({"suave_s": seg, "frac_dist": fd, "frac_prom": fp, "arquivo": r["arquivo"], "origem": r["origem"],  # identificação
                              "n_picos": len(pk),  # quantos picos
                              "periodo_min": np.median(np.diff(pk)) / 60 if len(pk) > 1 else np.nan,  # período pelos picos
                              "erro_rel_periodo": abs(np.median(np.diff(pk)) / 60 - r["periodo_autocorr_min"]) / r["periodo_autocorr_min"] if len(pk) > 1 else np.nan,  # distância ao período da autocorrelação
                              "concordancia_AMPD": 2 * concordancia(pk, pk2, tol) / (len(pk) + len(pk2)) if len(pk) + len(pk2) else np.nan})  # concordância com o D2
    print(f"sensibilidade: suavização {seg} s pronta", flush=True)  # andamento
pd.DataFrame(grade).round(4).to_csv(RAIZ / "results" / "camada_b_sensibilidade.csv", index=False)  # salva


# -----------------------------------------------------------------------------
# BLOCO 6 — Resumo no terminal
# -----------------------------------------------------------------------------
conf_arq["erro_rel_D1"] = (conf_arq["periodo_D1_min"] - conf_arq["periodo_autocorr_min"]).abs() / conf_arq["periodo_autocorr_min"]  # D1 × autocorrelação
print(conf_arq.groupby(conf_arq["poco"].where(conf_arq["origem"] == "REAL", "SIMULADO"))[  # resumo por grupo
    ["periodo_autocorr_min", "periodo_D1_min", "periodo_D2_min", "n_D1", "concordancia", "cv_periodo_D1", "erro_rel_D1", "atraso_confirmacao_min"]
].median().round(3).to_string())  # medianas
print("arquivos com D1 e autocorrelação a mais de 15%:", (conf_arq["erro_rel_D1"] > 0.15).sum())  # problemas
print(alvo.groupby("origem")["alvo_min_ate_proximo_pico"].describe().round(1).to_string())  # o alvo
