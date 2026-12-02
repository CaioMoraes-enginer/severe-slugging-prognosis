# =============================================================================
# teste3.py — Teste 3: o modelo consegue adivinhar a ORIGEM da janela?
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Pergunta: as features carregam a "assinatura" da origem dos dados (real ou
# simulado)? Se um classificador acerta a origem muito acima do chute, as
# fontes têm diferenças sistemáticas que o modelo de slugging pode usar como
# atalho (Leinonen et al., 2024, p. 11, 14 e 16).
#
# Desenho:
#   - Só janelas de SLUGGING (y = 1), para a classe não atrapalhar: a única
#     diferença entre os grupos é a origem.
#   - Alvo novo: origem = 1 se SIMULADO, 0 se REAL.
#   - Dados: treino + validação originais (o teste oficial NÃO é tocado).
#   - Validação cruzada de 5 partes, separando por ARQUIVO inteiro e mantendo a
#     proporção de real e simulado em cada parte (Marins et al., 2021, p. 6;
#     Kapoor e Narayanan, 2023, L3.2).
#   - Duas versões: 30 features e 12 features (oscilação).
#   - Piso: chutar sempre a origem mais comum (Leinonen et al., 2024, p. 14).
#
# Saídas (nesta pasta): resultados.csv, importancia_30features.csv, figura_teste3.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos de pasta
import numpy as np  # NumPy: contas com vetores
import pandas as pd  # pandas: tabelas
import matplotlib  # matplotlib: gráficos
matplotlib.use("Agg")  # desenha em arquivo, sem abrir janela
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.model_selection import StratifiedGroupKFold  # partes separadas por grupo (arquivo) e com proporção mantida
from sklearn.metrics import roc_auc_score, accuracy_score, balanced_accuracy_score  # métricas

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # as 30 features
SEMENTE = 42  # semente fixa
OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação e forma

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    PASTA = PASTA / "sem_primeira_hora"  # resultados numa subpasta, sem apagar os originais
    PASTA.mkdir(exist_ok=True)  # cria a subpasta

PROBST_AUC = dict(  # mesmos hiperparâmetros dos outros testes (Probst et al., 2019, Tabela 3, p. 15)
    n_estimators=4168, learning_rate=0.018, subsample=0.839, booster="gbtree",  # nrounds, eta, subsample, booster
    max_depth=13, min_child_weight=2.06, colsample_bytree=0.752,  # max_depth, min_child_weight, colsample_bytree
    colsample_bylevel=0.585, reg_lambda=0.982, reg_alpha=1.113,  # colsample_bylevel, lambda, alpha
)  # fim dos hiperparâmetros


# -----------------------------------------------------------------------------
# BLOCO 2 — Dados: só slugging, com a origem como alvo
# -----------------------------------------------------------------------------
dados = pd.concat([pd.read_parquet(PASTA_FEAT / f"features_{n}.parquet") for n in ["train", "val"]],  # treino + validação
                  ignore_index=True)  # junta numa tabela só
slug = dados[dados["y"] == 1].reset_index(drop=True)  # só janelas de slugging
slug["simulado"] = (slug["origem"] == "SIMULADO").astype(int)  # alvo: 1 = simulado, 0 = real
print(f"janelas: {len(slug)} ({slug.simulado.sum()} simuladas em {slug[slug.simulado == 1].arquivo.nunique()} arquivos; "  # mostra quantas janelas e arquivos há de cada origem
      f"{(slug.simulado == 0).sum()} reais em {slug[slug.simulado == 0].arquivo.nunique()} arquivos)")  # tamanho

todas = list(dados.columns[:30])  # as 30 features
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # as 12 de oscilação
versoes = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # as duas versões


# -----------------------------------------------------------------------------
# BLOCO 3 — Validação cruzada por arquivo
# -----------------------------------------------------------------------------
partes = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMENTE)  # 5 partes, arquivo inteiro numa parte só
y = slug["simulado"].values  # alvo
grupos = slug["arquivo"].values  # o grupo é o arquivo
linhas = []  # resultados por parte
importancias = []  # importância das features (versão de 30)

for nome, cols in versoes.items():  # para cada versão
    for k, (i_tr, i_te) in enumerate(partes.split(slug, y, grupos)):  # para cada uma das 5 partes
        assert set(grupos[i_tr]).isdisjoint(set(grupos[i_te]))  # garante: nenhum arquivo dos dois lados
        y_tr, y_te = y[i_tr], y[i_te]  # alvos de treino e teste desta parte
        peso = (y_tr == 0).sum() / (y_tr == 1).sum()  # equilibra real e simulado no treino
        modelo = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo
                                   device="cuda", random_state=SEMENTE)  # GPU e semente
        modelo.fit(slug.loc[i_tr, cols], y_tr)  # treina a adivinhar a origem
        nota = modelo.predict_proba(slug.loc[i_te, cols])[:, 1]  # probabilidade de ser simulado
        prev = (nota >= 0.5).astype(int)  # decisão
        piso = max(y_te.mean(), 1 - y_te.mean())  # acurácia de quem chuta sempre a origem mais comum
        linhas.append({"modelo": nome, "parte": k + 1,  # identificação
                       "roc_auc": roc_auc_score(y_te, nota),  # separação (0,5 = chute)
                       "acuracia": accuracy_score(y_te, prev),  # acerto bruto
                       "acuracia_piso": piso,  # acerto do chute
                       "acuracia_balanceada": balanced_accuracy_score(y_te, prev),  # média do acerto de real e de simulado (0,5 = chute)
                       "arquivos_reais_teste": len(set(grupos[i_te][y_te == 0])),  # quantos arquivos reais nesta parte
                       "arquivos_sim_teste": len(set(grupos[i_te][y_te == 1]))})  # quantos simulados nesta parte
        if nome == "30 features":  # guarda o que o modelo de 30 usou para adivinhar
            importancias.append(pd.Series(modelo.get_booster().get_score(importance_type="gain"), name=k))  # ganho por feature
    print(f"{nome}: pronto")  # andamento


# -----------------------------------------------------------------------------
# BLOCO 4 — Salvar e resumir
# -----------------------------------------------------------------------------
tab = pd.DataFrame(linhas)  # uma linha por parte
tab.round(3).to_csv(PASTA / "resultados.csv", index=False)  # resultados por parte
resumo = tab.groupby("modelo")[["roc_auc", "acuracia", "acuracia_piso", "acuracia_balanceada"]].agg(["mean", "std"]).round(3)  # média e desvio entre partes
print(resumo.to_string())  # mostra
imp = pd.concat(importancias, axis=1).mean(axis=1).sort_values(ascending=False)  # ganho médio por feature
(imp / imp.sum()).round(4).rename("fracao_do_ganho").to_csv(PASTA / "importancia_30features.csv")  # salva a fração do ganho
print((imp / imp.sum()).head(8).round(3).to_string())  # as 8 que mais pesam


# -----------------------------------------------------------------------------
# BLOCO 5 — Figura
# -----------------------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))  # dois painéis
for i, (nome, g) in enumerate(tab.groupby("modelo", sort=False)):  # pontos de cada versão
    a1.scatter([i] * len(g), g["acuracia_balanceada"], s=50, label=nome)  # uma bolinha por parte
a1.axhline(0.5, ls="--", color="gray", lw=1)  # linha do chute
a1.set_xticks([0, 1]); a1.set_xticklabels(list(versoes))  # rótulos do eixo x
a1.set_ylim(0.4, 1.02)  # escala
a1.set_ylabel("acurácia balanceada (0,5 = chute)")  # eixo y
a1.set_title("(a) Adivinhar se a janela de slugging é real ou simulada")  # título
top = (imp / imp.sum()).head(10)[::-1]  # as 10 features que mais pesam
a2.barh(range(len(top)), top.values, color=["#2a9d8f" if f.split("__")[0] in OSCILACAO else "#e76f51" for f in top.index])  # verde = oscilação, laranja = nível
a2.set_yticks(range(len(top))); a2.set_yticklabels(top.index, fontsize=8)  # nomes
a2.set_xlabel("fração do ganho no modelo de 30 features")  # eixo x
a2.set_title("(b) O que o modelo de 30 usa para reconhecer a origem")  # título
fig.suptitle("Teste 3: as features carregam a assinatura da origem?", weight="bold")  # título geral
fig.tight_layout()  # margens
fig.savefig(PASTA / "figura_teste3.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
