# =============================================================================
# preparar_dados_teste6.py — Teste 6, etapa 1: poços normais extras com SÓ as pressões
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# No teste 4, uma janela só entrava se os 3 sensores (P-MON-CKP, P-TPT e
# T-JUS-CKP) estivessem válidos, e 4 dos 8 poços normais extras caíram por não
# registrar a temperatura ou uma das pressões. Aqui a janela exige só as DUAS
# pressões (P-MON-CKP e P-TPT), o que traz de volta o WELL-00003 e o WELL-00019.
#
# Reaproveita os arquivos já limpos no teste 4 (data/interim/teste4_limpo/0/),
# que passaram pela limpeza da Fase 2 sem nenhuma mudança. O janelamento usa a
# mesma função da Fase 3 (30 min, passo de 60 s, sem NaN), só que conferindo
# apenas as 2 pressões. As features são as mesmas da Fase 4.
#
# Saídas:
#   data/processed/teste6_normais_extras_2pressoes.parquet
#   (nesta pasta) contagem_por_poco_2pressoes.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e módulos do projeto
# -----------------------------------------------------------------------------
import sys  # sys: deixa o Python enxergar a pasta src/
from pathlib import Path  # Path: caminhos
import numpy as np  # NumPy: arrays
import pandas as pd  # pandas: tabelas

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
sys.path.insert(0, str(RAIZ / "src"))  # coloca src/ no caminho
import janelamento  # janelamento da Fase 3
from features_janela import estatisticas_do_lote, nomes_das_colunas  # features da Fase 4


# -----------------------------------------------------------------------------
# BLOCO 2 — Janelamento conferindo só as duas pressões
# -----------------------------------------------------------------------------
PRESSOES = ["P-MON-CKP", "P-TPT"]  # os 2 sensores deste teste (a temperatura sai)
janelamento.FEATURES = PRESSOES  # a função starts_validos passa a conferir NaN só nas pressões
LIMPOS = RAIZ / "data" / "interim" / "teste4_limpo" / "0"  # arquivos já limpos no teste 4
SAIDA = RAIZ / "data" / "processed" / "teste6_normais_extras_2pressoes.parquet"  # tabela final
L = janelamento.LOOK_BACK  # 1.800 amostras = 30 min
colunas = nomes_das_colunas(PRESSOES)  # 20 nomes (10 estatísticas × 2 sensores), iguais aos do pipeline oficial


# -----------------------------------------------------------------------------
# BLOCO 3 — Percorrer os arquivos limpos
# -----------------------------------------------------------------------------
tabelas = []  # tabelas de features por arquivo
for f in sorted(LIMPOS.glob("*.parquet")):  # todos os arquivos normais dos poços extras
    limpo = pd.read_parquet(f)  # lê o arquivo limpo
    if not all(s in limpo.columns for s in PRESSOES):  # se faltar alguma pressão
        continue  # sem janela
    inicios = janelamento.starts_validos(limpo)  # inícios válidos, olhando só as pressões
    if len(inicios) == 0:  # nenhuma janela válida
        continue  # próximo arquivo
    arr = limpo[PRESSOES].to_numpy(dtype=np.float32)  # sinais em float32, como no pipeline oficial
    X = np.stack([arr[s:s + L] for s in inicios])  # janelas (n, 1800, 2)
    tab = pd.DataFrame(estatisticas_do_lote(X).astype(np.float32), columns=colunas)  # 20 features por janela
    tab["y"] = 0  # normal
    tab["arquivo"] = f.name  # arquivo de origem
    tab["poco"] = f.name.split("_")[0]  # poço (do nome do arquivo)
    tab["origem"] = "REAL"  # origem
    tab["start_idx"] = inicios  # início da janela
    tabelas.append(tab)  # guarda


# -----------------------------------------------------------------------------
# BLOCO 4 — Salvar e contar
# -----------------------------------------------------------------------------
feats = pd.concat(tabelas, ignore_index=True)  # junta tudo
feats.to_parquet(SAIDA)  # salva
cont = feats.groupby("poco").agg(arquivos=("arquivo", "nunique"), janelas=("arquivo", "size"))  # contagem por poço
cont.to_csv(PASTA / "contagem_por_poco_2pressoes.csv")  # salva
print(cont.to_string())  # mostra
print(f"total: {len(feats)} janelas de {feats['poco'].nunique()} poços -> {SAIDA}")  # resumo
