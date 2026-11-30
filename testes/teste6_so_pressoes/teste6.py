# =============================================================================
# teste6.py — Teste 6: comparativo completo 30 × 12 × 8 features (só pressões)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Pergunta: tirar a temperatura piora o acerto, ou só tira o atalho e ainda
# traz mais poços normais para o treino?
#
# As três versões do modelo:
#   30 features: 10 estatísticas × 3 sensores (pipeline oficial)
#   12 features: oscilação e forma × 3 sensores (com temperatura)
#    8 features: oscilação e forma × 2 pressões (P-MON-CKP e P-TPT), SEM temperatura
#
# Base: uma variável que reconhece o grupo vira atalho (Geirhos et al., 2020,
# p. 667; Roberts et al., 2017, p. 913 e 916); a temperatura reconhece o poço
# (Parte 5 e teste 3 deste TCC).
#
# Refaz, com as três versões e o MESMO desenho dos testes originais:
#   A) teste 1: slugging do WELL-00001 como poço novo
#   B) teste 5: treinar com o passado, testar no futuro dos mesmos poços
#   C) teste 4: alarme falso em poço normal novo, deixando um poço de fora
#        - 30 e 12 features: 4 poços extras (os que têm os 3 sensores)
#        - 8 features: os mesmos 4 poços E também os 6 poços (com WELL-00003 e WELL-00019)
# O teste oficial (features_test.parquet) NÃO é tocado.
#
# Saídas (nesta pasta): resultados_A_poco_novo.csv, resultados_B_temporal.csv,
# resultados_C_normais_novos.csv, resumo_C.csv, figura_teste6.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e hiperparâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy
import pandas as pd  # pandas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.metrics import (f1_score, precision_score, recall_score,  # métricas com limiar
                             average_precision_score, roc_auc_score)  # métricas de separação

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # features oficiais
EXTRAS_3 = RAIZ / "data" / "processed" / "teste4_normais_extras_features.parquet"  # poços extras com 3 sensores (teste 4)
EXTRAS_2 = RAIZ / "data" / "processed" / "teste6_normais_extras_2pressoes.parquet"  # poços extras com 2 pressões (etapa 1)
SEMENTE = 42  # semente fixa
OSC = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação e forma
ARQ_SLUG_W1 = "WELL-00001_20170320120025.parquet"  # o único slugging do WELL-00001

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    EXTRAS_3 = EXTRAS_3.with_name(EXTRAS_3.stem + "_sem1h.parquet")  # poços extras (3 sensores) sem a primeira hora
    EXTRAS_2 = EXTRAS_2.with_name(EXTRAS_2.stem + "_sem1h.parquet")  # poços extras (2 pressões) sem a primeira hora
    PASTA = PASTA / "sem_primeira_hora"  # resultados numa subpasta, sem apagar os originais
    PASTA.mkdir(exist_ok=True)  # cria a subpasta

PROBST_AUC = dict(  # mesmos hiperparâmetros de todos os testes (Probst et al., 2019, Tabela 3, p. 15)
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Dados e as três versões de features
# -----------------------------------------------------------------------------
treino_orig = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # treino original
valid_orig = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # validação original
extras3 = pd.read_parquet(EXTRAS_3)  # 4 poços extras (3 sensores)
extras2 = pd.read_parquet(EXTRAS_2)  # 6 poços extras (2 pressões)
todas = list(treino_orig.columns[:30])  # as 30 features oficiais
V = {  # as três versões
    "30 features": todas,  # todas
    "12 features (com temperatura)": [f for f in todas if f.split("__")[0] in OSC],  # oscilação nos 3 sensores
    "8 features (só pressões)": [f for f in todas if f.split("__")[0] in OSC and f.split("__")[1] != "T-JUS-CKP"],  # oscilação só nas pressões
}  # fim das versões
for nome, cols in V.items():  # mostra quantas features cada versão tem
    print(f"{nome}: {len(cols)} features")  # conferência


# -----------------------------------------------------------------------------
# BLOCO 3 — Funções comuns
# -----------------------------------------------------------------------------
def treinar(tabela, cols):  # treina com o peso que equilibra as classes
    """XGBoost com scale_pos_weight = negativos / positivos deste treino."""  # documentação
    y = tabela["y"]  # rótulos
    m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=(y == 0).sum() / (y == 1).sum(),  # peso
                          tree_method="hist", device="cuda", random_state=SEMENTE)  # GPU e semente
    return m.fit(tabela[cols], y)  # treina


def metricas(y, nota):  # métricas com limiar 0,5
    """F1 slugging, F1 macro, PR-AUC, ROC-AUC, precisão, recall e falsos alarmes."""  # documentação
    prev = (nota >= 0.5).astype(int)  # decisão
    return {"f1_slugging": f1_score(y, prev, zero_division=0), "f1_macro": f1_score(y, prev, average="macro", zero_division=0),  # F1
            "pr_auc": average_precision_score(y, nota), "roc_auc": roc_auc_score(y, nota),  # separação
            "precisao": precision_score(y, prev, zero_division=0), "recall": recall_score(y, prev, zero_division=0),  # precisão e recall
            "falsos_alarmes": int(((prev == 1) & (np.asarray(y) == 0)).sum()), "slug_perdido": int(((prev == 0) & (np.asarray(y) == 1)).sum())}  # contagens


# -----------------------------------------------------------------------------
# BLOCO 4 — A) Teste 1 refeito: slugging do WELL-00001 como poço novo
# -----------------------------------------------------------------------------
treino_A = treino_orig[treino_orig["arquivo"] != ARQ_SLUG_W1]  # treino sem o slugging do WELL-00001
teste_A = pd.concat([valid_orig[(valid_orig.poco == "WELL-00001") & (valid_orig.y == 0)],  # normais do WELL-00001 não vistos
                     treino_orig[treino_orig["arquivo"] == ARQ_SLUG_W1]])  # o slugging do WELL-00001
res_A = [{"versao": n, **metricas(teste_A["y"], treinar(treino_A, c).predict_proba(teste_A[c])[:, 1])} for n, c in V.items()]  # três versões
pd.DataFrame(res_A).round(3).to_csv(PASTA / "resultados_A_poco_novo.csv", index=False)  # salva
print("A pronto:\n", pd.DataFrame(res_A).round(3).set_index("versao").T.to_string(), flush=True)  # mostra


# -----------------------------------------------------------------------------
# BLOCO 5 — B) Teste 5 refeito: passado → futuro dos mesmos poços
# -----------------------------------------------------------------------------
div = pd.read_csv(RAIZ / "testes" / "teste5_temporal_mesmo_poco" / "divisao_temporal.csv")  # a MESMA divisão temporal do teste 5
papel = dict(zip(div["arquivo"], div["papel"]))  # arquivo -> treino ou teste
dados_B = pd.concat([treino_orig, valid_orig], ignore_index=True)  # treino + validação originais
reais_B = dados_B[dados_B.origem == "REAL"]  # reais (têm data)
treino_B = pd.concat([reais_B[reais_B.arquivo.map(papel) == "treino"], dados_B[dados_B.origem == "SIMULADO"]])  # passado + simulado
teste_B = reais_B[reais_B.arquivo.map(papel) == "teste"]  # futuro
res_B = [{"versao": n, **metricas(teste_B["y"], treinar(treino_B, c).predict_proba(teste_B[c])[:, 1])} for n, c in V.items()]  # três versões
pd.DataFrame(res_B).round(3).to_csv(PASTA / "resultados_B_temporal.csv", index=False)  # salva
print("B pronto:\n", pd.DataFrame(res_B).round(3).set_index("versao").T.to_string(), flush=True)  # mostra


# -----------------------------------------------------------------------------
# BLOCO 6 — C) Teste 4 refeito: alarme falso em poço normal novo
# -----------------------------------------------------------------------------
slug_val = valid_orig[valid_orig["y"] == 1]  # slugging da validação (fora de todos os treinos)

def rodadas_C(versao, cols, extras, cenario):  # roda a rodada 0 e o "deixa um de fora" para um conjunto de poços extras
    """Devolve uma linha por poço novo com alarme falso e as métricas com o slugging da validação."""  # documentação
    linhas = []  # resultados
    pocos = sorted(extras["poco"].unique())  # poços extras deste cenário
    modelo0 = treinar(treino_orig, cols)  # rodada 0: sem poços extras no treino
    for rodada in ["0 (sem poços extras no treino)", "deixa um poço de fora"]:  # as duas rodadas
        for poco in pocos:  # cada poço novo
            if rodada.startswith("0"):  # rodada 0 usa o mesmo modelo para todos os poços
                m = modelo0  # modelo sem extras
            else:  # deixa um de fora: treina com os outros poços extras
                m = treinar(pd.concat([treino_orig[cols + ["y"]], extras[extras.poco != poco][cols + ["y"]]]), cols)  # treina
            normal = extras[extras.poco == poco]  # janelas normais do poço novo
            nota_n = m.predict_proba(normal[cols])[:, 1]  # probabilidade de slugging no normal novo
            n = min(len(normal), len(slug_val))  # mesmo número de janelas de cada classe
            rng = np.random.default_rng(SEMENTE)  # sorteio reprodutível
            i_n, i_s = rng.choice(len(normal), n, replace=False), rng.choice(len(slug_val), n, replace=False)  # sorteios
            y_b = np.r_[np.zeros(n), np.ones(n)]  # rótulos do teste com as duas classes
            nota_b = np.r_[nota_n[i_n], m.predict_proba(slug_val.iloc[i_s][cols])[:, 1]]  # probabilidades
            linhas.append({"cenario": cenario, "versao": versao, "rodada": rodada, "poco_novo": poco,  # identificação
                           "alarme_falso": float((nota_n >= 0.5).mean()),  # fração do normal novo com alarme
                           **{k: v for k, v in metricas(y_b, nota_b).items() if k in ("f1_slugging", "recall", "roc_auc")}})  # métricas
    return linhas  # devolve

res_C = []  # todas as linhas
for nome, cols in V.items():  # 30 e 12 features só têm os 4 poços com 3 sensores
    if nome.startswith("8"):  # a versão sem temperatura roda nos dois cenários
        res_C += rodadas_C(nome, cols, extras2[extras2.poco.isin(extras3.poco.unique())], "4 poços")  # mesmos 4 poços
        res_C += rodadas_C(nome, cols, extras2, "6 poços")  # os 6 poços
    else:  # versões com temperatura
        res_C += rodadas_C(nome, cols, extras3, "4 poços")  # 4 poços
    print(f"C: {nome} pronto", flush=True)  # andamento
tab_C = pd.DataFrame(res_C)  # tabela
tab_C.round(4).to_csv(PASTA / "resultados_C_normais_novos.csv", index=False)  # salva
resumo_C = tab_C.groupby(["cenario", "rodada", "versao"])[["alarme_falso", "f1_slugging", "roc_auc"]].mean().round(3)  # média entre poços
resumo_C.to_csv(PASTA / "resumo_C.csv")  # salva
print(resumo_C.to_string())  # mostra
print(tab_C.pivot_table(index="poco_novo", columns=["cenario", "rodada", "versao"], values="alarme_falso").round(3).T.to_string())  # por poço


# -----------------------------------------------------------------------------
# BLOCO 7 — Figura-resumo
# -----------------------------------------------------------------------------
cores = {"30 features": "#e76f51", "12 features (com temperatura)": "#e9c46a", "8 features (só pressões)": "#2a9d8f"}  # uma cor por versão
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(16, 4.8))  # três painéis
nomes = list(V)  # ordem das versões
a1.bar(range(3), [r["recall"] for r in res_A], color=[cores[n] for n in nomes])  # A: recall no poço novo
a1.set_title("(a) Slugging em poço novo: recall"); a1.set_ylim(0, 1.05)  # título e escala
a2.bar(range(3), [r["f1_slugging"] for r in res_B], color=[cores[n] for n in nomes])  # B: F1 no futuro
a2.set_title("(b) Futuro do mesmo poço: F1"); a2.set_ylim(0, 1.05)  # título e escala
dl = tab_C[tab_C.rodada == "deixa um poço de fora"].groupby(["versao", "cenario"])["alarme_falso"].mean()  # C: alarme falso médio
rot = [f"{v.split(' (')[0]}\n{c}" for v, c in dl.index]  # rótulos
a3.bar(range(len(dl)), dl.values, color=[cores[v] for v, _ in dl.index])  # barras
a3.set_xticks(range(len(dl))); a3.set_xticklabels(rot, fontsize=8)  # rótulos
a3.set_title("(c) Alarme falso em poço normal novo\n(deixa um poço de fora)"); a3.set_ylim(0, 1.05)  # título e escala
for ax in (a1, a2):  # rótulos das versões nos dois primeiros painéis
    ax.set_xticks(range(3)); ax.set_xticklabels([n.replace(" (", "\n(") for n in nomes], fontsize=8)  # nomes
fig.suptitle("Teste 6: 30 × 12 × 8 features (só pressões)", weight="bold")  # título
fig.tight_layout(); fig.savefig(PASTA / "figura_teste6.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
