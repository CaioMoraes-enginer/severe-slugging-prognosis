# =============================================================================
# figura_marco_rota.py — Evidências do MARCO da mudança de rota (30/11/2026)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# O marco: os dados do 3W só permitem RECONHECER o severe slugging em andamento,
# porque nenhuma instância da classe 3 tem período normal nem transitório antes
# do evento. O 3W foi rotulado para que o período transitório servisse de
# "pré-evento" para a classificação antecipada (Vargas et al., 2019, p. 5), mas
# a classe 3 não tem esse período. Daí a decisão (Caio, 30/11/2026) de duas camadas:
#   A) detecção precoce: reconhecer o slugging com 30 min de sinal, contra a
#      janela de 5 h usada pelos especialistas para confirmar (Vargas et al., 2019,
#      seção 2.3, Tabela 1, p. 4);
#   B) prognóstico: durante o slugging, prever quanto falta para o próximo pico
#      de pressão, aproveitando a periodicidade (Vargas et al., 2019, p. 3).
#
# Este script gera as evidências:
#   1. tabela: composição dos rótulos por classe (instâncias reais do 3W);
#   2. figura (a): uma instância com período pré-evento (outra classe) × uma da
#      classe 3, que é slugging do primeiro ao último segundo;
#   3. figura (b): os ciclos de pressão dentro do slugging (base da camada B);
#   4. figura (c): o teto da validação original × os testes de generalização.
# Saídas: results/marco_rotulos_por_classe.csv
#         results/reports/figs/marco_mudanca_de_rota.png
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
from scipy.signal import find_peaks  # detector de picos (para os ciclos)

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
BRUTO = RAIZ / "data" / "raw" / "3W" / "dataset"  # 3W bruto (uma pasta por classe, 0 a 9)
LIMPO = RAIZ / "data" / "interim" / "limpo" / "3"  # slugging limpo (Fase 2)
SAIDA_CSV = RAIZ / "results" / "marco_rotulos_por_classe.csv"  # tabela de rótulos
SAIDA_FIG = RAIZ / "results" / "reports" / "figs" / "marco_mudanca_de_rota.png"  # figura do marco
NOMES = {0: "normal", 1: "aumento abrupto de BSW", 2: "fechamento espúrio da DHSV", 3: "SEVERE SLUGGING",  # nomes das classes
         4: "instabilidade de fluxo", 5: "perda rápida de produtividade", 6: "restrição rápida no PCK",  # (Vargas et al., 2019, Tabela 2)
         7: "incrustação no PCK", 8: "hidrato na linha de produção", 9: "hidrato na linha de serviço"}  # classe 9 só no 3W 2.0


# -----------------------------------------------------------------------------
# BLOCO 2 — Composição dos rótulos por classe (só instâncias reais)
# -----------------------------------------------------------------------------
# Em cada instante, o 3W marca: 0 = normal, 100 + classe = transitório (pré-evento),
# classe = regime permanente do evento (Vargas et al., 2019, p. 5).
linhas = []  # uma linha por classe
for c in range(10):  # classes 0 a 9
    arquivos = [f for f in sorted((BRUTO / str(c)).glob("WELL-*.parquet"))]  # só reais
    tem_normal = tem_trans = 0  # contadores de instâncias com período normal e com transitório
    for f in arquivos:  # percorre as instâncias reais da classe
        rot = pd.read_parquet(f, columns=["class"])["class"].dropna().astype(int)  # rótulo de cada instante
        tem_normal += int((rot == 0).any()) if c != 0 else 0  # tem algum instante normal antes/junto do evento?
        tem_trans += int((rot == 100 + c).any()) if c != 0 else 0  # tem período transitório (pré-evento)?
    linhas.append({"classe": c, "evento": NOMES[c], "instancias_reais": len(arquivos),  # identificação
                   "com_periodo_normal": tem_normal, "com_periodo_transitorio": tem_trans})  # contagens
tab = pd.DataFrame(linhas)  # tabela
tab.to_csv(SAIDA_CSV, index=False)  # salva
print(tab.to_string(index=False))  # mostra


# -----------------------------------------------------------------------------
# BLOCO 3 — Escolher os exemplos para a figura (a)
# -----------------------------------------------------------------------------
def achar_exemplo(c):  # procura uma instância real da classe c com normal + transitório + permanente
    """Devolve (arquivo, tabela) de uma instância real da classe c com os três períodos."""  # documentação
    for f in sorted((BRUTO / str(c)).glob("WELL-*.parquet")):  # percorre os reais
        d = pd.read_parquet(f, columns=["P-TPT", "class"])  # pressão e rótulo
        r = d["class"].dropna().astype(int)  # rótulos
        if (r == 0).any() and (r == 100 + c).any() and (r == c).any() and d["P-TPT"].notna().mean() > 0.9:  # os três períodos e P-TPT boa
            return f, d  # achou
    return None, None  # não achou

classe_pre = next(c for c in [8, 6, 5, 1, 2] if achar_exemplo(c)[0] is not None)  # uma classe que tenha exemplo com pré-evento
arq_pre, d_pre = achar_exemplo(classe_pre)  # o exemplo dessa classe
arq_slug = sorted((BRUTO / "3").glob("WELL-00014_*.parquet"))[5]  # um slugging real do WELL-00014
d_slug = pd.read_parquet(arq_slug, columns=["P-TPT", "class"])  # pressão e rótulo


# -----------------------------------------------------------------------------
# BLOCO 4 — Ciclos dentro do slugging (figura b), no arquivo limpo
# -----------------------------------------------------------------------------
p = pd.read_parquet(LIMPO / arq_slug.name, columns=["P-TPT"])["P-TPT"].interpolate(limit_area="inside").bfill().ffill()  # P-TPT limpa
suave = p.rolling(60, center=True, min_periods=1).mean().to_numpy()  # média móvel de 1 min (tira o ruído fino)
amp = np.percentile(suave, 95) - np.percentile(suave, 5)  # amplitude típica do arquivo
picos, _ = find_peaks(suave, distance=10 * 60, prominence=0.3 * amp)  # picos separados por pelo menos 10 min
periodos = np.diff(picos) / 60  # minutos entre picos consecutivos
print(f"exemplo de ciclos: {arq_slug.name}, {len(picos)} picos, períodos (min): {np.round(periodos, 1)}")  # mostra


# -----------------------------------------------------------------------------
# BLOCO 5 — Resultados do teto × generalização (figura c)
# -----------------------------------------------------------------------------
T = RAIZ / "testes"  # pasta dos testes
r_val = pd.read_csv(RAIZ / "results" / "xgboost_passo2.csv").set_index("modelo")["f1_slugging"]  # validação original (passo 2)
r_t1 = pd.read_csv(T / "teste1_poco_novo_well00001" / "resultados.csv").set_index("modelo")["recall"]  # teste 1
r_t4 = pd.read_csv(T / "teste4_pocos_normais_extras" / "resumo.csv", header=[0, 1], index_col=[0, 1])  # teste 4
af = r_t4[("alarme_falso", "mean")]  # alarme falso médio
barras = {  # o que vai no painel (c)
    "validação original\n(F1)": (r_val["30 features"], r_val["12 features (oscilação)"]),  # teto
    "poço novo, teste 1\n(recall)": (r_t1["30 features"], r_t1["12 features (oscilação)"]),  # generalização
    "normal novo, teste 4\n(1 − alarme falso)": (1 - af[("deixa um poço de fora", "30 features")],  # alarme falso
                                                1 - af[("deixa um poço de fora", "12 features (oscilação)")]),  # invertido: maior = melhor
}  # fim das barras


# -----------------------------------------------------------------------------
# BLOCO 6 — Desenhar a figura do marco
# -----------------------------------------------------------------------------
cores_rot = {"sem rótulo": "#adb5bd", "normal": "#2a9d8f", "transitório (pré-evento)": "#e9c46a", "evento": "#e76f51"}  # cores dos períodos
fig = plt.figure(figsize=(15, 9))  # figura grande
g = fig.add_gridspec(2, 2, height_ratios=[1, 1])  # 2 × 2
ax1, ax2 = fig.add_subplot(g[0, 0]), fig.add_subplot(g[0, 1])  # (a1) e (a2)
ax3, ax4 = fig.add_subplot(g[1, 0]), fig.add_subplot(g[1, 1])  # (b) e (c)

for ax, d, c, titulo in [(ax1, d_pre, classe_pre, f"(a1) classe {classe_pre} ({NOMES[classe_pre]}): tem o ANTES"),  # exemplo com pré-evento
                         (ax2, d_slug, 3, "(a2) classe 3 (severe slugging): só o DURANTE")]:  # slugging
    h = (np.arange(len(d)) / 3600)  # tempo em horas desde o início do arquivo
    ax.plot(h, d["P-TPT"] / 1e6, color="k", lw=.6)  # pressão no TPT em MPa
    r = d["class"].fillna(-1).astype(int).to_numpy()  # rótulo de cada instante; vazio no 3W vira -1 ("sem rótulo"), NÃO normal
    for valor, nome in [(-1, "sem rótulo"), (0, "normal"), (100 + c, "transitório (pré-evento)"), (c, "evento")]:  # os períodos
        m = r == valor  # instantes deste período
        if m.any():  # se existir
            ax.fill_between(h, 0, 1, where=m, transform=ax.get_xaxis_transform(), color=cores_rot[nome], alpha=.25, label=nome)  # pinta o fundo
    ax.set_title(titulo, fontsize=10); ax.set_xlabel("horas desde o início do arquivo"); ax.set_ylabel("P-TPT (MPa)")  # rótulos
    ax.legend(fontsize=8, loc="upper left")  # legenda

h = np.arange(len(suave)) / 3600  # horas
ax3.plot(h, suave / 1e6, color="#264653", lw=1)  # P-TPT suavizada
ax3.plot(h[picos], suave[picos] / 1e6, "v", color="#e76f51", ms=9, label="picos (próximo ciclo = alvo da camada B)")  # picos
for i in range(len(picos) - 1):  # anota o intervalo entre picos
    ax3.annotate(f"{periodos[i]:.0f} min", xy=((h[picos[i]] + h[picos[i + 1]]) / 2, suave[picos[i]] / 1e6), ha="center", fontsize=8)  # minutos
ax3.set_title(f"(b) ciclos de pressão dentro do slugging ({arq_slug.name[:10]})", fontsize=10)  # título
ax3.set_xlabel("horas"); ax3.set_ylabel("P-TPT suavizada (MPa)"); ax3.legend(fontsize=8)  # rótulos

x = np.arange(len(barras))  # posições
ax4.bar(x - .18, [v[0] for v in barras.values()], .36, color="#e76f51", label="30 features")  # 30
ax4.bar(x + .18, [v[1] for v in barras.values()], .36, color="#2a9d8f", label="12 features (oscilação)")  # 12
ax4.set_xticks(x); ax4.set_xticklabels(list(barras), fontsize=8); ax4.set_ylim(0, 1.08)  # eixos
ax4.set_title("(c) a validação original satura (classe = poço); os testes de poço novo separam", fontsize=10)  # título
ax4.legend(fontsize=8)  # legenda

fig.suptitle("Marco da Fase 4: o 3W só permite reconhecer o slugging em andamento → detecção precoce (A) + previsão do próximo ciclo (B)", weight="bold")  # título geral
fig.tight_layout()  # margens
SAIDA_FIG.parent.mkdir(parents=True, exist_ok=True)  # pasta
fig.savefig(SAIDA_FIG, dpi=180, bbox_inches="tight")  # salva
print("figura salva em", SAIDA_FIG)  # avisa
