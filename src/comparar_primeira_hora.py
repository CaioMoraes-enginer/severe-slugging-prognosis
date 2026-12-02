# =============================================================================
# comparar_primeira_hora.py — Antes × depois de tirar a primeira hora Desconhecida
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Junta, lado a lado, as métricas principais de todos os experimentos rodados
# COM as janelas da primeira hora (original) e SEM elas (opção --sem-primeira-hora,
# tabelas de src/filtrar_primeira_hora.py). Nada é escolhido aqui: é só a
# comparação, para mostrar o efeito do rótulo Desconhecido (Vargas et al., 2026, p. 5).
#
# Saídas: results/comparacao_primeira_hora.csv
#         results/reports/figs/rotulo_antes_depois_primeira_hora.png
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import pandas as pd  # pandas
import matplotlib  # gráficos
matplotlib.use("Agg")  # desenha em arquivo
import matplotlib.pyplot as plt  # interface de desenho

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
R, T = RAIZ / "results", RAIZ / "testes"  # pastas de resultados e de testes
SUB = "sem_primeira_hora"  # subpasta das rodadas sem a primeira hora
V30, V12 = "30 features", "12 features (oscilação)"  # nomes das versões nos csv


# -----------------------------------------------------------------------------
# BLOCO 2 — Funções de leitura (uma métrica de cada experimento, antes e depois)
# -----------------------------------------------------------------------------
def par(caminho, chave_col, chave, metrica, sub_no_nome=None):  # lê antes e depois de uma tabela simples
    """Devolve (antes, depois) da métrica na linha em que chave_col == chave."""  # documentação
    antes = pd.read_csv(caminho)  # tabela original
    depois_path = (caminho.with_name(sub_no_nome) if sub_no_nome else caminho.parent / SUB / caminho.name)  # tabela sem a 1ª hora
    depois = pd.read_csv(depois_path)  # tabela nova
    pega = lambda t: float(t.loc[t[chave_col] == chave, metrica].iloc[0])  # valor da linha pedida
    return pega(antes), pega(depois)  # os dois valores

linhas = []  # tabela final
def add(teste, metrica, versao, valores, melhor="maior"):  # acrescenta uma linha
    linhas.append({"experimento": teste, "metrica": metrica, "versao": versao,  # identificação
                   "antes": round(valores[0], 3), "depois": round(valores[1], 3),  # os dois valores
                   "melhor_quando": melhor})  # para ler a direção


# -----------------------------------------------------------------------------
# BLOCO 3 — Coletar
# -----------------------------------------------------------------------------
for v in (V30, V12):  # validação original (passo 2)
    add("validação original (passo 2)", "F1 slugging", v,  # validação original: antes e depois, para cada versão
        par(R / "xgboost_passo2.csv", "modelo", v, "f1_slugging", "xgboost_passo2_sem_primeira_hora.csv"))  # F1
add("validação original (passo 2)", "F1 slugging", "dummy",  # piso do dummy, antes e depois
    par(R / "baseline_dummy.csv", "estrategia", "most_frequent", "f1_slugging", "baseline_dummy_sem_primeira_hora.csv"))  # piso
for v in (V30, V12):  # teste 1
    add("teste 1: poço novo", "recall", v, par(T / "teste1_poco_novo_well00001" / "resultados.csv", "modelo", v, "recall"))  # recall
    add("teste 1: poço novo", "ROC-AUC", v, par(T / "teste1_poco_novo_well00001" / "resultados.csv", "modelo", v, "roc_auc"))  # separação
for v in (V30, V12):  # teste 5
    add("teste 5: futuro do mesmo poço", "F1 slugging", v, par(T / "teste5_temporal_mesmo_poco" / "resultados.csv", "modelo", v, "f1_slugging"))  # F1
for v in (V30, V12):  # teste 3 (média das 5 partes)
    a = pd.read_csv(T / "teste3_adivinhar_a_origem" / "resultados.csv"); d = pd.read_csv(T / "teste3_adivinhar_a_origem" / SUB / "resultados.csv")  # as duas tabelas
    add("teste 3: adivinhar a origem", "acurácia balanceada", v,  # acurácia balanceada média das 5 partes, antes e depois
        (a[a.modelo == v].acuracia_balanceada.mean(), d[d.modelo == v].acuracia_balanceada.mean()), "menor = origem menos reconhecível")  # média
for v in (V30, V12):  # teste 2: rodada do WELL-00001, pipelines P1 e P4
    a = pd.read_csv(T / "teste2_impacto_do_simulado" / "resultados_por_rodada.csv"); d = pd.read_csv(T / "teste2_impacto_do_simulado" / SUB / "resultados_por_rodada.csv")  # tabelas
    for pipe in ("P1 só real", "P4 real + simulado"):  # dois pipelines
        f = lambda t: float(t[(t.versao == v) & (t.pipeline == pipe) & (t.poco_fora == "WELL-00001")].f1.iloc[0])  # F1 da rodada do poço novo
        add(f"teste 2: poço novo ({pipe})", "F1", v, (f(a), f(d)))  # acrescenta
for v in (V30, V12):  # teste 4: alarme falso médio, deixando um poço de fora
    a = pd.read_csv(T / "teste4_pocos_normais_extras" / "resultados_por_poco.csv"); d = pd.read_csv(T / "teste4_pocos_normais_extras" / SUB / "resultados_por_poco.csv")  # tabelas
    f = lambda t: float(t[(t.versao == v) & (t.rodada == "deixa um poço de fora")].alarme_falso.mean())  # média entre poços
    add("teste 4: normal de poço novo", "alarme falso", v, (f(a), f(d)), "menor")  # acrescenta
a = pd.read_csv(T / "teste6_so_pressoes" / "resultados_A_poco_novo.csv"); d = pd.read_csv(T / "teste6_so_pressoes" / SUB / "resultados_A_poco_novo.csv")  # teste 6 (A)
for v in a.versao:  # três versões do teste 6
    add("teste 6: poço novo", "recall", v, (float(a[a.versao == v].recall.iloc[0]), float(d[d.versao == v].recall.iloc[0])))  # recall

tab = pd.DataFrame(linhas)  # tabela
tab["diferenca"] = (tab["depois"] - tab["antes"]).round(3)  # depois − antes
tab.to_csv(R / "comparacao_primeira_hora.csv", index=False)  # salva
print(tab.to_string(index=False))  # mostra


# -----------------------------------------------------------------------------
# BLOCO 4 — Figura: antes × depois para 30 e 12 features
# -----------------------------------------------------------------------------
sel = tab[tab["versao"].isin([V30, V12])].copy()  # só as duas versões principais
sel["rotulo"] = sel["experimento"] + "\n" + sel["metrica"]  # rótulo do eixo
rotulos = list(dict.fromkeys(sel["rotulo"]))  # ordem de aparição
fig, eixos = plt.subplots(1, 2, figsize=(15, 6), sharey=True)  # um painel por versão
for ax, v, cor in zip(eixos, (V30, V12), ("#e76f51", "#2a9d8f")):  # cada versão
    s = sel[sel.versao == v].set_index("rotulo").reindex(rotulos)  # valores na ordem
    y = range(len(rotulos))  # posições
    ax.barh([i + .2 for i in y], s["antes"], .4, color="#adb5bd", label="antes (com a 1ª hora)")  # antes
    ax.barh([i - .2 for i in y], s["depois"], .4, color=cor, label="depois (sem a 1ª hora)")  # depois
    ax.set_yticks(list(y)); ax.set_yticklabels(rotulos, fontsize=7)  # rótulos
    ax.set_xlim(0, 1.05); ax.set_title(v, fontsize=11); ax.legend(fontsize=8, loc="lower right")  # formatação
    ax.invert_yaxis()  # primeiro experimento em cima
fig.suptitle("Efeito de tirar a primeira hora Desconhecida (Vargas et al., 2026, p. 5) em todos os experimentos", weight="bold")  # título
fig.tight_layout(); fig.savefig(R / "reports" / "figs" / "rotulo_antes_depois_primeira_hora.png", dpi=180, bbox_inches="tight")  # salva
print("figura salva")  # avisa
