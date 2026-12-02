# =============================================================================
# analise_periodo_ciclos.py — Tira-teima do período do slugging (41 min × 80 a 86 min)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# O problema: na Fase 1, o período dominante do slugging foi medido em cerca de
# 41 min (FFT); no marco (30/11/2026), a detecção de picos achou 80 a 86 min no
# WELL-00014. Os dois não podem estar certos.
#
# Suspeita a testar (sem supor a resposta): a função da Fase 1
# (src/gerar_relatorio.py, dominant_period_s) só procura períodos entre 1 e 60 min
# (pmax_s = 3600 s). Se o ciclo verdadeiro for mais longo que 60 min, a FFT
# nunca o encontra e acaba pegando uma harmônica (metade do período, por exemplo).
#
# A prova: medir o período de cada arquivo de slugging (P-TPT) com QUATRO métodos
# independentes e comparar:
#   1. FFT na faixa da Fase 1 (1 a 60 min)          -> reproduz o número antigo
#   2. FFT na faixa larga (1 a 180 min)             -> não corta ciclos longos
#   3. Autocorrelação: primeiro pico (até 180 min)  -> método independente da FFT
#   4. Picos no tempo: mediana da distância entre picos consecutivos
# Se 2, 3 e 4 concordam entre si e 1 dá cerca da metade, a suspeita se confirma.
#
# Saídas: results/periodo_ciclos_por_arquivo.csv
#         results/reports/figs/ritmo_tira_teima_periodo.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy
import pandas as pd  # pandas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
from scipy.signal import find_peaks  # detector de picos

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
BRUTO3 = RAIZ / "data" / "raw" / "3W" / "dataset" / "3"  # slugging bruto (como a Fase 1 leu)
SAIDA_CSV = RAIZ / "results" / "periodo_ciclos_por_arquivo.csv"  # tabela por arquivo
SAIDA_FIG = RAIZ / "results" / "reports" / "figs" / "ritmo_tira_teima_periodo.png"  # figura


# -----------------------------------------------------------------------------
# BLOCO 2 — Os quatro métodos
# -----------------------------------------------------------------------------
def preparar(s):  # deixa o sinal pronto: sem buracos e sem tendência linear (igual à Fase 1)
    """Interpola buracos, tira a tendência linear e devolve um vetor (1 Hz)."""  # documentação
    x = s.interpolate(limit_area="inside").bfill().ffill().to_numpy(dtype=float)  # preenche buracos
    t = np.arange(len(x))  # tempo em segundos
    return x - np.polyval(np.polyfit(t, x, 1), t)  # remove a tendência linear (como dominant_period_s)


def periodo_fft(x, pmin_s, pmax_s):  # método 1 e 2
    """Período (min) do maior pico do espectro dentro da faixa [pmin, pmax]."""  # documentação
    f = np.fft.rfftfreq(len(x), d=1.0)  # frequências (Hz)
    p = np.abs(np.fft.rfft(x)) ** 2  # potência
    faixa = (f >= 1 / pmax_s) & (f <= 1 / pmin_s)  # só a faixa pedida
    if not faixa.any():  # sinal curto demais para a faixa
        return np.nan  # sem resposta
    return 1 / f[faixa][np.argmax(p[faixa])] / 60  # período do pico, em minutos


def periodo_autocorr(x, max_min=180):  # método 3
    """Período (min) = primeiro pico da autocorrelação depois do lag zero."""  # documentação
    n = len(x)  # tamanho
    m = min(max_min * 60, n // 2)  # maior lag examinado
    xx = x - x.mean()  # centraliza
    F = np.fft.rfft(xx, n=2 * n)  # transformada com zeros extras (evita que o fim "dê a volta" no começo)
    ac = np.fft.irfft(F * np.conj(F))[:m]  # autocorrelação pelo teorema de Wiener-Khinchin (mesmo resultado, bem mais rápido)
    ac = ac / ac[0]  # normaliza (lag 0 = 1)
    pk, _ = find_peaks(ac, distance=5 * 60, height=0.1)  # picos da autocorrelação, com pelo menos 0,1 de correlação
    return pk[0] / 60 if len(pk) else np.nan  # primeiro pico, em minutos


def periodo_picos(x):  # método 4
    """Período (min) = mediana da distância entre picos consecutivos do sinal suavizado."""  # documentação
    suave = pd.Series(x).rolling(60, center=True, min_periods=1).mean().to_numpy()  # média móvel de 1 min
    amp = np.percentile(suave, 95) - np.percentile(suave, 5)  # amplitude típica
    pk, _ = find_peaks(suave, distance=10 * 60, prominence=0.3 * amp)  # picos com pelo menos 10 min entre si
    return (np.median(np.diff(pk)) / 60, len(pk)) if len(pk) > 1 else (np.nan, len(pk))  # mediana e quantos picos


# -----------------------------------------------------------------------------
# BLOCO 3 — Medir cada arquivo de slugging
# -----------------------------------------------------------------------------
linhas = []  # uma linha por arquivo
for f in sorted(BRUTO3.glob("*.parquet")):  # todos os arquivos da classe 3
    s = pd.read_parquet(f, columns=["P-TPT"])["P-TPT"]  # pressão no TPT
    if s.notna().mean() < 0.5 or len(s) < 3 * 3600:  # pula arquivos com P-TPT ruim ou curtos (< 3 h)
        continue  # próximo
    x = preparar(s)  # sinal pronto
    per_pk, n_pk = periodo_picos(x)  # método 4
    linhas.append({"arquivo": f.name, "grupo": f.name.split("_")[0].replace("SIMULATED", "SIMULADO"),  # identificação
                   "horas": len(x) / 3600,  # duração
                   "fft_1a60min": periodo_fft(x, 60, 3600),  # método 1 (Fase 1)
                   "fft_1a180min": periodo_fft(x, 60, 10800),  # método 2 (faixa larga)
                   "autocorr": periodo_autocorr(x),  # método 3
                   "picos": per_pk, "n_picos": n_pk})  # método 4
tab = pd.DataFrame(linhas)  # tabela
tab["razao_fft_estreita_sobre_picos"] = tab["fft_1a60min"] / tab["picos"]  # perto de 0,5 = harmônica (metade)
tab.round(2).to_csv(SAIDA_CSV, index=False)  # salva
resumo = tab.groupby("grupo")[["fft_1a60min", "fft_1a180min", "autocorr", "picos", "razao_fft_estreita_sobre_picos"]].median().round(1)  # medianas
resumo["arquivos"] = tab.groupby("grupo").size()  # quantos arquivos
print(resumo.to_string())  # mostra
concord = (abs(tab["fft_1a180min"] - tab["picos"]) / tab["picos"] < 0.15)  # FFT larga e picos concordam (até 15%)
print(f"FFT larga e picos concordam (±15%) em {concord.mean():.0%} dos arquivos")  # conferência
print(f"FFT da Fase 1 abaixo de 60 min por construção; arquivos com período por picos > 60 min: "  # mostra quantos ciclos passam de 60 min (o teto da FFT da Fase 1)
      f"{(tab['picos'] > 60).groupby(tab['grupo']).mean().round(2).to_dict()}")  # quantos ciclos são longos


# -----------------------------------------------------------------------------
# BLOCO 4 — Figura do tira-teima
# -----------------------------------------------------------------------------
cores = {"WELL-00014": "#e76f51", "WELL-00001": "#9b2226", "SIMULADO": "#2a9d8f"}  # cor por grupo
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5.5))  # dois painéis
for g, parte in tab.groupby("grupo"):  # um grupo por vez
    a1.scatter(parte["picos"], parte["fft_1a60min"], color=cores.get(g, "k"), marker="o", alpha=.7, label=f"{g}: FFT da Fase 1 (1 a 60 min)")  # método 1 × 4
    a1.scatter(parte["picos"], parte["fft_1a180min"], color=cores.get(g, "k"), marker="x", alpha=.9, label=f"{g}: FFT faixa larga (1 a 180 min)")  # método 2 × 4
lim = [20, 130]  # faixa dos eixos
a1.plot(lim, lim, "k--", lw=1, label="igual ao período por picos")  # diagonal
a1.plot(lim, [v / 2 for v in lim], ":", color="gray", lw=1, label="metade do período (harmônica)")  # metade
a1.axhline(60, color="gray", lw=.8)  # teto da faixa da Fase 1
a1.text(22, 61.5, "teto da faixa da Fase 1 (60 min)", fontsize=8, color="gray")  # anotação
a1.set_xlim(lim); a1.set_ylim(lim)  # eixos
a1.set_xlabel("período pelos picos no tempo (min)"); a1.set_ylabel("período pela FFT (min)")  # rótulos
a1.set_title("(a) A FFT da Fase 1 não enxerga ciclos > 60 min e pega a harmônica", fontsize=10)  # título
a1.legend(fontsize=7, loc="upper left")  # legenda
metodos = ["fft_1a60min", "fft_1a180min", "autocorr", "picos"]  # os 4 métodos
nomes = ["FFT 1 a 60 min\n(Fase 1)", "FFT 1 a 180 min", "autocorrelação", "picos no tempo"]  # rótulos
x = np.arange(4)  # posições
for i, (g, cor) in enumerate([("WELL-00014", "#e76f51"), ("SIMULADO", "#2a9d8f")]):  # dois grupos principais
    a2.bar(x + (i - .5) * .38, [resumo.loc[g, m] for m in metodos], .38, color=cor, label=g)  # medianas
a2.set_xticks(x); a2.set_xticklabels(nomes, fontsize=8)  # rótulos
a2.set_ylabel("período mediano (min)")  # eixo y
a2.set_title("(b) Período mediano por método", fontsize=10)  # título
a2.legend(fontsize=8)  # legenda
fig.suptitle("Tira-teima do período do severe slugging (P-TPT): 41 min × 80 a 86 min", weight="bold")  # título geral
fig.tight_layout(); SAIDA_FIG.parent.mkdir(parents=True, exist_ok=True)  # margens e pasta
fig.savefig(SAIDA_FIG, dpi=180, bbox_inches="tight")  # salva
print("figura salva em", SAIDA_FIG)  # avisa
