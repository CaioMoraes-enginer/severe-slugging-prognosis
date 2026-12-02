# =============================================================================
# teste2.py — Teste 2: o simulado ajuda ou atrapalha a reconhecer o slugging real?
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Base: benchmark "Impacto dos simulados" de Vargas et al. (2019, seção 4.1, p. 7),
# adaptado para a classe 3 (que tem real e simulado, mas não desenhado):
#   Regra 3: "deixar uma instância real de fora" por rodada; nº de rodadas = nº de
#            instâncias reais; em cada rodada, pipelines com treinos diferentes e
#            EXATAMENTE o mesmo teste (a instância deixada de fora), com o mesmo
#            número de amostras de cada rótulo.
#   Regra 4: precisão, recall e F1 em cada rodada; média e desvio entre rodadas;
#            F1 médio como métrica principal.
#
# Adaptação necessária (registrada no README): as instâncias reais de slugging
# não têm período normal, então o lado normal do teste vem de arquivos normais
# do WELL-00001 que ficam fora de TODOS os treinos (os 13 da validação), sorteados
# no mesmo número das janelas de slugging da rodada.
#
# Pipelines (os números seguem Vargas et al., 2019, p. 7):
#   P1 = só real:       normais do WELL-00001 + slugging real (menos o deixado de fora)
#   P2 = só simulado:   normais do WELL-00001 + slugging simulado
#   P4 = real + simul.: normais do WELL-00001 + slugging real (menos o de fora) + simulado
#
# O teste oficial (features_test.parquet) NÃO é tocado.
# Saídas (nesta pasta): resultados_por_rodada.csv, resumo.csv, figura_teste2.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas, caminhos e hiperparâmetros
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos de pasta
import numpy as np  # NumPy: contas com vetores
import pandas as pd  # pandas: tabelas
import matplotlib  # matplotlib: gráficos
matplotlib.use("Agg")  # desenha em arquivo, sem abrir janela
import matplotlib.pyplot as plt  # interface de desenho
import xgboost as xgb  # XGBoost
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score  # métricas da Regra 4 (+ ROC-AUC)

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
# BLOCO 2 — Separar os blocos de dados
# -----------------------------------------------------------------------------
treino_orig = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # treino original
valid_orig = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # validação original
dados = pd.concat([treino_orig, valid_orig], ignore_index=True)  # treino + validação (o teste oficial fica de fora)

normais_treino = treino_orig[treino_orig["y"] == 0]  # normais do WELL-00001 usados em TODOS os treinos
normais_teste = valid_orig[valid_orig["y"] == 0]  # normais do WELL-00001 reservados só para teste (13 arquivos)
slug_real = dados[(dados["y"] == 1) & (dados["origem"] == "REAL")]  # slugging real (WELL-00014 e WELL-00001)
slug_sim = dados[(dados["y"] == 1) & (dados["origem"] == "SIMULADO")]  # slugging simulado (OLGA)
arquivos_reais = sorted(slug_real["arquivo"].unique())  # uma rodada por arquivo real de slugging
print(f"rodadas: {len(arquivos_reais)} | normais treino: {len(normais_treino)} | normais teste: {len(normais_teste)} | "  # mostra o tamanho de cada bloco de dados
      f"slug real: {len(slug_real)} | slug simulado: {len(slug_sim)}")  # tamanhos

todas = list(dados.columns[:30])  # as 30 features
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # as 12 de oscilação
versoes = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # as duas versões


# -----------------------------------------------------------------------------
# BLOCO 3 — Funções: treinar um modelo e medir uma rodada
# -----------------------------------------------------------------------------
def treinar(tabela, cols):  # recebe a tabela de treino e as colunas
    """Treina o XGBoost com o peso que equilibra as classes deste treino."""  # documentação
    y = tabela["y"]  # rótulos
    peso = (y == 0).sum() / (y == 1).sum()  # scale_pos_weight = negativos / positivos
    m = xgb.XGBClassifier(**PROBST_AUC, scale_pos_weight=peso, tree_method="hist",  # mesmo modelo dos outros testes
                          device="cuda", random_state=SEMENTE)  # GPU e semente
    return m.fit(tabela[cols], y)  # treina e devolve o modelo


def medir(modelo, teste, cols):  # mede um modelo num teste
    """Precisão, recall e F1 (Regra 4 de Vargas) e ROC-AUC, com limiar 0,5."""  # documentação
    nota = modelo.predict_proba(teste[cols])[:, 1]  # probabilidade de slugging
    prev = (nota >= 0.5).astype(int)  # decisão
    y = teste["y"]  # rótulos verdadeiros
    return {"f1": f1_score(y, prev, zero_division=0), "precisao": precision_score(y, prev, zero_division=0),  # F1 e precisão
            "recall": recall_score(y, prev, zero_division=0), "roc_auc": roc_auc_score(y, nota)}  # recall e ROC-AUC


# -----------------------------------------------------------------------------
# BLOCO 4 — P2 (só simulado) não depende da rodada: treina uma vez por versão
# -----------------------------------------------------------------------------
treino_p2 = pd.concat([normais_treino, slug_sim])  # normais reais + slugging simulado
modelos_p2 = {nome: treinar(treino_p2, cols) for nome, cols in versoes.items()}  # um modelo P2 por versão
print("P2 treinado")  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — As rodadas: deixar um arquivo real de slugging de fora
# -----------------------------------------------------------------------------
sorteio = np.random.default_rng(SEMENTE)  # gerador de números aleatórios com semente fixa
linhas = []  # resultados por rodada
for r, arq in enumerate(arquivos_reais, start=1):  # uma rodada por arquivo real
    slug_fora = slug_real[slug_real["arquivo"] == arq]  # as janelas do arquivo deixado de fora
    n = min(len(slug_fora), len(normais_teste))  # mesmo número de janelas de cada rótulo (Regra 3)
    teste = pd.concat([slug_fora.sample(n, random_state=SEMENTE),  # n janelas de slugging do arquivo de fora
                       normais_teste.sample(n, random_state=int(sorteio.integers(1e9)))])  # n janelas normais sorteadas
    slug_real_resto = slug_real[slug_real["arquivo"] != arq]  # o slugging real que pode treinar nesta rodada
    treinos = {"P1 só real": pd.concat([normais_treino, slug_real_resto]),  # pipeline 1
               "P4 real + simulado": pd.concat([normais_treino, slug_real_resto, slug_sim])}  # pipeline 4
    for nome, cols in versoes.items():  # para cada versão
        for pipe, tab in treinos.items():  # P1 e P4 treinam de novo a cada rodada
            assert arq not in set(tab["arquivo"])  # garante que o arquivo de fora não está no treino
            linhas.append({"rodada": r, "arquivo_fora": arq, "poco_fora": slug_fora["poco"].iloc[0],  # identificação
                           "janelas_por_rotulo": n, "versao": nome, "pipeline": pipe,  # identificação
                           **medir(treinar(tab, cols), teste, cols)})  # treina e mede
        linhas.append({"rodada": r, "arquivo_fora": arq, "poco_fora": slug_fora["poco"].iloc[0],  # P2 usa o modelo único
                       "janelas_por_rotulo": n, "versao": nome, "pipeline": "P2 só simulado",  # identificação
                       **medir(modelos_p2[nome], teste, cols)})  # só mede
    print(f"rodada {r}/{len(arquivos_reais)} ({arq}) pronta", flush=True)  # andamento


# -----------------------------------------------------------------------------
# BLOCO 6 — Salvar: por rodada e resumo (média e desvio, Regra 4)
# -----------------------------------------------------------------------------
tab = pd.DataFrame(linhas)  # uma linha por rodada × versão × pipeline
tab.round(4).to_csv(PASTA / "resultados_por_rodada.csv", index=False)  # tudo
resumo = tab.groupby(["versao", "pipeline"])[["f1", "precisao", "recall", "roc_auc"]].agg(["mean", "std"]).round(3)  # média e desvio
resumo.to_csv(PASTA / "resumo.csv")  # salva o resumo
print(resumo.to_string())  # mostra
w1 = tab[tab["poco_fora"] == "WELL-00001"].pivot_table(index="pipeline", columns="versao", values=["f1", "recall"]).round(3)  # a rodada do poço novo
w1.to_csv(PASTA / "rodada_well00001.csv")  # salva à parte
print("\nrodada do WELL-00001 (poço sem outro slugging):\n", w1.to_string())  # mostra


# -----------------------------------------------------------------------------
# BLOCO 7 — Figura: F1 por rodada, para cada pipeline e versão
# -----------------------------------------------------------------------------
ordem = ["P1 só real", "P2 só simulado", "P4 real + simulado"]  # ordem dos pipelines no gráfico
fig, eixos = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)  # um painel por versão
for ax, nome in zip(eixos, versoes):  # para cada versão
    dados_graf = [tab[(tab.versao == nome) & (tab.pipeline == p)]["f1"].values for p in ordem]  # F1 das rodadas
    ax.boxplot(dados_graf, tick_labels=ordem)  # caixa por pipeline (Vargas et al., 2019: média e dispersão entre rodadas)
    for i, p in enumerate(ordem, start=1):  # marca a rodada do WELL-00001
        v = tab[(tab.versao == nome) & (tab.pipeline == p) & (tab.poco_fora == "WELL-00001")]["f1"]  # F1 dessa rodada
        ax.scatter([i], v, color="#e76f51", zorder=3, label="rodada WELL-00001" if i == 1 else None)  # ponto laranja
    ax.set_title(nome)  # título
    ax.set_ylabel("F1 por rodada")  # eixo y
    ax.legend(fontsize=8, loc="lower left")  # legenda
fig.suptitle("Teste 2: impacto do simulado (Vargas et al., 2019, seção 4.1, adaptado à classe 3)", weight="bold")  # título
fig.tight_layout()  # margens
fig.savefig(PASTA / "figura_teste2.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
