# =============================================================================
# teste1.py — Teste 1: slugging num poço novo, sem a pista do poço
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Pergunta: o modelo reconhece slugging num poço em que nunca viu slugging?
#
# Desenho:
#   - O WELL-00001 tem 1 único arquivo de slugging (330 janelas). Ele sai do treino.
#   - Treino: tudo o que já era treino, menos esse arquivo
#     (WELL-00014 real + simulado + normais do WELL-00001).
#   - Teste: esse arquivo de slugging do WELL-00001 + os 13 arquivos normais do
#     WELL-00001 que estão na validação (o modelo não viu nenhum deles).
#   - Os dois lados do teste vêm do MESMO poço: o nível da temperatura não serve
#     mais de pista (Saeb et al., 2017, p. 2; Roberts et al., 2017, p. 916).
#   - O slugging vem de um poço em que o modelo nunca viu slugging: é um "poço
#     novo" para essa classe (Leinonen et al., 2024, p. 1).
#   - O teste oficial (features_test.parquet) NÃO é tocado.
#
# Limitação: o slugging do teste é um arquivo só (~6 h, ~12 janelas
# independentes). Vale como estudo de caso, não como estatística
# (Roberts et al., 2017, p. 926).
#
# Saídas (nesta pasta): resultados.csv, probabilidades.csv, figura_teste1.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
import time  # time: mede o tempo de treino
from pathlib import Path  # Path: monta caminhos de pasta sem se preocupar com barra do Windows
import numpy as np  # NumPy: contas com vetores
import pandas as pd  # pandas: tabelas (as features estão em parquet)
import matplotlib  # matplotlib: gráficos
matplotlib.use("Agg")  # desenha direto em arquivo, sem abrir janela
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost: o modelo de árvores com reforço
from sklearn.dummy import DummyClassifier  # o modelo "burro", que dá o piso
from sklearn.metrics import (f1_score, precision_score, recall_score,  # métricas que dependem do limiar
                             average_precision_score, roc_auc_score, confusion_matrix)  # métricas de separação e matriz de confusão

PASTA = Path(__file__).resolve().parent  # a pasta deste teste (onde ficam os resultados)
RAIZ = PASTA.parents[1]  # a raiz do repositório (duas pastas acima)
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # as 30 features do notebook 04
SEMENTE = 42  # semente fixa, a mesma do split
ARQ_SLUG_W1 = "WELL-00001_20170320120025.parquet"  # o único arquivo de slugging do WELL-00001
OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # as 4 estatísticas de oscilação e forma

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    PASTA = PASTA / "sem_primeira_hora"  # resultados numa subpasta, sem apagar os originais
    PASTA.mkdir(exist_ok=True)  # cria a subpasta

PROBST_AUC = dict(  # padrões ótimos para AUC (Probst et al., 2019, Tabela 3, p. 15), decisão do Caio em 30/11
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Montar treino e teste deste experimento
# -----------------------------------------------------------------------------
treino_orig = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # o treino do split original
valid_orig = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # a validação do split original

treino = treino_orig[treino_orig["arquivo"] != ARQ_SLUG_W1]  # treino sem o slugging do WELL-00001
slug_w1 = treino_orig[treino_orig["arquivo"] == ARQ_SLUG_W1]  # as 330 janelas de slugging do WELL-00001
normal_w1 = valid_orig[(valid_orig["poco"] == "WELL-00001") & (valid_orig["y"] == 0)]  # normais do WELL-00001 que o modelo não viu
teste = pd.concat([normal_w1, slug_w1], ignore_index=True)  # o teste: um poço só, as duas classes

assert set(treino["arquivo"]).isdisjoint(set(teste["arquivo"]))  # garante que nenhum arquivo do teste está no treino
assert teste["poco"].nunique() == 1  # garante que o teste tem um poço só (sem a pista do poço)
print(f"treino: {len(treino)} janelas ({(treino.y == 0).sum()} normais, {(treino.y == 1).sum()} slugging)")  # tamanho do treino
print(f"teste:  {len(teste)} janelas ({(teste.y == 0).sum()} normais, {(teste.y == 1).sum()} slugging), poço {teste.poco.iloc[0]}")  # tamanho do teste

todas = list(treino_orig.columns[:30])  # as 30 features
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # as 12 de oscilação e forma
versoes = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # as duas versões do modelo
y_tr, y_te = treino["y"], teste["y"]  # rótulos (1 = slugging)
peso = (y_tr == 0).sum() / (y_tr == 1).sum()  # scale_pos_weight = negativos / positivos do treino deste teste


# -----------------------------------------------------------------------------
# BLOCO 3 — Função de métricas
# -----------------------------------------------------------------------------
def metricas(nome, y_real, nota, segundos=np.nan):  # nota = probabilidade de slugging de cada janela
    """Calcula as métricas combinadas na Fase 4, com limiar 0,5."""  # documentação curta
    prev = (nota >= 0.5).astype(int)  # decisão com o limiar padrão
    vn, fp, fn, vp = confusion_matrix(y_real, prev, labels=[0, 1]).ravel()  # acertos e erros de cada tipo
    return {"modelo": nome,  # nome da versão
            "f1_slugging": f1_score(y_real, prev, zero_division=0),  # F1 da classe slugging
            "f1_macro": f1_score(y_real, prev, average="macro", zero_division=0),  # média do F1 das duas classes
            "pr_auc": average_precision_score(y_real, nota),  # separação pela curva precisão × recall
            "roc_auc": roc_auc_score(y_real, nota) if len(np.unique(nota)) > 1 else 0.5,  # separação pela curva ROC
            "precisao": precision_score(y_real, prev, zero_division=0),  # dos alertas, quantos eram slugging
            "recall": recall_score(y_real, prev, zero_division=0),  # dos slugging, quantos foram avisados
            "VN": vn, "FP": fp, "FN": fn, "VP": vp,  # matriz de confusão
            "segundos_treino": round(segundos, 1)}  # tempo de treino


# -----------------------------------------------------------------------------
# BLOCO 4 — Piso (dummy) e as duas versões do XGBoost
# -----------------------------------------------------------------------------
linhas = []  # vai virar a tabela de resultados
probs = teste[["arquivo", "start_idx", "y"]].copy()  # guarda a probabilidade de cada janela, para a figura

dummy = DummyClassifier(strategy="most_frequent").fit(treino[todas], y_tr)  # dummy: sempre a classe mais comum do treino
linhas.append(metricas("dummy (sempre a classe mais comum)", y_te, dummy.predict_proba(teste[todas])[:, 1]))  # piso

for nome, cols in versoes.items():  # roda a versão de 30 e a de 12
    modelo = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo do passo 2
                               device="cuda", random_state=SEMENTE, eval_metric="aucpr")  # GPU e semente fixa
    t0 = time.time()  # início do treino
    modelo.fit(treino[cols], y_tr)  # treina sem o slugging do WELL-00001
    nota = modelo.predict_proba(teste[cols])[:, 1]  # probabilidade de slugging no teste
    linhas.append(metricas(nome, y_te, nota, time.time() - t0))  # guarda as métricas
    probs[nome] = nota  # guarda as probabilidades
    print(f"{nome}: pronto")  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Salvar tabelas
# -----------------------------------------------------------------------------
tabela = pd.DataFrame(linhas).round(3)  # junta tudo com 3 casas
tabela.to_csv(PASTA / "resultados.csv", index=False)  # tabela principal
probs.to_csv(PASTA / "probabilidades.csv", index=False)  # probabilidade de cada janela
print(tabela.set_index("modelo").T.to_string())  # mostra no terminal


# -----------------------------------------------------------------------------
# BLOCO 6 — Figura: probabilidade de slugging ao longo do tempo, por classe
# -----------------------------------------------------------------------------
fig, eixos = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)  # um painel por versão do modelo
for ax, nome in zip(eixos, versoes):  # para cada versão
    for classe, cor, rot in [(0, "#2a9d8f", "normal (WELL-00001)"), (1, "#e76f51", "slugging (WELL-00001)")]:  # as duas classes
        parte = probs[probs["y"] == classe]  # janelas desta classe
        ax.hist(parte[nome], bins=40, range=(0, 1), alpha=.7, color=cor, label=rot)  # histograma das probabilidades
    ax.axvline(0.5, ls="--", color="gray", lw=1)  # limiar de decisão
    ax.set_title(nome)  # título do painel
    ax.set_xlabel("probabilidade de slugging dada pelo modelo")  # eixo x
    ax.set_yscale("log")  # escala log, porque há muito mais janelas normais
    ax.legend(fontsize=8)  # legenda
eixos[0].set_ylabel("número de janelas (escala log)")  # eixo y
fig.suptitle("Teste 1: slugging num poço novo (WELL-00001), sem a pista do poço", weight="bold")  # título geral
fig.tight_layout()  # ajusta margens
fig.savefig(PASTA / "figura_teste1.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
