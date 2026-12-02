# =============================================================================
# figura_desempate.py — Figuras explicativas do desempate 30 × 12 (bootstrap de 1.000 rodadas)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Lê as rodadas salvas por src/bootstrap_desempate.py e desenha três figuras,
# cada uma mostrando UMA ideia para apoiar a decisão e o texto:
#   1) metodo_bootstrap_por_grupo.png
#      Como o bootstrap sorteia os arquivos DENTRO de cada grupo (poço × classe),
#      com uma rodada real como exemplo (Efron e Tibshirani, 1986, p. 62 e 63).
#   2) desempate_regra_um_erro_padrao.png
#      A decisão: o F1 de cada versão, a faixa de 1 erro-padrão do melhor e onde
#      o modelo de 12 caiu (Hastie et al., 2009, p. 244), mais a distribuição das
#      1.000 rodadas e o intervalo de 95% da diferença.
#   3) desempate_separacao_perfeita_limiar.png
#      O achado: o modelo de 12 separa as classes perfeitamente (PR-AUC = 1 em
#      todas as rodadas); os erros vêm só do limiar 0,5. Mostra a probabilidade
#      de cada janela da validação no ajuste completo e na pior rodada.
#
# Saídas: results/reports/figs/ (as três figuras acima)
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e parâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy: sorteios e contas
import pandas as pd  # pandas: tabelas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo, sem abrir janela
import matplotlib.pyplot as plt  # interface de desenho
from matplotlib.patches import Patch  # quadradinhos da legenda
import xgboost as xgb  # XGBoost (só para refazer o ajuste completo e a pior rodada)
from sklearn.metrics import f1_score, average_precision_score  # F1 e PR-AUC

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat_v2"  # split v2 (o mesmo do bootstrap)
FIGS = RAIZ / "results" / "reports" / "figs"  # pasta das figuras
SEMENTE = 42  # mesma semente do bootstrap e do passo 2
OSC = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação e forma
C30, C12 = "#e76f51", "#2a9d8f"  # cores fixas: laranja = 30 features, verde = 12 features
V30, V12 = "30 features", "12 features (oscilação)"  # nomes das versões nos csv

PROBST_AUC = dict(  # mesmos hiperparâmetros do bootstrap (Probst et al., 2019, Tabela 3, p. 15)
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Dados (iguais aos do bootstrap)
# -----------------------------------------------------------------------------
treino = pd.read_parquet(FEAT / "features_train.parquet")  # treino do split v2
valid = pd.read_parquet(FEAT / "features_val.parquet")  # validação do split v2
todas = list(treino.columns[:30])  # as 30 features
COLS = {V30: todas, V12: [f for f in todas if f.split("__")[0] in OSC]}  # as duas versões
treino["grupo"] = treino["poco"] + " / " + treino["y"].map({0: "normal", 1: "slugging"})  # grupo = poço × classe
grupos = treino.groupby("grupo")["arquivo"].unique()  # arquivos de cada grupo (mesma ordem do bootstrap)
por_arquivo = {a: idx for a, idx in treino.groupby("arquivo").indices.items()}  # linhas de cada arquivo

r = pd.read_csv(RAIZ / "results" / "bootstrap_desempate_rodadas.csv")  # as 1.000 rodadas
res = pd.read_csv(RAIZ / "results" / "bootstrap_desempate_resumo.csv").iloc[0]  # resumo da regra
f30, f12 = r[f"f1_{V30}"], r[f"f1_{V12}"]  # F1 de cada rodada
ep30, ep12 = res["erro_padrao_F1_30"], res["erro_padrao_F1_12"]  # erros-padrão
p30, p12 = res["F1_30_ajuste_completo"], res["F1_12_ajuste_completo"]  # F1 do ajuste com o treino completo
lim = res["limite_regra (F1_30 - 1 EP)"]  # limite da regra


def sorteio(b):  # refaz exatamente o sorteio da rodada b do bootstrap
    """Devolve, para cada arquivo, quantas vezes ele foi sorteado na rodada b."""  # documentação
    rng = np.random.default_rng(SEMENTE + b)  # mesmo gerador da rodada b
    vezes = {}  # arquivo -> número de vezes sorteado
    for g, arqs in grupos.items():  # mesma ordem de grupos do bootstrap
        for a in rng.choice(arqs, size=len(arqs), replace=True):  # mesmo sorteio com reposição
            vezes[a] = vezes.get(a, 0) + 1  # conta mais uma vez
    return vezes  # devolve as contagens


# -----------------------------------------------------------------------------
# BLOCO 3 — Figura 1: como o bootstrap sorteia dentro de cada grupo
# -----------------------------------------------------------------------------
vezes = sorteio(0)  # a rodada 0 serve de exemplo
cores_vezes = {0: "#e9ecef", 1: "#8ecae6", 2: "#219ebc", 3: "#023047"}  # cinza = ficou de fora; azul mais escuro = mais vezes
fig, ax = plt.subplots(figsize=(14, 5.6))  # um painel largo
nomes = list(grupos.index)  # nomes dos grupos
for i, g in enumerate(nomes):  # uma linha por grupo
    arqs = grupos[g]  # arquivos do grupo
    for k, a in enumerate(arqs):  # um quadradinho por arquivo
        n = min(vezes.get(a, 0), 3)  # 3 ou mais fica com a cor mais escura
        ax.add_patch(plt.Rectangle((k, -i - 0.4), 0.85, 0.8, color=cores_vezes[n]))  # desenha o quadradinho
    fora = sum(vezes.get(a, 0) == 0 for a in arqs)  # quantos ficaram de fora nesta rodada
    ax.text(len(arqs) + 1, -i, f"{len(arqs)} arquivo{'s' if len(arqs) > 1 else ''} · {fora} fora nesta rodada ({fora / len(arqs):.0%})",  # resumo à direita (singular quando é 1 arquivo)
            va="center", fontsize=8.5)  # tamanho
ax.set_yticks([-i for i in range(len(nomes))]); ax.set_yticklabels(nomes, fontsize=9)  # rótulos dos grupos
ax.set_xlim(-1, 112); ax.set_ylim(-len(nomes) + 0.3, 0.7)  # limites
ax.set_xticks([]); ax.spines[["top", "right", "bottom"]].set_visible(False)  # limpa o eixo x
ax.legend(handles=[Patch(color=cores_vezes[0], label="não sorteado"), Patch(color=cores_vezes[1], label="sorteado 1 vez"),  # legenda das cores
                   Patch(color=cores_vezes[2], label="2 vezes"), Patch(color=cores_vezes[3], label="3 ou mais")],  # continuação
          loc="lower right", fontsize=8.5, ncol=4, frameon=False, bbox_to_anchor=(1, -0.12))  # posição
ax.set_title("Cada quadradinho é um arquivo do treino. Em cada rodada, cada grupo sorteia, com reposição, o mesmo número de\n"  # explicação
             "arquivos que tem. Assim o grupo nunca some (o WELL-00001 / slugging, com 1 arquivo, entra sempre) e cerca de 37% "  # continuação
             "dos arquivos de cada grupo fica de fora.", fontsize=9.5, loc="left")  # continuação
fig.suptitle("Bootstrap por grupo (poço × classe): exemplo da rodada 0 de 1.000 (Efron e Tibshirani, 1986, p. 62 e 63)",  # título
             weight="bold", x=0.01, ha="left")  # alinhado à esquerda
fig.tight_layout(); fig.savefig(FIGS / "metodo_bootstrap_por_grupo.png", dpi=180, bbox_inches="tight")  # salva
plt.close(fig)  # libera a memória
print("figura 1 salva")  # avisa


# -----------------------------------------------------------------------------
# BLOCO 4 — Figura 2: a regra do um erro-padrão e a decisão
# -----------------------------------------------------------------------------
fig = plt.figure(figsize=(15, 9.5))  # figura grande
grade = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])  # painel (a) em cima ocupando a largura; (b) e (c) embaixo
a = fig.add_subplot(grade[0, :])  # painel (a): a regra
a.axvspan(lim, 1.0005, color=C30, alpha=.15, label=f"faixa de empate: F1(30) − 1 EP = {lim:.4f} até 1")  # a zona em que o 12 venceria
a.errorbar(p30, 1, xerr=ep30, fmt="o", ms=11, color=C30, capsize=6, label=f"30 features: F1 = {p30:.3f}, EP = {ep30:.4f}")  # ponto do 30
a.errorbar(p12, 0, xerr=ep12, fmt="o", ms=11, color=C12, capsize=6, label=f"12 features: F1 = {p12:.3f}, EP = {ep12:.4f}")  # ponto do 12
a.axvline(lim, color=C30, ls="--", lw=1.2)  # o limite da regra
a.annotate(f"o 12 ficou {lim - p12:.4f} abaixo do limite".replace(".", ",") + "\n(2 alarmes falsos em 3.476 janelas)",  # explica a distância (vírgula decimal)
           xy=(p12, 0), xytext=(0.9885, 0.5), fontsize=10, arrowprops=dict(arrowstyle="->", color="k"))  # seta até o ponto do 12
a.set_yticks([0, 1]); a.set_yticklabels([V12, V30], fontsize=10)  # rótulos das duas versões
a.set_ylim(-0.6, 1.6); a.set_xlim(0.975, 1.0015)  # zoom perto de 1
a.set_xlabel("F1 de slugging na validação do split v2 (barra = ± 1 erro-padrão do bootstrap)")  # eixo x
a.legend(fontsize=9, loc="upper left")  # legenda
a.set_title("(a) A regra: o 12 vira principal se o F1 dele ficar dentro da faixa de 1 erro-padrão do melhor (Hastie et al., 2009, p. 244).\n"  # explicação
            "Como o 30 tirou 1,000 em 997 das 1.000 rodadas, o erro-padrão dele é quase zero e a faixa quase some.", fontsize=10, loc="left")  # continuação

b = fig.add_subplot(grade[1, 0])  # painel (b): as rodadas
caixas = np.linspace(0.76, 1.0, 49)  # mesmas caixas para as duas versões
b.hist(f30, bins=caixas, color=C30, alpha=.75, label=f"30 features (mínimo {f30.min():.3f})")  # rodadas do 30
b.hist(f12, bins=caixas, color=C12, alpha=.75, label=f"12 features (mínimo {f12.min():.3f})")  # rodadas do 12
b.set_yscale("log")  # escala log para a cauda aparecer
b.set_xlabel("F1 de slugging na validação, por rodada"); b.set_ylabel("rodadas (escala log)")  # eixos
b.legend(fontsize=9, loc="upper left")  # legenda
b.set_title(f"(b) As 1.000 rodadas: o 12 tem cauda ({(f12 < 0.95).sum()} rodadas abaixo de 0,95);\n"  # explicação
            "ele depende mais de quais arquivos caem no treino", fontsize=10, loc="left")  # continuação

c = fig.add_subplot(grade[1, 1])  # painel (c): a diferença
dif = f30 - f12  # diferença por rodada
c.hist(dif, bins=60, color="#264653")  # histograma da diferença
c.axvline(res["IC95_dif_inferior"], ls="--", color="k"); c.axvline(res["IC95_dif_superior"], ls="--", color="k")  # intervalo de 95%
c.set_yscale("log")  # escala log
c.set_xlabel("F1(30) − F1(12), por rodada"); c.set_ylabel("rodadas (escala log)")  # eixos
c.text(res["IC95_dif_superior"] + 0.004, 300, f"IC 95%:\n{res['IC95_dif_inferior']:.3f} a {res['IC95_dif_superior']:.3f}\nmediana {dif.median():.3f}",  # rótulo do intervalo
       fontsize=9.5)  # tamanho
c.set_title(f"(c) Em nenhuma rodada o 12 superou o 30 ({(dif < 0).sum()} de 1.000);\n"  # explicação
            "a diferença típica é pequena", fontsize=10, loc="left")  # continuação

fig.suptitle("Decisão (01/12/2026): pela regra do um erro-padrão, o XGBoost de 30 features continua o principal NA VALIDAÇÃO.\n"  # título
             "Resultado e limitação: com a validação no teto, a regra não tem espaço para discriminar as versões; a diferença aparece nos testes de poço novo.",  # continuação
             weight="bold", fontsize=11.5, x=0.01, ha="left")  # alinhado à esquerda
fig.tight_layout(); fig.savefig(FIGS / "desempate_regra_um_erro_padrao.png", dpi=180, bbox_inches="tight")  # salva
plt.close(fig)  # libera a memória
print("figura 2 salva")  # avisa


# -----------------------------------------------------------------------------
# BLOCO 5 — Figura 3: separação perfeita, erro só no limiar
# -----------------------------------------------------------------------------
pior = int(r.loc[f12.idxmin(), "rodada"])  # a rodada em que o 12 teve o pior F1
vz = sorteio(pior)  # arquivos sorteados nessa rodada
linhas = np.concatenate([np.repeat(por_arquivo[a], n) for a, n in vz.items()])  # cada arquivo entra quantas vezes foi sorteado
tr_pior = treino.iloc[linhas]  # treino da pior rodada


def ajusta(tr, semente):  # treina o modelo de 12 e devolve a probabilidade de cada janela da validação
    """XGBoost de 12 features igual ao do bootstrap."""  # documentação
    peso = (tr["y"] == 0).sum() / (tr["y"] == 1).sum()  # scale_pos_weight deste treino
    m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo
                          device="cuda", random_state=semente).fit(tr[COLS[V12]], tr["y"])  # treina na GPU
    return m.predict_proba(valid[COLS[V12]])[:, 1]  # probabilidade de slugging


casos = {"ajuste com o treino completo": ajusta(treino, SEMENTE),  # o ajuste da validação oficial
         f"pior rodada do bootstrap (nº {pior})": ajusta(tr_pior, pior)}  # a pior rodada
y = valid["y"].values  # rótulo de cada janela da validação
fig, eixos = plt.subplots(1, 2, figsize=(14, 5), sharey=True)  # um painel por caso
for ax, (nome, p) in zip(eixos, casos.items()):  # para cada caso
    f1 = f1_score(y, (p >= 0.5).astype(int)); ap = average_precision_score(y, p)  # F1 com limiar 0,5 e PR-AUC
    corte = (p[y == 0].max() + p[y == 1].min()) / 2 if p[y == 0].max() < p[y == 1].min() else np.nan  # um limiar que separaria tudo, se existir
    caixas = np.linspace(0, 1, 51)  # 50 caixas de probabilidade
    ax.hist(p[y == 0], bins=caixas, color="#577590", alpha=.8, label=f"normal ({(y == 0).sum()} janelas)")  # normais
    ax.hist(p[y == 1], bins=caixas, color="#f3722c", alpha=.8, label=f"slugging ({(y == 1).sum()} janelas)")  # slugging
    ax.axvline(0.5, color="k", ls="--", lw=1.2, label="limiar usado (0,5)")  # limiar
    if not np.isnan(corte):  # se existe um limiar que separa tudo
        ax.axvline(corte, color="#2a9d8f", lw=2, label=f"um limiar que acertaria tudo ({corte:.2f})")  # mostra
    ax.set_yscale("log"); ax.set_xlabel("probabilidade de slugging dada pelo modelo de 12 features")  # eixos
    ax.set_title(f"{nome}\nPR-AUC = {ap:.3f} (separação)  ·  F1 com limiar 0,5 = {f1:.3f}", fontsize=10)  # título com as duas medidas
    ax.legend(fontsize=8.5, loc="upper center")  # legenda
    print(f"{nome}: F1 {f1:.4f}, PR-AUC {ap:.4f}, maior normal {p[y == 0].max():.3f}, menor slugging {p[y == 1].min():.3f}")  # confere no terminal
eixos[0].set_ylabel("janelas da validação (escala log)")  # eixo y
fig.suptitle("Achado: o modelo de 12 SEMPRE separa as classes (PR-AUC = 1,000 nas 1.000 rodadas); quando erra, é porque as\n"  # título
             "probabilidades se deslocam em relação ao limiar 0,5. O problema é o limiar, não o reconhecimento do slugging.",  # continuação
             weight="bold", fontsize=11, x=0.01, ha="left")  # alinhado à esquerda
fig.tight_layout(); fig.savefig(FIGS / "desempate_separacao_perfeita_limiar.png", dpi=180, bbox_inches="tight")  # salva
plt.close(fig)  # libera a memória
print("figura 3 salva")  # avisa
