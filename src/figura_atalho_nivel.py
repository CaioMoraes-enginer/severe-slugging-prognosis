# =============================================================================
# figura_atalho_nivel.py
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
# Mede o "atalho de nível" (Parte 5 do guia 2, 30/11/2026): quanto cada uma das
# 30 features separa normal de slugging SOZINHA, em treino, validação e teste,
# e dentro de um mesmo poço (WELL-00001), onde o poço não pode servir de pista.
#
# Medida usada: AUC da curva ROC de uma feature sozinha (0,5 = chute; 1,0 =
# separação perfeita). Como só interessa o quanto separa, e não o sentido,
# usamos max(AUC, 1 − AUC).
#
# Por que isso importa: na validação e no teste, todo normal vem do WELL-00001
# e todo slugging do WELL-00014. Uma feature de nível (por exemplo, a
# temperatura média) pode separar as classes só por reconhecer o poço. Isso é
# um "atalho" (shortcut): regra que vai bem no teste de sempre e falha em
# condição nova (Geirhos et al., 2020, seções 4.1 e 6.1).
#
# Saídas:
#   results/atalho_auc_por_feature.csv
#   results/reports/figs/atalho_auc_nivel_vs_oscilacao.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: monta caminhos de pasta sem se preocupar com barra do Windows
import pandas as pd  # pandas: tabelas (as features estão salvas em parquet)
import matplotlib  # matplotlib: biblioteca de gráficos
matplotlib.use("Agg")  # desenha direto em arquivo, sem abrir janela (roda em qualquer terminal)
import matplotlib.pyplot as plt  # interface de desenho do matplotlib
from sklearn.metrics import roc_auc_score  # função que calcula a AUC da curva ROC

RAIZ = Path(__file__).resolve().parents[1]  # pasta raiz do repositório (um nível acima de src/)
PASTA_FEAT = RAIZ / "data" / "processed" / "features_L1800_s60_30feat"  # onde estão as 30 features (notebook 04)
SAIDA_CSV = RAIZ / "results" / "atalho_auc_por_feature.csv"  # tabela com a AUC de cada feature
SAIDA_FIG = RAIZ / "results" / "reports" / "figs" / "atalho_auc_nivel_vs_oscilacao.png"  # figura para o texto

OSCILACAO = ["desvio", "assimetria", "curtose", "amplitude"]  # estatísticas de oscilação e forma (a ablação usa estas 4 × 3 = 12)


# -----------------------------------------------------------------------------
# BLOCO 2 — Carregar as features dos três conjuntos
# -----------------------------------------------------------------------------
conjuntos = {}  # dicionário que vai guardar uma tabela por conjunto
for nome in ["train", "val", "test"]:  # percorre treino, validação e teste
    conjuntos[nome] = pd.read_parquet(PASTA_FEAT / f"features_{nome}.parquet")  # lê o parquet salvo pelo notebook 04
features = list(conjuntos["train"].columns[:30])  # as 30 primeiras colunas são as features; o resto é rótulo e metadados


# -----------------------------------------------------------------------------
# BLOCO 3 — AUC de cada feature sozinha
# -----------------------------------------------------------------------------
def auc_sozinha(tabela, coluna):  # recebe uma tabela e o nome de uma feature
    """AUC de uma feature usada sozinha para separar y = 0 de y = 1, sem olhar o sentido."""  # documentação curta
    a = roc_auc_score(tabela["y"], tabela[coluna])  # AUC usando o valor da feature como "nota" de slugging
    return max(a, 1 - a)  # se a feature separa ao contrário (menor = slugging), vale o mesmo

poco1 = conjuntos["train"][conjuntos["train"]["poco"] == "WELL-00001"]  # treino só do WELL-00001: único poço real com as duas classes

linhas = []  # lista de linhas da tabela final
for f in features:  # percorre as 30 features
    estat, sensor = f.split("__")  # separa "desvio__P-TPT" em estatística ("desvio") e sensor ("P-TPT")
    linhas.append({  # monta a linha desta feature
        "feature": f,  # nome completo da coluna
        "estatistica": estat,  # só a estatística
        "sensor": sensor,  # só o sensor
        "grupo": "oscilação e forma" if estat in OSCILACAO else "nível",  # em qual grupo da ablação ela cai
        "auc_treino": auc_sozinha(conjuntos["train"], f),  # quanto separa no treino (mistura simulado e real)
        "auc_validacao": auc_sozinha(conjuntos["val"], f),  # quanto separa na validação (classe = poço)
        "auc_teste": auc_sozinha(conjuntos["test"], f),  # quanto separa no teste (classe = poço)
        "auc_dentro_WELL00001": auc_sozinha(poco1, f),  # quanto separa dentro de um poço só (sem a pista do poço)
    })  # fim da linha
tabela = pd.DataFrame(linhas).sort_values("auc_validacao", ascending=False)  # vira tabela, ordenada pela AUC na validação
SAIDA_CSV.parent.mkdir(parents=True, exist_ok=True)  # garante que a pasta results/ existe
tabela.round(3).to_csv(SAIDA_CSV, index=False)  # salva com 3 casas decimais
print(tabela.round(3).to_string(index=False))  # mostra no terminal para conferência


# -----------------------------------------------------------------------------
# BLOCO 4 — Figura com dois painéis
# -----------------------------------------------------------------------------
cores = {"nível": "#e76f51", "oscilação e forma": "#2a9d8f"}  # laranja para nível, verde para oscilação (mesmas cores do relatório)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))  # uma linha, dois painéis lado a lado

# Painel (a): cada ponto é uma feature; eixo x = AUC no treino, eixo y = AUC na validação
for grupo, cor in cores.items():  # desenha um grupo de cada vez, para a legenda sair certa
    parte = tabela[tabela["grupo"] == grupo]  # só as features deste grupo
    ax1.scatter(parte["auc_treino"], parte["auc_validacao"], s=60, color=cor, label=grupo, alpha=.85, edgecolor="k")  # um ponto por feature
ax1.plot([.5, 1], [.5, 1], ls="--", color="gray", lw=1)  # diagonal: separa igual no treino e na validação
ax1.set_xlim(.48, 1.02)  # eixo x de pouco abaixo do chute (0,5) até 1
ax1.set_ylim(.48, 1.02)  # mesmo intervalo no eixo y, para a diagonal ficar a 45°
ax1.set_xlabel("AUC da feature sozinha no TREINO")  # rótulo do eixo x
ax1.set_ylabel("AUC da feature sozinha na VALIDAÇÃO")  # rótulo do eixo y
ax1.set_title("(a) Features de nível: inúteis no treino, perfeitas na validação")  # título do painel
ax1.annotate("nível da temperatura (T-JUS-CKP)\ne máximo/Q3 da P-TPT: atalho",  # texto que aponta o grupo suspeito (canto superior esquerdo)
             xy=(.57, .995), xytext=(.62, .86), fontsize=8.5, color="#b5452b",  # seta do texto até o aglomerado de pontos
             arrowprops=dict(arrowstyle="->", color="#b5452b"))  # formato e cor da seta
ax1.annotate("desvio e amplitude da P-TPT:\nseparam nos três conjuntos (física)",  # texto que aponta as features da física (canto superior direito)
             xy=(.975, .995), xytext=(.76, .57), fontsize=8.5, color="#1f7a6f",  # seta do texto até os dois pontos
             arrowprops=dict(arrowstyle="->", color="#1f7a6f"))  # formato e cor da seta
ax1.legend(loc="lower right")  # legenda no canto inferior direito
ax1.grid(alpha=.3)  # grade leve

# Painel (b): dentro do WELL-00001 (mesmo poço, normal e slugging), a pista do poço some
escolhidas = ["media__T-JUS-CKP", "q1__T-JUS-CKP", "media__P-TPT", "desvio__T-JUS-CKP", "desvio__P-TPT", "amplitude__P-TPT"]  # 3 de nível e 3 de oscilação
sub = tabela.set_index("feature").loc[escolhidas]  # pega só essas linhas, na ordem acima
ax2.barh(range(len(sub)), sub["auc_validacao"], color="lightgray", edgecolor="k", label="validação (classe = poço)")  # barra cinza: AUC na validação
ax2.barh(range(len(sub)), sub["auc_dentro_WELL00001"], height=.45, color=[cores[g] for g in sub["grupo"]], edgecolor="k", label="dentro do WELL-00001 (mesmo poço; cor = grupo)")  # barra colorida: AUC dentro do mesmo poço
ax2.set_yticks(range(len(sub)))  # uma marca por feature
ax2.set_yticklabels(sub.index)  # nome da feature em cada marca
ax2.axvline(.5, ls="--", color="gray", lw=1)  # linha do chute (AUC = 0,5)
ax2.set_xlim(.45, 1.02)  # mesmo começo do painel (a)
ax2.set_xlabel("AUC da feature sozinha")  # rótulo do eixo x
ax2.set_title("(b) No mesmo poço, só a oscilação da pressão continua separando")  # título do painel
ax2.legend(loc="lower right", fontsize=8)  # legenda pequena
ax2.grid(alpha=.3, axis="x")  # grade só vertical

fig.suptitle("Atalho de nível: a temperatura reconhece o poço; a oscilação da P-TPT reconhece o slugging", fontsize=12, weight="bold")  # título geral
fig.text(.5, -.02, "Dados: 3W 2.0.0, janelas de 30 min, 30 features (notebook 04). WELL-00001 tem só 1 arquivo de slugging (330 janelas), todas no treino.", ha="center", fontsize=8, color="#555")  # nota de rodapé com a limitação
fig.tight_layout()  # ajusta margens para nada ficar cortado
SAIDA_FIG.parent.mkdir(parents=True, exist_ok=True)  # garante que a pasta de figuras existe
fig.savefig(SAIDA_FIG, dpi=200, bbox_inches="tight")  # salva em alta resolução
print("figura salva em", SAIDA_FIG)  # avisa onde ficou
