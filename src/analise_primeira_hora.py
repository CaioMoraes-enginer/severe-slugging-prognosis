# =============================================================================
# analise_primeira_hora.py — O que acontece na primeira hora "Desconhecida"?
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Em todo arquivo real do 3W, os primeiros 60 min têm rótulo "Desconhecido"
# (Vargas et al., 2026, p. 5). Aqui olhamos, sem supor nada, se as janelas dessa
# hora se parecem com o resto do arquivo:
#   (a) oscilação (desvio da P-TPT) ao longo do arquivo, normalizada pela mediana
#       do próprio arquivo depois da primeira hora (1 = igual ao resto do arquivo);
#   (b) a probabilidade de slugging dada pelo modelo de 12 features no teste 1,
#       ao longo do único arquivo de slugging do WELL-00001.
# Saídas: results/primeira_hora_oscilacao.csv
#         results/reports/figs/rotulo_primeira_hora_desconhecida.png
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

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # features oficiais (ainda com a primeira hora)
PROBS_T1 = RAIZ / "testes" / "teste1_poco_novo_well00001" / "probabilidades.csv"  # probabilidades do teste 1 (antes do filtro)
SAIDA_CSV = RAIZ / "results" / "primeira_hora_oscilacao.csv"  # tabela
SAIDA_FIG = RAIZ / "results" / "reports" / "figs" / "rotulo_primeira_hora_desconhecida.png"  # figura


# -----------------------------------------------------------------------------
# BLOCO 2 — Oscilação relativa ao longo do arquivo
# -----------------------------------------------------------------------------
d = pd.concat([pd.read_parquet(FEAT / f"features_{n}.parquet") for n in ["train", "val", "test"]])  # todas as janelas
r = d[d["origem"] == "REAL"].copy()  # só reais (os simulados não têm hora desconhecida)
r["grupo"] = r["poco"] + " " + r["y"].map({0: "normal", 1: "slugging"})  # grupo: poço e classe
r["minuto"] = r["start_idx"] // 60  # minuto em que a janela começa
ref = r[r["start_idx"] >= 3600].groupby("arquivo")["desvio__P-TPT"].median()  # oscilação típica de cada arquivo depois da 1ª hora
r["desvio_relativo"] = r["desvio__P-TPT"] / r["arquivo"].map(ref)  # 1 = igual ao resto do arquivo
r["faixa"] = pd.cut(r["minuto"], bins=[-1, 29, 59, 119, 179, 10_000],  # faixas de tempo dentro do arquivo
                    labels=["0 a 29 min", "30 a 59 min", "60 a 119 min", "120 a 179 min", "180 min em diante"])  # rótulos
tab = r.groupby(["grupo", "faixa"], observed=True)["desvio_relativo"].median().unstack().round(2)  # mediana por grupo e faixa
tab.to_csv(SAIDA_CSV)  # salva
print(tab.to_string())  # mostra


# -----------------------------------------------------------------------------
# BLOCO 3 — Figura
# -----------------------------------------------------------------------------
cores = {"WELL-00001 normal": "#2a9d8f", "WELL-00014 slugging": "#e76f51", "WELL-00001 slugging": "#9b2226"}  # cores
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5))  # dois painéis
for g, cor in cores.items():  # cada grupo
    curva = r[r["grupo"] == g].groupby("minuto")["desvio_relativo"].median()  # mediana por minuto de início
    a1.plot(curva.index, curva.values, color=cor, label=g, lw=1.2)  # curva
a1.axvspan(0, 60, color="#adb5bd", alpha=.35, label="janela começa na 1ª hora (Desconhecido)")  # trecho sem rótulo
a1.axhline(1, color="k", lw=.8, ls="--")  # igual ao resto do arquivo
a1.set_xlim(0, 330); a1.set_yscale("log")  # eixos
a1.set_xlabel("minuto em que a janela de 30 min começa"); a1.set_ylabel("desvio da P-TPT ÷ típico do arquivo (log)")  # rótulos
a1.set_title("(a) Oscilação ao longo do arquivo (mediana entre arquivos)", fontsize=10); a1.legend(fontsize=8)  # título
if PROBS_T1.exists():  # probabilidades do teste 1
    p = pd.read_csv(PROBS_T1)  # lê
    s = p[p["y"] == 1].sort_values("start_idx")  # só o arquivo de slugging do WELL-00001
    a2.plot(s["start_idx"] / 60, s["12 features (oscilação)"], color="#2a9d8f", label="12 features")  # probabilidade (12)
    a2.plot(s["start_idx"] / 60, s["30 features"], color="#e76f51", label="30 features")  # probabilidade (30)
    a2.axvspan(0, 60, color="#adb5bd", alpha=.35, label="1ª hora (Desconhecido)")  # trecho sem rótulo
    a2.axhline(.5, color="k", lw=.8, ls="--")  # limiar
    a2.set_xlabel("minuto em que a janela começa"); a2.set_ylabel("probabilidade de slugging")  # rótulos
    a2.set_title("(b) Teste 1: o arquivo de slugging do WELL-00001 (poço novo)", fontsize=10); a2.legend(fontsize=8)  # título
fig.suptitle("A primeira hora de todo arquivo real do 3W tem rótulo Desconhecido (Vargas et al., 2026, p. 5)", weight="bold")  # título geral
fig.tight_layout(); fig.savefig(SAIDA_FIG, dpi=180, bbox_inches="tight")  # salva
print("figura salva em", SAIDA_FIG)  # avisa
