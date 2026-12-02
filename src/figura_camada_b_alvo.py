# =============================================================================
# figura_camada_b_alvo.py — Figuras de conferência do alvo da camada B (passo 1)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Lê o que src/camada_b_alvo.py salvou e desenha quatro figuras, uma ideia cada:
#   1) camada_b_picos_sobre_sinal.png      os picos dos dois detectores sobre a P-TPT
#   2) camada_b_alvo_dente_de_serra.png    o alvo (minutos até o próximo pico) ao longo de um arquivo
#   3) camada_b_conferencia_detectores.png período por picos × autocorrelação, concordância
#                                          D1 × D2 e sensibilidade aos parâmetros
#   4) camada_b_distribuicao_alvo.png      o alvo no real e no simulado, e os arquivos irregulares
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e leitura
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy
import pandas as pd  # pandas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
import matplotlib.ticker  # marcas dos eixos em escala log
import importlib.util  # para reaproveitar as funções do script do alvo sem rodá-lo inteiro

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
FIGS = RAIZ / "results" / "reports" / "figs"  # pasta das figuras
LIMPO = RAIZ / "data" / "interim" / "limpo" / "3"  # arquivos de slugging limpos
C_REAL, C_SIM = "#e76f51", "#457b9d"  # cores fixas: real e simulado
C_D1, C_D2 = "#d62828", "#000000"  # cores dos detectores

conf = pd.read_csv(RAIZ / "results" / "camada_b_picos_por_arquivo.csv")  # conferência por arquivo
picos = pd.read_csv(RAIZ / "results" / "camada_b_picos.csv")  # picos do D1
grade = pd.read_csv(RAIZ / "results" / "camada_b_sensibilidade.csv")  # sensibilidade
alvo = pd.read_parquet(RAIZ / "data" / "processed" / "camada_b_alvo_sem1h.parquet")  # alvo por janela

fonte = (RAIZ / "src" / "camada_b_alvo.py").read_text(encoding="utf-8")  # código do script do alvo
funcoes = fonte.split("# BLOCO 3")[0]  # só os blocos 1 e 2 (parâmetros e funções), sem rodar a detecção toda
ns = {"__file__": str(RAIZ / "src" / "camada_b_alvo.py")}  # espaço de nomes com o caminho certo
exec(compile(funcoes, "camada_b_alvo.py", "exec"), ns)  # carrega preparar, suavizar, d1_picos, d2_ampd...


def sinal(arq):  # refaz o sinal e os picos de um arquivo (iguais aos salvos)
    """Devolve tempo (min), sinal, sinal suavizado, picos D1 e picos D2 de um arquivo."""  # documentação
    x = ns["preparar"](pd.read_parquet(LIMPO / arq, columns=["P-TPT"])["P-TPT"])  # sinal sem buracos
    per = conf.set_index("arquivo").loc[arq, "periodo_autocorr_min"]  # período usado
    pk1, xs = ns["d1_picos"](x, per)  # D1
    pk2, _ = ns["d2_ampd"](x)  # D2
    return np.arange(len(x)) / 60, x / 1e6, xs / 1e6, pk1, pk2  # pressão em MPa


# -----------------------------------------------------------------------------
# BLOCO 2 — Figura 1: os picos sobre o sinal
# -----------------------------------------------------------------------------
exemplos = [  # quatro arquivos que mostram os casos típicos
    ("WELL-00014_20170925050042.parquet", "WELL-00014 (ciclo regular, ~85 min)"),  # real regular
    (conf[conf.poco == "WELL-00001"].arquivo.iloc[0], "WELL-00001 (poço novo, ciclo menos regular)"),  # real do poço novo
    ("SIMULATED_00001.parquet", "Simulado regular (~42 min)"),  # simulado regular
    ("SIMULATED_00008.parquet", "Simulado irregular (detectores discordam)"),  # simulado problemático
]  # fim da lista
fig, eixos = plt.subplots(4, 1, figsize=(17, 13))  # um painel por arquivo (mais largo para a legenda do lado)
for ax, (arq, titulo) in zip(eixos, exemplos):  # cada exemplo
    t, x, xs, pk1, pk2 = sinal(arq)  # sinal e picos
    lim = min(len(t), 10 * 3600)  # mostra no máximo 10 h, para enxergar os ciclos
    ax.plot(t[:lim], x[:lim], color="#adb5bd", lw=.6, label="P-TPT (1 Hz)")  # sinal bruto
    ax.plot(t[:lim], xs[:lim], color="#264653", lw=1.2, label="suavizado (60 s)")  # suavizado
    a, b = pk1[pk1 < lim], pk2[pk2 < lim]  # picos dentro do trecho
    ax.plot(t[a], xs[a], "v", color=C_D1, ms=10, label=f"D1 find_peaks ({len(pk1)} picos no arquivo)")  # D1
    ax.plot(t[b], xs[np.minimum(b, len(xs) - 1)] + 0.02 * np.ptp(xs[:lim]), "x", color=C_D2, ms=9, mew=2,  # D2 um pouco acima
            label=f"D2 AMPD ({len(pk2)} picos)")  # rótulo do D2
    if arq.startswith("WELL"):  # arquivo real: a primeira hora é Desconhecida
        ax.axvspan(0, 60, color="#ced4da", alpha=.5, label="1ª hora Desconhecida (sem janelas)")  # marca a primeira hora
    r = conf.set_index("arquivo").loc[arq]  # números do arquivo
    ax.set_title(f"{titulo} · {arq.replace('.parquet', '')} · autocorrelação {r.periodo_autocorr_min:.0f} min, "  # título com os números
                 f"picos D1 {r.periodo_D1_min:.0f} min · concordância D1 × D2 = {r.concordancia:.2f}", fontsize=10, loc="left")  # continuação
    ax.set_ylabel("P-TPT (MPa)"); ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.005, 1), frameon=False)  # legenda fora do gráfico, para não cobrir os picos
eixos[-1].set_xlabel("tempo desde o início do arquivo (min)")  # eixo x
fig.suptitle("Camada B, passo 1: os picos da P-TPT (fim do acúmulo de líquido, logo antes do blowout) achados por dois detectores independentes",  # título
             weight="bold", fontsize=12, x=0.01, ha="left")  # alinhado
fig.tight_layout(); fig.savefig(FIGS / "camada_b_picos_sobre_sinal.png", dpi=170, bbox_inches="tight")  # salva
plt.close(fig); print("figura 1 salva")  # libera e avisa


# -----------------------------------------------------------------------------
# BLOCO 3 — Figura 2: o alvo em dente de serra
# -----------------------------------------------------------------------------
arq = "WELL-00014_20170925050042.parquet"  # arquivo de exemplo (real, regular)
t, x, xs, pk1, _ = sinal(arq)  # sinal e picos
g = alvo[alvo.arquivo == arq].sort_values("start_idx")  # janelas deste arquivo
fim = (g["start_idx"] + 1800) / 60  # fim de cada janela (min)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(15, 8), sharex=True)  # sinal em cima, alvo embaixo
a1.plot(t, xs, color="#264653", lw=1.2)  # sinal suavizado
a1.plot(t[pk1], xs[pk1], "v", color=C_D1, ms=11)  # picos
for p in pk1:  # linhas verticais nos picos
    a1.axvline(t[p], color=C_D1, lw=.8, ls=":"); a2.axvline(t[p], color=C_D1, lw=.8, ls=":")  # mesmas linhas nos dois painéis
ex = g.iloc[len(g) // 3]  # uma janela de exemplo
e0, e1 = ex.start_idx / 60, ex.start_idx / 60 + 30  # início e fim dela
a1.axvspan(e0, e1, color="#2a9d8f", alpha=.25)  # a janela
a1.annotate(f"uma janela de 30 min\nalvo = {ex.alvo_min_ate_proximo_pico:.0f} min até o próximo pico", xy=(e1, xs[int(e1 * 60)]),  # explica o alvo
            xytext=(e1 + 60, xs.min() + 0.15 * np.ptp(xs)), fontsize=9.5, arrowprops=dict(arrowstyle="->"))  # posição
a1.axvspan(0, 60, color="#ced4da", alpha=.5)  # primeira hora
a1.set_ylabel("P-TPT suavizada (MPa)")  # eixo
a1.set_title("(a) A pressão e os picos; a faixa verde é uma janela, e o alvo dela é o tempo do fim dela até o próximo pico", fontsize=10, loc="left")  # título
a2.plot(fim, g["alvo_min_ate_proximo_pico"], color="#2a9d8f", lw=2, label="ALVO: minutos até o próximo pico (calculado com o arquivo inteiro)")  # alvo
a2.plot(fim, g["regra_simples_min"], color="#6c757d", lw=1.5, ls="--",  # regra simples
        label="regra periódica simples: último pico confirmado + último período (só usa o passado)")  # rótulo
a2.set_xlabel("fim da janela (min desde o início do arquivo)"); a2.set_ylabel("minutos até o próximo pico")  # eixos
a2.legend(fontsize=9, loc="upper right")  # legenda
a2.set_title("(b) O alvo cai em linha reta até zero a cada pico e salta de novo: um dente de serra com a altura do período. "  # título
             "Antes do 2º pico confirmado, a regra simples não tem período para usar.", fontsize=10, loc="left")  # continuação
fig.suptitle(f"Camada B: o alvo de cada janela ({arq.replace('.parquet', '')})", weight="bold", x=0.01, ha="left")  # título geral
fig.tight_layout(); fig.savefig(FIGS / "camada_b_alvo_dente_de_serra.png", dpi=170, bbox_inches="tight")  # salva
plt.close(fig); print("figura 2 salva")  # libera e avisa


# -----------------------------------------------------------------------------
# BLOCO 4 — Figura 3: os detectores se conferem? e os parâmetros importam?
# -----------------------------------------------------------------------------
fig, (a, b, c) = plt.subplots(1, 3, figsize=(18, 5.6))  # três painéis
real = conf.origem == "REAL"  # máscara do real
for m, cor, rot in [(real, C_REAL, "real"), (~real, C_SIM, "simulado")]:  # real e simulado
    a.scatter(conf[m].periodo_autocorr_min, conf[m].periodo_D1_min, color=cor, alpha=.75, label=f"{rot} ({m.sum()} arquivos)")  # um ponto por arquivo
v = np.array([20, 460])  # faixa do eixo
a.plot(v, v, "k-", lw=1); a.fill_between(v, v * .85, v * 1.15, color="gray", alpha=.15, label="± 15%")  # diagonal e faixa de tolerância
a.set_xscale("log"); a.set_yscale("log")  # escala log (períodos de 15 a 450 min)
marcas = [15, 30, 60, 120, 240, 480]  # marcas legíveis em minutos
for eixo in (a.xaxis, a.yaxis):  # nos dois eixos
    eixo.set_major_locator(matplotlib.ticker.FixedLocator(marcas)); eixo.set_major_formatter(matplotlib.ticker.FixedFormatter([str(m) for m in marcas]))  # números inteiros
    eixo.set_minor_locator(matplotlib.ticker.NullLocator())  # sem marcas menores (eram elas que se sobrepunham)
a.set_xlabel("período pela autocorrelação (min)"); a.set_ylabel("período pelos picos D1 (min)")  # eixos
a.legend(fontsize=8.5)  # legenda
fora = (abs(conf.periodo_D1_min - conf.periodo_autocorr_min) / conf.periodo_autocorr_min > .15)  # arquivos fora da faixa
a.set_title(f"(a) Período: picos × autocorrelação\n{fora.sum()} de {len(conf)} arquivos fora de ± 15% "  # título
            f"({(fora & real).sum()} real)" if (fora & real).sum() == 1 else f"({(fora & real).sum()} reais)", fontsize=10, loc="left")  # continuação

caixas = np.linspace(0, 1, 21)  # caixas de 0,05
b.hist(conf[real].concordancia, bins=caixas, color=C_REAL, alpha=.75, label="real")  # concordância no real
b.hist(conf[~real].concordancia, bins=caixas, color=C_SIM, alpha=.6, label="simulado")  # concordância no simulado
b.set_xlabel("concordância D1 × D2 (1 = os mesmos picos)"); b.set_ylabel("arquivos")  # eixos
b.legend(fontsize=9)  # legenda
w14 = conf.poco == "WELL-00014"  # máscara do WELL-00014
b.set_title(f"(b) Os dois detectores acham os mesmos picos?\nmediana: WELL-00014 {conf[w14].concordancia.median():.2f}, "  # título
            f"simulado {conf[~real].concordancia.median():.2f}", fontsize=10, loc="left")  # continuação

ok = grade.assign(bom=grade.concordancia_AMPD >= 0.9).query("suave_s == 60")  # suavização de 60 s; "bom" = concordância ≥ 0,9
tab = ok.groupby(["frac_dist", "frac_prom"])["bom"].mean().unstack()  # fração de arquivos bons em cada combinação
im = c.imshow(tab.values, cmap="viridis", vmin=0.5, vmax=1, aspect="auto")  # mapa de calor
c.set_xticks(range(tab.shape[1])); c.set_xticklabels([f"{v:.0%}" for v in tab.columns])  # proeminência
c.set_yticks(range(tab.shape[0])); c.set_yticklabels([f"{v:.0%}" for v in tab.index])  # distância
for i in range(tab.shape[0]):  # escreve o valor em cada célula
    for j in range(tab.shape[1]):  # colunas
        c.text(j, i, f"{tab.values[i, j]:.0%}", ha="center", va="center", color="w" if tab.values[i, j] < .8 else "k", fontsize=10)  # valor
c.add_patch(plt.Rectangle((1.5, 0.5), 1, 1, fill=False, ec="#e63946", lw=3))  # destaca a proposta do plano (distância 50%, proeminência 30%)
c.set_xlabel("proeminência mínima (fração da amplitude)"); c.set_ylabel("distância mínima (fração do período)")  # eixos
fig.colorbar(im, ax=c, label="fração dos arquivos com concordância ≥ 0,9")  # barra de cor
c.set_title("(c) Sensibilidade do D1 (suavização de 60 s)\ncontorno vermelho = proposta do plano", fontsize=10, loc="left")  # título
fig.suptitle("Camada B, passo 1: conferência da detecção de picos por três caminhos (autocorrelação, AMPD e grade de parâmetros)",  # título geral
             weight="bold", fontsize=12, x=0.01, ha="left")  # alinhado
fig.tight_layout(); fig.savefig(FIGS / "camada_b_conferencia_detectores.png", dpi=170, bbox_inches="tight")  # salva
plt.close(fig); print("figura 3 salva")  # libera e avisa


# -----------------------------------------------------------------------------
# BLOCO 5 — Figura 4: o alvo no real e no simulado; arquivos irregulares
# -----------------------------------------------------------------------------
irreg = set(conf[(conf.concordancia < 0.8) | fora].arquivo)  # arquivos em que a detecção é duvidosa
fig, (a, b) = plt.subplots(1, 2, figsize=(16, 5.2))  # dois painéis
caixas = np.arange(0, 530, 5)  # caixas de 5 min
for m, cor, rot in [(alvo.origem == "REAL", C_REAL, "real"), (alvo.origem == "SIMULADO", C_SIM, "simulado")]:  # real e simulado
    v = alvo[m].alvo_min_ate_proximo_pico.dropna()  # alvo
    a.hist(v, bins=caixas, color=cor, alpha=.65, density=True, label=f"{rot}: {len(v)} janelas, mediana {v.median():.0f} min, máx. {v.max():.0f}")  # histograma
a.set_yscale("log"); a.set_xlabel("alvo: minutos até o próximo pico"); a.set_ylabel("densidade (escala log)")  # eixos
a.legend(fontsize=9)  # legenda
a.set_title("(a) O alvo: o real fica abaixo de ~100 min; o simulado tem cauda longa", fontsize=10, loc="left")  # título
cv = conf.set_index("arquivo").cv_periodo_D1  # regularidade do ciclo por arquivo
cores = [C_REAL if a_.startswith("WELL") else (C_SIM if a_ not in irreg else "#adb5bd") for a_ in cv.index]  # cinza = irregular
b.scatter(conf.set_index("arquivo").periodo_D1_min, cv, c=cores, alpha=.8)  # período × variação do período
b.set_xscale("log"); b.xaxis.set_major_locator(matplotlib.ticker.FixedLocator([15, 30, 60, 120, 240])); b.xaxis.set_major_formatter(matplotlib.ticker.FixedFormatter(["15", "30", "60", "120", "240"])); b.xaxis.set_minor_locator(matplotlib.ticker.NullLocator()); b.set_xlabel("período pelos picos D1 (min)"); b.set_ylabel("variação do período entre ciclos (CV)")  # eixos
b.scatter([], [], color=C_REAL, label="real"); b.scatter([], [], color=C_SIM, label="simulado")  # legenda
b.scatter([], [], color="#adb5bd", label=f"detecção duvidosa ({len(irreg)} arquivos: concordância < 0,8 ou período fora de ± 15%)")  # legenda
b.legend(fontsize=8.5)  # legenda
b.set_title("(b) Regularidade de cada arquivo: quanto maior o CV, menos útil é a regra periódica simples", fontsize=10, loc="left")  # título
fig.suptitle("Camada B, passo 1: o alvo e os arquivos com ciclo irregular (decisão pendente: o que fazer com eles)",  # título geral
             weight="bold", fontsize=12, x=0.01, ha="left")  # alinhado
fig.tight_layout(); fig.savefig(FIGS / "camada_b_distribuicao_alvo.png", dpi=170, bbox_inches="tight")  # salva
plt.close(fig); print("figura 4 salva")  # libera e avisa
print("arquivos com detecção duvidosa:", sorted(irreg))  # lista
print("janelas nesses arquivos:", alvo[alvo.arquivo.isin(irreg)].groupby("conjunto").size().to_dict())  # quantas janelas
