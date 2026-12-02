# =============================================================================
# xgboost_passo2.py
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
# Passo 2 da modelagem: XGBoost com as 30 features e com as 12 de oscilação e
# forma (ablação do atalho de nível), UMA vez cada, medidos na validação real.
# O teste não é tocado (é usado uma vez só, no fim).
#
# Hiperparâmetros (decisão do Caio, 30/11/2026): padrões ótimos do XGBoost para
# AUC de Probst, Boulesteix e Bischl (2019), Tabela 3, p. 15. Vêm de 38 conjuntos
# de fora, então não gastam a nossa validação (Cawley e Talbot, 2010, p. 2102).
#
# Peso das classes: scale_pos_weight = negativos / positivos do treino, que faz
# as duas classes pesarem igual (Johnson e Khoshgoftaar, 2019, p. 8;
# Moreno-Torres et al., 2012, p. 523).
#
# Saída: results/xgboost_passo2.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
import time  # time: mede quanto tempo cada treino leva (para planejar o bootstrap)
from pathlib import Path  # Path: monta caminhos de pasta sem se preocupar com barra do Windows
import pandas as pd  # pandas: tabelas (as features estão salvas em parquet)
import xgboost as xgb  # XGBoost: o modelo de árvores com reforço (boosting)
from sklearn.metrics import (f1_score, precision_score, recall_score,  # métricas de decisão (dependem do limiar)
                             average_precision_score, roc_auc_score, confusion_matrix)  # métricas de separação e a matriz de confusão

RAIZ = Path(__file__).resolve().parents[1]  # pasta raiz do repositório (um nível acima de src/)
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # onde estão as 30 features (notebook 04)
SAIDA_CSV = RAIZ / "results" / "xgboost_passo2.csv"  # tabela com o resultado deste passo
SEMENTE = 42  # semente fixa, a mesma do split, para o resultado ser reproduzível
OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # as 4 estatísticas de oscilação e forma (12 features = 4 × 3 sensores)

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    SAIDA_CSV = SAIDA_CSV.with_name("xgboost_passo2_sem_primeira_hora.csv")  # resultado com outro nome

# --- Variante "split v2": poços normais extras por poço inteiro, sem a 1ª hora (decisão de 01/12/2026) ---
SPLITV2 = "--split-v2" in sys.argv  # True quando rodado com --split-v2
if SPLITV2:  # usa as tabelas de src/split_v2_pocos_extras.py
    PASTA_FEAT = PASTA_FEAT.with_name("features_L1800_s60_30feat_v2")  # treino, validação e teste com os poços extras
    SAIDA_CSV = SAIDA_CSV.with_name("xgboost_passo2_split_v2.csv")  # resultado com outro nome



# -----------------------------------------------------------------------------
# BLOCO 2 — Carregar treino e validação
# -----------------------------------------------------------------------------
treino = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # 79.021 janelas de treino (simulado + real)
valid = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # 2.918 janelas de validação (só poços reais)
todas = list(treino.columns[:30])  # as 30 features (as primeiras colunas; o resto é rótulo e metadados)
so_oscilacao = [f for f in todas if f.split("__")[0] in OSCILACAO]  # só as 12 de oscilação e forma
conjuntos_de_features = {"30 features": todas, "12 features (oscilação)": so_oscilacao}  # as duas versões do modelo
y_tr, y_va = treino["y"], valid["y"]  # rótulos (y = 1 é slugging)

negativos, positivos = (y_tr == 0).sum(), (y_tr == 1).sum()  # quantas janelas normais e de slugging há no treino
peso = negativos / positivos  # scale_pos_weight: faz as duas classes somarem o mesmo peso no treino
print(f"treino: {negativos} normais, {positivos} slugging -> scale_pos_weight = {peso:.4f}")  # mostra o peso usado


# -----------------------------------------------------------------------------
# BLOCO 3 — Hiperparâmetros: padrões ótimos para AUC (Probst et al., 2019, Tabela 3, p. 15)
# -----------------------------------------------------------------------------
PROBST_AUC = dict(  # nomes do Python à esquerda; entre parênteses, o nome no artigo (pacote do R)
    n_estimators=4168,        # número de árvores (nrounds)
    learning_rate=0.018,      # taxa de aprendizado (eta)
    subsample=0.839,          # fração das janelas sorteada para cada árvore (subsample)
    booster="gbtree",         # tipo de reforço: árvores (booster)
    max_depth=13,             # profundidade máxima de cada árvore (max_depth)
    min_child_weight=2.06,    # peso mínimo numa folha (min_child_weight)
    colsample_bytree=0.752,   # fração das features sorteada para cada árvore (colsample_bytree)
    colsample_bylevel=0.585,  # fração das features sorteada para cada nível da árvore (colsample_bylevel)
    reg_lambda=0.982,         # regularização L2 dos pesos das folhas (lambda)
    reg_alpha=1.113,          # regularização L1 dos pesos das folhas (alpha)
)  # fim dos hiperparâmetros do Probst


# -----------------------------------------------------------------------------
# BLOCO 4 — Treinar e medir as duas versões
# -----------------------------------------------------------------------------
linhas = []  # lista que vai virar a tabela final
for nome, cols in conjuntos_de_features.items():  # roda a versão de 30 e depois a de 12
    modelo = xgb.XGBClassifier(  # cria o classificador
        **PROBST_AUC,              # os hiperparâmetros do Probst
        scale_pos_weight=peso,     # o peso das classes
        tree_method="hist",        # algoritmo de histograma (o usado na GPU)
        device="cuda",             # treina na placa de vídeo (RTX 4070)
        random_state=SEMENTE,      # semente para os sorteios internos (subsample e colsample)
        eval_metric="aucpr",       # métrica interna de acompanhamento (não muda o treino)
    )  # fim da criação
    inicio = time.time()  # marca o início do treino
    modelo.fit(treino[cols], y_tr)  # treina só com o treino; a validação não entra aqui
    duracao = time.time() - inicio  # quanto o treino levou, em segundos
    nota = modelo.predict_proba(valid[cols])[:, 1]  # probabilidade de slugging para cada janela da validação
    prev = (nota >= 0.5).astype(int)  # decisão com o limiar padrão de 0,5
    tn, fp, fn, tp = confusion_matrix(y_va, prev).ravel()  # matriz de confusão: acertos e erros de cada tipo
    linhas.append({  # guarda o resultado desta versão
        "modelo": nome,  # 30 ou 12 features
        "f1_slugging": f1_score(y_va, prev, pos_label=1),  # F1 só da classe slugging
        "f1_macro": f1_score(y_va, prev, average="macro"),  # média simples do F1 das duas classes
        "f1_micro": f1_score(y_va, prev, average="micro"),  # F1 contando tudo junto (= acurácia aqui)
        "pr_auc": average_precision_score(y_va, nota),  # separação das classes pela curva precisão × recall
        "roc_auc": roc_auc_score(y_va, nota),  # separação pela curva ROC (para comparar com a Parte 5 e o Probst)
        "precisao": precision_score(y_va, prev),  # dos alertas, quantos eram slugging
        "recall": recall_score(y_va, prev),  # dos slugging, quantos foram avisados
        "VN": tn, "FP": fp, "FN": fn, "VP": tp,  # verdadeiros negativos, falsos positivos, falsos negativos, verdadeiros positivos
        "segundos_treino": round(duracao, 1),  # tempo de treino (base para estimar as 2.000 rodadas do bootstrap)
    })  # fim da linha
    print(f"{nome}: treino em {duracao:.1f} s")  # avisa o andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Salvar e mostrar
# -----------------------------------------------------------------------------
tabela = pd.DataFrame(linhas).round(3)  # junta as duas versões, com 3 casas decimais
SAIDA_CSV.parent.mkdir(parents=True, exist_ok=True)  # garante que a pasta results/ existe
tabela.to_csv(SAIDA_CSV, index=False)  # salva a tabela
print(tabela.T.to_string())  # mostra transposta (uma coluna por modelo) para ler melhor no terminal
