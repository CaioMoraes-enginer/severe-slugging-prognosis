# =============================================================================
# teste4.py — Teste 4, etapa 2: normal de um poço novo, deixando um poço de fora
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Pergunta: num poço normal que o modelo nunca viu, ele dá alarme falso? E,
# juntando esse normal novo com slugging real não visto, ele separa as classes?
#
# Base: para prever em grupo novo, deixar o grupo inteiro de fora (Roberts et
# al., 2017, p. 916, 917 e 924; Leinonen et al., 2024, p. 1); separar por sujeito
# quando o uso é em sujeitos novos (Saeb et al., 2017, p. 2).
#
# Dados:
#   - os 8 poços normais extras, preparados por preparar_dados_teste4.py com o
#     mesmo tratamento do pipeline oficial;
#   - o treino original (WELL-00001 normal, WELL-00014 slugging, simulado e o
#     slugging do WELL-00001);
#   - o slugging da VALIDAÇÃO original (5 arquivos do WELL-00014), que fica fora
#     de todos os treinos e serve de lado positivo do teste.
#   O teste oficial NÃO é tocado.
#
# Rodadas:
#   - Rodada 0 (referência): treino original sem nenhum poço extra; testado em
#     cada poço extra. Mede o alarme falso num poço novo sem diversidade no treino.
#   - Rodadas 1..k: deixa UM poço extra de fora; treina com o treino original + os
#     outros poços extras; testa no poço deixado de fora.
#   Em cada rodada:
#     (a) só o poço deixado de fora (todo normal): taxa de alarme falso;
#     (b) esse poço + o slugging da validação, no mesmo número de janelas:
#         F1, precisão, recall e ROC-AUC.
#
# Saídas (nesta pasta): resultados_por_poco.csv, resumo.csv, figura_teste4.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e hiperparâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos de pasta
import numpy as np  # NumPy
import pandas as pd  # pandas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score  # métricas

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # features oficiais
EXTRAS = RAIZ / "data" / "processed" / "teste4_normais_extras_features.parquet"  # features dos poços extras
SEMENTE = 42  # semente fixa
OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    EXTRAS = EXTRAS.with_name(EXTRAS.stem + "_sem1h.parquet")  # poços extras sem a primeira hora
    PASTA = PASTA / "sem_primeira_hora"  # resultados numa subpasta, sem apagar os originais
    PASTA.mkdir(exist_ok=True)  # cria a subpasta

PROBST_AUC = dict(  # mesmos hiperparâmetros (Probst et al., 2019, Tabela 3, p. 15)
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Carregar os blocos de dados
# -----------------------------------------------------------------------------
treino_orig = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # treino original
valid_orig = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # validação original
slug_val = valid_orig[valid_orig["y"] == 1]  # slugging da validação (fora de todos os treinos)
extras = pd.read_parquet(EXTRAS)  # janelas normais dos poços extras
todas = list(treino_orig.columns[:30])  # 30 features (mesma ordem)
assert list(extras.columns[:30]) == todas  # garante que as colunas batem com o pipeline oficial
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # 12 de oscilação
versoes = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # versões
pocos_extras = sorted(extras["poco"].unique())  # os poços extras que deram janela
print("poços extras:", extras.groupby("poco").size().to_dict())  # janelas por poço


# -----------------------------------------------------------------------------
# BLOCO 3 — Funções
# -----------------------------------------------------------------------------
def treinar(tabela, cols):  # treina com o peso que equilibra as classes
    """XGBoost com scale_pos_weight = negativos / positivos deste treino."""  # documentação
    y = tabela["y"]  # rótulos
    m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=(y == 0).sum() / (y == 1).sum(),  # peso
                          tree_method="hist", device="cuda", random_state=SEMENTE)  # GPU e semente
    return m.fit(tabela[cols], y)  # treina


def avaliar(modelo, normal_novo, cols, poco, rodada, versao):  # mede as duas partes (a) e (b)
    """(a) alarme falso no poço novo; (b) poço novo + slugging da validação."""  # documentação
    nota_n = modelo.predict_proba(normal_novo[cols])[:, 1]  # probabilidade de slugging nas janelas normais do poço novo
    n = min(len(normal_novo), len(slug_val))  # mesmo número de janelas de cada classe na parte (b)
    rng = np.random.default_rng(SEMENTE)  # sorteio reprodutível
    i_n = rng.choice(len(normal_novo), n, replace=False)  # janelas normais sorteadas
    i_s = rng.choice(len(slug_val), n, replace=False)  # janelas de slugging sorteadas
    y_b = np.r_[np.zeros(n), np.ones(n)]  # rótulos da parte (b)
    nota_b = np.r_[nota_n[i_n], modelo.predict_proba(slug_val.iloc[i_s][cols])[:, 1]]  # probabilidades da parte (b)
    prev_b = (nota_b >= 0.5).astype(int)  # decisão
    return {"rodada": rodada, "poco_novo": poco, "versao": versao,  # identificação
            "janelas_normais": len(normal_novo),  # tamanho do poço novo
            "alarme_falso": float((nota_n >= 0.5).mean()),  # (a) fração das janelas normais com alarme
            "f1": f1_score(y_b, prev_b), "precisao": precision_score(y_b, prev_b, zero_division=0),  # (b) F1 e precisão
            "recall": recall_score(y_b, prev_b), "roc_auc": roc_auc_score(y_b, nota_b)}  # (b) recall e ROC-AUC


# -----------------------------------------------------------------------------
# BLOCO 4 — Rodada 0: treino original, sem poços extras
# -----------------------------------------------------------------------------
linhas = []  # resultados
for nome, cols in versoes.items():  # para cada versão
    m0 = treinar(treino_orig, cols)  # treino original
    for poco in pocos_extras:  # testa em cada poço extra
        linhas.append(avaliar(m0, extras[extras["poco"] == poco], cols, poco, "0 (sem poços extras no treino)", nome))  # mede
print("rodada 0 pronta", flush=True)  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Rodadas 1..k: deixar um poço extra de fora
# -----------------------------------------------------------------------------
for nome, cols in versoes.items():  # para cada versão
    for poco in pocos_extras:  # um poço de fora por rodada
        treino = pd.concat([treino_orig, extras[extras["poco"] != poco]], ignore_index=True)  # treino + outros extras
        assert poco not in set(treino["poco"])  # garante que o poço de fora não está no treino
        m = treinar(treino, cols)  # treina
        linhas.append(avaliar(m, extras[extras["poco"] == poco], cols, poco, "deixa um poço de fora", nome))  # mede
        print(f"{nome}: {poco} pronto", flush=True)  # andamento


# -----------------------------------------------------------------------------
# BLOCO 6 — Salvar, resumir e figura
# -----------------------------------------------------------------------------
tab = pd.DataFrame(linhas)  # uma linha por rodada × versão × poço
tab.round(4).to_csv(PASTA / "resultados_por_poco.csv", index=False)  # tudo
resumo = tab.groupby(["rodada", "versao"])[["alarme_falso", "f1", "recall", "roc_auc"]].agg(["mean", "std"]).round(3)  # média e desvio entre poços
resumo.to_csv(PASTA / "resumo.csv")  # salva
print(resumo.to_string())  # mostra
print(tab.pivot_table(index="poco_novo", columns=["rodada", "versao"], values="alarme_falso").round(3).to_string())  # alarme por poço

fig, eixos = plt.subplots(1, 2, figsize=(14, 5), sharey=True)  # um painel por rodada
for ax, (rod, g) in zip(eixos, tab.groupby("rodada", sort=False)):  # rodada 0 e "deixa um de fora"
    piv = g.pivot_table(index="poco_novo", columns="versao", values="alarme_falso")[list(versoes)]  # alarme por poço
    piv.plot.bar(ax=ax, color=["#e76f51", "#2a9d8f"], rot=45)  # barras: laranja = 30, verde = 12
    ax.set_title(f"rodada: {rod}", fontsize=10)  # título
    ax.set_ylabel("fração de janelas normais com alarme falso")  # eixo y
    ax.set_xlabel("poço normal nunca visto")  # eixo x
fig.suptitle("Teste 4: alarme falso em poços normais novos", weight="bold")  # título
fig.tight_layout(); fig.savefig(PASTA / "figura_teste4.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
