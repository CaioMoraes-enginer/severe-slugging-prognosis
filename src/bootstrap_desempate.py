# =============================================================================
# bootstrap_desempate.py — Bootstrap de 1.000 rodadas para a regra de desempate 30 × 12
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Regra fixada ANTES de ver os resultados (Caio, 30/11/2026): o XGBoost de 12
# features (só oscilação) vira o modelo principal se o F1 dele na validação ficar
# a até 1 erro-padrão do F1 do modelo de 30 features (regra do um erro-padrão,
# Hastie et al., 2009, seção 7.10, p. 244). Decisão do Caio em 01/12/2026: aplicar
# a regra como combinado, mesmo com a validação no teto, e discutir o resultado.
#
# Como o erro-padrão é medido (decisões de 30/11 e 01/12/2026):
#   - bootstrap dos ARQUIVOS do treino, com reposição (Hastie et al., 2009, p. 249),
#     SORTEADO SEPARADAMENTE EM CADA GRUPO (poço × classe), mantendo o número de
#     arquivos de cada grupo (Efron e Tibshirani, 1986, p. 62 e 63);
#   - 1.000 rodadas (Efron e Tibshirani, 1986, p. 72: mínimo aproximado para
#     intervalos de confiança);
#   - em cada rodada: treina o XGBoost de 30 e o de 12 (padrões do Probst et al.,
#     2019, p. 15) e mede o F1 de slugging na validação do split v2;
#   - erro-padrão = desvio-padrão dos F1 das 1.000 rodadas, SEM dividir por
#     raiz de 1.000 (Efron e Tibshirani, 1986, eq. 2.4, p. 56);
#   - intervalo de 95% da diferença F1(30) − F1(12) pelos percentis 2,5% e 97,5%.
#
# Dados: split v2 (src/split_v2_pocos_extras.py), sem a primeira hora Desconhecida.
# O teste oficial NÃO é tocado.
# Saídas: results/bootstrap_desempate_rodadas.csv (uma linha por rodada; retomável)
#         results/bootstrap_desempate_resumo.csv
#         results/reports/figs/desempate_bootstrap_1000_rodadas.png
# Uso: python src/bootstrap_desempate.py            (roda o que falta e resume)
#      python src/bootstrap_desempate.py --resumo   (só resume o que já rodou)
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e parâmetros
# -----------------------------------------------------------------------------
import sys  # sys: lê a opção --resumo
import time  # time: mede o tempo de cada rodada
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy: sorteios e contas
import pandas as pd  # pandas: tabelas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.metrics import f1_score, average_precision_score  # F1 (regra) e PR-AUC (complemento)

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat_v2"  # split v2
SAIDA_RODADAS = RAIZ / "results" / "bootstrap_desempate_rodadas.csv"  # uma linha por rodada
SAIDA_RESUMO = RAIZ / "results" / "bootstrap_desempate_resumo.csv"  # resumo da regra
SAIDA_FIG = RAIZ / "results" / "reports" / "figs" / "desempate_bootstrap_1000_rodadas.png"  # figura
B = 1000  # número de rodadas (Efron e Tibshirani, 1986, p. 72)
SEMENTE = 42  # semente do sorteio
OSC = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação e forma

PROBST_AUC = dict(  # padrões ótimos para AUC (Probst et al., 2019, Tabela 3, p. 15), decisão de 30/11
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Dados, versões e grupos de sorteio
# -----------------------------------------------------------------------------
treino = pd.read_parquet(FEAT / "features_train.parquet")  # treino do split v2
valid = pd.read_parquet(FEAT / "features_val.parquet")  # validação do split v2
todas = list(treino.columns[:30])  # 30 features
V = {"30 features": todas, "12 features (oscilação)": [f for f in todas if f.split("__")[0] in OSC]}  # as duas versões
treino["grupo"] = treino["poco"] + " / " + treino["y"].map({0: "normal", 1: "slugging"})  # grupo = poço × classe (o simulado é o "poço" SIMULATED)
grupos = treino.groupby("grupo")["arquivo"].unique()  # arquivos de cada grupo
por_arquivo = {a: idx for a, idx in treino.groupby("arquivo").indices.items()}  # linhas de cada arquivo (para montar o treino sorteado rápido)
print({g: len(a) for g, a in grupos.items()})  # quantos arquivos em cada grupo


# -----------------------------------------------------------------------------
# BLOCO 3 — Uma rodada do bootstrap
# -----------------------------------------------------------------------------
def rodada(b):  # b = número da rodada (também serve de semente)
    """Sorteia os arquivos dentro de cada grupo, treina as duas versões e mede na validação."""  # documentação
    rng = np.random.default_rng(SEMENTE + b)  # sorteio próprio desta rodada (reprodutível)
    linhas = np.concatenate([por_arquivo[a]  # junta as linhas dos arquivos sorteados
                             for g, arqs in grupos.items()  # em cada grupo...
                             for a in rng.choice(arqs, size=len(arqs), replace=True)])  # ...sorteia o mesmo número de arquivos, com reposição
    tr = treino.iloc[linhas]  # treino desta rodada (arquivos repetidos entram repetidos)
    peso = (tr["y"] == 0).sum() / (tr["y"] == 1).sum()  # scale_pos_weight desta rodada
    out = {"rodada": b}  # resultado
    for nome, cols in V.items():  # as duas versões
        m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo de sempre
                              device="cuda", random_state=b).fit(tr[cols], tr["y"])  # treina na GPU
        nota = m.predict_proba(valid[cols])[:, 1]  # probabilidade de slugging na validação
        out[f"f1_{nome}"] = f1_score(valid["y"], (nota >= 0.5).astype(int))  # F1 de slugging (a medida da regra)
        out[f"prauc_{nome}"] = average_precision_score(valid["y"], nota)  # PR-AUC (complemento)
    return out  # devolve a linha


# -----------------------------------------------------------------------------
# BLOCO 4 — Rodar o que falta (retomável)
# -----------------------------------------------------------------------------
feitas = pd.read_csv(SAIDA_RODADAS) if SAIDA_RODADAS.exists() else pd.DataFrame()  # rodadas já salvas
ja = set(feitas["rodada"]) if len(feitas) else set()  # números das rodadas prontas
if "--resumo" not in sys.argv:  # só roda se não pediu apenas o resumo
    for b in range(B):  # 0 a 999
        if b in ja:  # rodada já feita numa execução anterior
            continue  # pula
        t0 = time.time()  # início
        linha = pd.DataFrame([rodada(b)])  # roda
        linha.to_csv(SAIDA_RODADAS, mode="a", header=not SAIDA_RODADAS.exists(), index=False)  # salva na hora (não perde nada se cair)
        print(f"rodada {b + 1}/{B} em {time.time() - t0:.0f} s", flush=True)  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Aplicar a regra e resumir
# -----------------------------------------------------------------------------
r = pd.read_csv(SAIDA_RODADAS)  # todas as rodadas
f30, f12 = r["f1_30 features"], r["f1_12 features (oscilação)"]  # F1 por rodada
orig = pd.read_csv(RAIZ / "results" / "xgboost_passo2_split_v2.csv").set_index("modelo")["f1_slugging"]  # F1 do ajuste com o treino completo
ep30, ep12 = f30.std(ddof=1), f12.std(ddof=1)  # erros-padrão (desvio das rodadas, sem dividir por raiz de B)
dif = f30 - f12  # diferença por rodada
lim = orig["30 features"] - ep30  # limite da regra: F1 do melhor menos 1 erro-padrão
vira = orig["12 features (oscilação)"] >= lim  # o de 12 fica dentro de 1 erro-padrão?
resumo = pd.DataFrame([{  # tabela de uma linha com o resultado da regra
    "rodadas": len(r),  # quantas rodadas
    "F1_30_ajuste_completo": orig["30 features"], "F1_12_ajuste_completo": orig["12 features (oscilação)"],  # pontos
    "erro_padrao_F1_30": ep30, "erro_padrao_F1_12": ep12,  # erros-padrão
    "limite_regra (F1_30 - 1 EP)": lim,  # limite
    "12_vira_principal": bool(vira),  # resultado da regra
    "diferenca_media_30_menos_12": dif.mean(),  # diferença média
    "IC95_dif_inferior": dif.quantile(.025), "IC95_dif_superior": dif.quantile(.975),  # intervalo de 95% (percentis)
}]).round(5)  # 5 casas
resumo.to_csv(SAIDA_RESUMO, index=False)  # salva
print(resumo.T.to_string())  # mostra

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.5))  # dois painéis
a1.hist(f30, bins=40, alpha=.6, color="#e76f51", label=f"30 features (EP = {ep30:.4f})")  # F1 das rodadas (30)
a1.hist(f12, bins=40, alpha=.6, color="#2a9d8f", label=f"12 features (EP = {ep12:.4f})")  # F1 das rodadas (12)
a1.set_xlabel("F1 de slugging na validação (split v2)"); a1.set_ylabel("rodadas"); a1.legend(fontsize=8)  # rótulos
a1.set_title(f"(a) {len(r)} rodadas de bootstrap (sorteio por grupo)", fontsize=10)  # título
a2.hist(dif, bins=40, color="#264653")  # diferença
a2.axvline(dif.quantile(.025), ls="--", color="k"); a2.axvline(dif.quantile(.975), ls="--", color="k")  # IC de 95%
a2.axvline(0, color="#e76f51")  # zero
a2.set_xlabel("F1(30) − F1(12) por rodada"); a2.set_title("(b) Diferença e intervalo de 95%", fontsize=10)  # rótulos
fig.suptitle(f"Regra do um erro-padrão (Hastie et al., 2009, p. 244): 12 features vira principal? {'SIM' if vira else 'NÃO'}", weight="bold")  # título
fig.tight_layout(); fig.savefig(SAIDA_FIG, dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
