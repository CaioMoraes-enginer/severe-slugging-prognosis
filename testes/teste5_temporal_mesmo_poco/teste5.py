# =============================================================================
# teste5.py — Teste 5: treinar com o passado, testar no futuro do mesmo poço
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Pergunta (caso de uso "monitorar os poços que já temos"): treinando com os
# arquivos mais antigos de cada poço, o modelo acerta os arquivos mais recentes
# dos mesmos poços?
#
# Base: para prognóstico do mesmo sujeito no futuro, separar pelo tempo, dentro
# do mesmo sujeito (Saeb et al., 2017, p. 2). Blocos de tempo contíguo para
# prever no tempo (Roberts et al., 2017, p. 917).
#
# Desenho:
#   - Arquivos reais do treino + validação originais (o teste oficial NÃO é tocado).
#   - A data de cada arquivo vem do nome (WELL-xxxxx_AAAAMMDDhhmmss).
#   - Em cada grupo (poço × classe), os 70% mais antigos vão para o treino e os
#     30% mais recentes para o teste. 70/30 segue a proporção treino/(val+teste)
#     do split original (70/15/15).
#   - O único slugging do WELL-00001 (março/2017) cai no treino pela data.
#   - O simulado não tem data: vai sempre para o treino, como no pipeline oficial.
#
# Saídas (nesta pasta): divisao_temporal.csv, resultados.csv, figura_teste5.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e hiperparâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos de pasta
import numpy as np  # NumPy: contas com vetores
import pandas as pd  # pandas: tabelas
import matplotlib  # matplotlib: gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.dummy import DummyClassifier  # piso
from sklearn.metrics import (f1_score, precision_score, recall_score,  # métricas com limiar
                             average_precision_score, roc_auc_score, confusion_matrix)  # separação e matriz

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # as 30 features
SEMENTE = 42  # semente fixa
FRACAO_TREINO = 0.70  # os 70% mais antigos de cada grupo treinam
OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    PASTA = PASTA / "sem_primeira_hora"  # resultados numa subpasta, sem apagar os originais
    PASTA.mkdir(exist_ok=True)  # cria a subpasta

PROBST_AUC = dict(  # mesmos hiperparâmetros (Probst et al., 2019, Tabela 3, p. 15)
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Dividir pelo tempo, dentro de cada poço e classe
# -----------------------------------------------------------------------------
dados = pd.concat([pd.read_parquet(PASTA_FEAT / f"features_{n}.parquet") for n in ["train", "val"]],  # treino + validação
                  ignore_index=True)  # o teste oficial fica de fora
reais = dados[dados["origem"] == "REAL"]  # só os reais têm data
arquivos = reais.drop_duplicates("arquivo")[["arquivo", "poco", "y"]].copy()  # um registro por arquivo
arquivos["data"] = pd.to_datetime(arquivos["arquivo"].str.extract(r"_(\d{14})")[0], format="%Y%m%d%H%M%S")  # data do nome

destino = {}  # arquivo -> "treino" ou "teste"
for (poco, y), g in arquivos.groupby(["poco", "y"]):  # cada grupo poço × classe
    g = g.sort_values("data")  # do mais antigo para o mais recente
    n_treino = int(np.ceil(FRACAO_TREINO * len(g)))  # quantos arquivos vão para o treino
    for k, arq in enumerate(g["arquivo"]):  # percorre em ordem de data
        destino[arq] = "treino" if k < n_treino else "teste"  # antigos treinam, recentes testam
arquivos["papel"] = arquivos["arquivo"].map(destino)  # anota o papel de cada arquivo
arquivos.sort_values(["poco", "y", "data"]).to_csv(PASTA / "divisao_temporal.csv", index=False)  # registra a divisão
print(arquivos.groupby(["poco", "y", "papel"])["data"].agg(["count", "min", "max"]).to_string())  # mostra datas por grupo

simulado = dados[dados["origem"] == "SIMULADO"]  # simulado: sempre treino
treino = pd.concat([reais[reais["arquivo"].map(destino) == "treino"], simulado], ignore_index=True)  # treino temporal
teste = reais[reais["arquivo"].map(destino) == "teste"].reset_index(drop=True)  # teste: o futuro dos mesmos poços
assert set(treino["arquivo"]).isdisjoint(set(teste["arquivo"]))  # nenhum arquivo dos dois lados
print(f"treino: {len(treino)} janelas | teste: {len(teste)} janelas "  # mostra o tamanho do treino (passado) e do teste (futuro)
      f"({(teste.y == 0).sum()} normais, {(teste.y == 1).sum()} slugging)")  # tamanhos


# -----------------------------------------------------------------------------
# BLOCO 3 — Métricas
# -----------------------------------------------------------------------------
def metricas(nome, y_real, nota):  # mesma função dos outros testes
    """Métricas da Fase 4 com limiar 0,5."""  # documentação
    prev = (nota >= 0.5).astype(int)  # decisão
    vn, fp, fn, vp = confusion_matrix(y_real, prev, labels=[0, 1]).ravel()  # matriz de confusão
    return {"modelo": nome, "f1_slugging": f1_score(y_real, prev, zero_division=0),  # F1 slugging
            "f1_macro": f1_score(y_real, prev, average="macro", zero_division=0),  # F1 macro
            "pr_auc": average_precision_score(y_real, nota),  # PR-AUC
            "roc_auc": roc_auc_score(y_real, nota) if len(np.unique(nota)) > 1 else 0.5,  # ROC-AUC
            "precisao": precision_score(y_real, prev, zero_division=0),  # precisão
            "recall": recall_score(y_real, prev, zero_division=0),  # recall
            "VN": vn, "FP": fp, "FN": fn, "VP": vp}  # matriz


# -----------------------------------------------------------------------------
# BLOCO 4 — Dummy e as duas versões
# -----------------------------------------------------------------------------
todas = list(dados.columns[:30])  # 30 features
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # 12 de oscilação
versoes = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # versões
y_tr, y_te = treino["y"], teste["y"]  # rótulos
peso = (y_tr == 0).sum() / (y_tr == 1).sum()  # scale_pos_weight deste treino
linhas = [metricas("dummy (sempre a classe mais comum)", y_te,  # piso
                   DummyClassifier(strategy="most_frequent").fit(treino[todas], y_tr).predict_proba(teste[todas])[:, 1])]  # dummy
probs = teste[["arquivo", "poco", "y"]].copy()  # probabilidades por janela
for nome, cols in versoes.items():  # para cada versão
    m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo
                          device="cuda", random_state=SEMENTE).fit(treino[cols], y_tr)  # treina no passado
    probs[nome] = m.predict_proba(teste[cols])[:, 1]  # prevê o futuro
    linhas.append(metricas(nome, y_te, probs[nome].values))  # mede
    print(f"{nome}: pronto")  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Salvar e figura
# -----------------------------------------------------------------------------
tab = pd.DataFrame(linhas).round(3)  # tabela
tab.to_csv(PASTA / "resultados.csv", index=False)  # salva
probs.to_csv(PASTA / "probabilidades.csv", index=False)  # probabilidade de cada janela (para ver onde estão os erros)
print(tab.set_index("modelo").T.to_string())  # mostra
erros = probs.assign(**{f"erro_{n}": ((probs[n] >= 0.5).astype(int) != probs["y"]) for n in versoes})  # marca os erros
por_arquivo = erros.groupby(["arquivo", "poco", "y"])[[f"erro_{n}" for n in versoes]].sum()  # erros por arquivo
por_arquivo = por_arquivo[por_arquivo.sum(axis=1) > 0]  # só os arquivos com algum erro
por_arquivo.to_csv(PASTA / "erros_por_arquivo.csv")  # salva
print(por_arquivo.to_string())  # mostra
fig, eixos = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)  # um painel por versão
for ax, nome in zip(eixos, versoes):  # para cada versão
    for classe, cor, rot in [(0, "#2a9d8f", "normal (futuro do WELL-00001)"), (1, "#e76f51", "slugging (futuro do WELL-00014)")]:  # classes
        ax.hist(probs[probs.y == classe][nome], bins=40, range=(0, 1), alpha=.7, color=cor, label=rot)  # histograma
    ax.axvline(0.5, ls="--", color="gray", lw=1)  # limiar
    ax.set_yscale("log"); ax.set_title(nome); ax.set_xlabel("probabilidade de slugging")  # formatação
    ax.legend(fontsize=8)  # legenda
eixos[0].set_ylabel("janelas (escala log)")  # eixo y
fig.suptitle("Teste 5: treinar com o passado, testar no futuro dos mesmos poços", weight="bold")  # título
fig.tight_layout(); fig.savefig(PASTA / "figura_teste5.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
