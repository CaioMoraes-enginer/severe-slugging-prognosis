# =============================================================================
# filtrar_primeira_hora.py — Tira as janelas que tocam a primeira hora "Desconhecida"
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# O achado (30/11/2026): em TODOS os arquivos reais do 3W (normais e de slugging),
# os primeiros 60 min não têm rótulo. No 3W 2.0, observação sem rótulo é a classe
# "Desconhecido": a condição do poço naquele momento não é conhecida (Vargas et
# al., 2026, p. 5). Nos benchmarks, observações sem rótulo ficam como estão, sem
# ganhar rótulo à força (Vargas et al., 2019, p. 6).
#
# O pipeline da Fase 3 deu a cada janela o rótulo do arquivo, então as janelas da
# primeira hora entraram como normal (arquivos normais) ou slugging (arquivos de
# slugging) sem que ninguém soubesse a condição real do poço ali.
#
# Este script cria cópias das tabelas de features SEM as janelas reais que tocam a
# primeira hora. A janela começa em start_idx e dura 1.800 s; ela toca a primeira
# hora (0 a 3.600 s) se start_idx < 3.600. Os simulados não têm trecho sem
# rótulo e ficam todos. As tabelas originais NÃO são alteradas.
#
# Saídas (cópias filtradas, na mesma pasta data/processed/):
#   features_L1800_s60_30feat_sem1h/features_{train,val,test}.parquet
#   teste4_normais_extras_features_sem1h.parquet
#   teste6_normais_extras_2pressoes_sem1h.parquet
#   results/filtro_primeira_hora_contagem.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import pandas as pd  # pandas: tabelas

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
PROC = RAIZ / "data" / "processed"  # pasta dos dados processados
UMA_HORA = 3600  # 60 min em amostras de 1 s (a parte "Desconhecida" do 3W real)


# -----------------------------------------------------------------------------
# BLOCO 2 — Regra do filtro
# -----------------------------------------------------------------------------
def filtrar(tab):  # recebe uma tabela de features (uma linha por janela)
    """Remove as janelas REAIS que começam antes de 3.600 s (tocam a primeira hora desconhecida)."""  # documentação
    toca = (tab["origem"] == "REAL") & (tab["start_idx"] < UMA_HORA)  # janela real que entra na primeira hora
    return tab[~toca].reset_index(drop=True), int(toca.sum())  # tabela filtrada e quantas saíram


# -----------------------------------------------------------------------------
# BLOCO 3 — Aplicar nas tabelas oficiais e nas dos testes 4 e 6
# -----------------------------------------------------------------------------
pares = [(PROC / "features_L1800_s60_30feat" / f"features_{n}.parquet",  # tabelas oficiais (treino, validação, teste)
          PROC / "features_L1800_s60_30feat_sem1h" / f"features_{n}.parquet") for n in ["train", "val", "test"]]  # destino
pares += [(PROC / "teste4_normais_extras_features.parquet", PROC / "teste4_normais_extras_features_sem1h.parquet"),  # poços extras (3 sensores)
          (PROC / "teste6_normais_extras_2pressoes.parquet", PROC / "teste6_normais_extras_2pressoes_sem1h.parquet")]  # poços extras (2 pressões)
linhas = []  # contagem
for origem_arq, destino_arq in pares:  # para cada tabela
    tab = pd.read_parquet(origem_arq)  # lê
    filtrada, saiu = filtrar(tab)  # filtra
    destino_arq.parent.mkdir(parents=True, exist_ok=True)  # garante a pasta
    filtrada.to_parquet(destino_arq)  # salva a cópia filtrada
    por_classe = tab[(tab["origem"] == "REAL") & (tab["start_idx"] < UMA_HORA)].groupby("y").size().to_dict()  # o que saiu, por classe
    linhas.append({"tabela": origem_arq.name if origem_arq.parent == PROC else f"{origem_arq.parent.name}/{origem_arq.name}",  # nome
                   "janelas_antes": len(tab), "janelas_retiradas": saiu,  # contagens
                   "retiradas_normais": por_classe.get(0, 0), "retiradas_slugging": por_classe.get(1, 0),  # por classe
                   "janelas_depois": len(filtrada)})  # depois
cont = pd.DataFrame(linhas)  # tabela de contagem
cont.to_csv(RAIZ / "results" / "filtro_primeira_hora_contagem.csv", index=False)  # salva
print(cont.to_string(index=False))  # mostra
