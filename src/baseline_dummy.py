# =============================================================================
# baseline_dummy.py
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
# Passo 1 da modelagem: o modelo "burro" (dummy), que não olha os sensores.
# Ele dá o PISO: qualquer modelo de verdade (XGBoost, LSTM) precisa passar bem
# dele, senão não aprendeu nada.
#   Rolim (2024), p. 40: o Dummy faz previsões triviais (classe majoritária,
#   aleatória) e serve de comparação.
#
# Duas estratégias (as do DummyClassifier do scikit-learn):
#   - "most_frequent": responde sempre a classe mais comum do TREINO;
#   - "stratified": sorteia a resposta na proporção das classes do TREINO.
#     Como é sorteio, repetimos com 100 sementes e reportamos média e desvio.
#
# Métricas (as combinadas na Fase 4, guia 4): F1 da classe slugging, F1 macro,
# F1 micro, PR-AUC (precisão média), precisão e recall. Medidas só na
# VALIDAÇÃO; o teste não é tocado (é usado uma vez só, no fim).
#
# Saída: results/baseline_dummy.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: monta caminhos de pasta sem se preocupar com barra do Windows
import numpy as np  # NumPy: contas com vetores (média e desvio das 100 sementes)
import pandas as pd  # pandas: tabelas (as features estão salvas em parquet)
from sklearn.dummy import DummyClassifier  # o classificador "burro" do scikit-learn
from sklearn.metrics import f1_score, precision_score, recall_score, average_precision_score  # as métricas combinadas

RAIZ = Path(__file__).resolve().parents[1]  # pasta raiz do repositório (um nível acima de src/)
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # onde estão as 30 features (notebook 04)
SAIDA_CSV = RAIZ / "results" / "baseline_dummy.csv"  # tabela com o resultado do dummy
N_SEMENTES = 100  # quantas vezes repetimos o sorteio da estratégia "stratified"

# --- Variante "sem a primeira hora Desconhecida" (Vargas et al., 2026, p. 5; Vargas et al., 2019, p. 6) ---
import sys  # sys: lê a opção da linha de comando
SEM1H = "--sem-primeira-hora" in sys.argv  # True quando o script é rodado com --sem-primeira-hora
if SEM1H:  # usa as tabelas filtradas por src/filtrar_primeira_hora.py
    PASTA_FEAT = PASTA_FEAT.with_name(PASTA_FEAT.name + "_sem1h")  # features sem as janelas da primeira hora
    SAIDA_CSV = SAIDA_CSV.with_name("baseline_dummy_sem_primeira_hora.csv")  # resultado com outro nome

# --- Variante "split v2": poços normais extras por poço inteiro, sem a 1ª hora (decisão de 01/12/2026) ---
SPLITV2 = "--split-v2" in sys.argv  # True quando rodado com --split-v2
if SPLITV2:  # usa as tabelas de src/split_v2_pocos_extras.py
    PASTA_FEAT = PASTA_FEAT.with_name("features_L1800_s60_30feat_v2")  # treino, validação e teste com os poços extras
    SAIDA_CSV = SAIDA_CSV.with_name("baseline_dummy_split_v2.csv")  # resultado com outro nome



# -----------------------------------------------------------------------------
# BLOCO 2 — Carregar treino e validação
# -----------------------------------------------------------------------------
treino = pd.read_parquet(PASTA_FEAT / "features_train.parquet")  # 79.021 janelas de treino
valid = pd.read_parquet(PASTA_FEAT / "features_val.parquet")  # 2.918 janelas de validação (só poços reais)
features = list(treino.columns[:30])  # as 30 primeiras colunas são as features (o dummy nem olha para elas)
X_tr, y_tr = treino[features], treino["y"]  # entradas e rótulo do treino (y = 1 é slugging)
X_va, y_va = valid[features], valid["y"]  # entradas e rótulo da validação
print(f"slugging no treino: {y_tr.mean():.1%} | na validação: {y_va.mean():.1%}")  # mostra a proporção de cada conjunto


# -----------------------------------------------------------------------------
# BLOCO 3 — Função que calcula todas as métricas de uma vez
# -----------------------------------------------------------------------------
def metricas(y_real, y_prev, nota):  # y_prev = classe prevista (0 ou 1); nota = "probabilidade" de slugging
    """Devolve um dicionário com as métricas combinadas na Fase 4."""  # documentação curta
    return {  # cada chave vira uma coluna da tabela
        "f1_slugging": f1_score(y_real, y_prev, pos_label=1, zero_division=0),  # F1 olhando só a classe slugging
        "f1_macro": f1_score(y_real, y_prev, average="macro", zero_division=0),  # média simples do F1 das duas classes
        "f1_micro": f1_score(y_real, y_prev, average="micro", zero_division=0),  # F1 contando todos os acertos juntos (= acurácia aqui)
        "pr_auc": average_precision_score(y_real, nota),  # área sob a curva precisão × recall (precisão média)
        "precisao": precision_score(y_real, y_prev, zero_division=0),  # dos alertas de slugging, quantos eram slugging
        "recall": recall_score(y_real, y_prev, zero_division=0),  # dos slugging reais, quantos foram avisados
    }  # fim do dicionário


# -----------------------------------------------------------------------------
# BLOCO 4 — Estratégia "most_frequent": sempre a classe mais comum do treino
# -----------------------------------------------------------------------------
linhas = []  # lista que vai virar a tabela final
dummy = DummyClassifier(strategy="most_frequent")  # cria o dummy que só repete a classe majoritária
dummy.fit(X_tr, y_tr)  # "treina": só descobre qual classe é a mais comum no treino
prev = dummy.predict(X_va)  # prevê a validação (vai dar a mesma classe para todas as janelas)
nota = dummy.predict_proba(X_va)[:, 1]  # "probabilidade" de slugging (constante em todas as janelas)
linhas.append({"estrategia": "most_frequent", **metricas(y_va, prev, nota), "desvio_f1_slugging": 0.0})  # guarda (sem sorteio, desvio zero)


# -----------------------------------------------------------------------------
# BLOCO 5 — Estratégia "stratified": sorteio na proporção do treino, 100 sementes
# -----------------------------------------------------------------------------
rodadas = []  # guarda as métricas de cada semente
for semente in range(N_SEMENTES):  # repete o sorteio 100 vezes, cada uma com uma semente diferente
    dummy = DummyClassifier(strategy="stratified", random_state=semente)  # dummy que sorteia a resposta
    dummy.fit(X_tr, y_tr)  # aprende só a proporção das classes no treino
    prev = dummy.predict(X_va)  # sorteia uma classe para cada janela da validação
    nota = dummy.predict_proba(X_va)[:, 1]  # a "probabilidade" também é sorteada (0 ou 1)
    rodadas.append(metricas(y_va, prev, nota))  # guarda as métricas desta semente
rodadas = pd.DataFrame(rodadas)  # vira tabela: uma linha por semente
linhas.append({"estrategia": f"stratified (média de {N_SEMENTES} sementes)", **rodadas.mean().to_dict(),  # média de cada métrica
               "desvio_f1_slugging": rodadas["f1_slugging"].std()})  # quanto o F1 de slugging balança entre sementes


# -----------------------------------------------------------------------------
# BLOCO 6 — Referência de PR-AUC e salvar
# -----------------------------------------------------------------------------
print(f"PR-AUC de quem chuta sem informação = proporção de slugging na validação = {y_va.mean():.3f}")  # piso teórico da PR-AUC (Saito e Rehmsmeier, 2015)
tabela = pd.DataFrame(linhas).round(3)  # junta as duas estratégias, com 3 casas decimais
SAIDA_CSV.parent.mkdir(parents=True, exist_ok=True)  # garante que a pasta results/ existe
tabela.to_csv(SAIDA_CSV, index=False)  # salva a tabela
print(tabela.to_string(index=False))  # mostra no terminal para conferência
