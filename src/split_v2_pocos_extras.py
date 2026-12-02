# =============================================================================
# split_v2_pocos_extras.py — Novo split com os poços normais extras (decisão de 01/12/2026)
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Decisões do Caio:
#   - os poços normais extras com os 3 sensores (WELL-00004 a 00007) ENTRAM no
#     pipeline oficial (teste 4: alarme falso de 45% para 12% com eles no treino);
#   - divisão POR POÇO INTEIRO, para que validação e teste tenham poço normal
#     nunca visto (Saeb et al., 2017, p. 2; Roberts et al., 2017, p. 916):
#       treino    <- WELL-00005 e WELL-00006
#       validação <- WELL-00004
#       teste     <- WELL-00007
#   - base: as tabelas SEM a primeira hora Desconhecida (*_sem1h; Vargas et al.,
#     2026, p. 5).
# O teste oficial continua reservado: só ganha o WELL-00007 e não é usado aqui.
#
# Entradas: data/processed/features_L1800_s60_30feat_sem1h/features_{train,val,test}.parquet
#           data/processed/teste4_normais_extras_features_sem1h.parquet
# Saída:    data/processed/features_L1800_s60_30feat_v2/features_{train,val,test}.parquet
#           results/split_v2_composicao.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e caminhos
# -----------------------------------------------------------------------------
from pathlib import Path  # Path: caminhos
import pandas as pd  # pandas: tabelas

RAIZ = Path(__file__).resolve().parents[1]  # raiz do repositório
BASE = RAIZ / "data" / "processed" / "features_L1800_s60_30feat_sem1h"  # split oficial sem a primeira hora
EXTRAS = RAIZ / "data" / "processed" / "teste4_normais_extras_features_sem1h.parquet"  # poços extras sem a primeira hora
SAIDA = RAIZ / "data" / "processed" / "features_L1800_s60_30feat_v2"  # novo split
DESTINO = {"WELL-00005": "train", "WELL-00006": "train", "WELL-00004": "val", "WELL-00007": "test"}  # poço inteiro -> conjunto


# -----------------------------------------------------------------------------
# BLOCO 2 — Montar os três conjuntos
# -----------------------------------------------------------------------------
extras = pd.read_parquet(EXTRAS)  # janelas normais dos poços extras
colunas = list(pd.read_parquet(BASE / "features_train.parquet").columns)  # ordem oficial das colunas
SAIDA.mkdir(parents=True, exist_ok=True)  # cria a pasta do novo split
linhas = []  # composição para conferência
for conj in ["train", "val", "test"]:  # cada conjunto
    base = pd.read_parquet(BASE / f"features_{conj}.parquet")  # parte oficial (sem a 1ª hora)
    novos = extras[extras["poco"].map(DESTINO) == conj]  # poços extras que vão para este conjunto
    tab = pd.concat([base, novos[colunas]], ignore_index=True)  # junta, na ordem oficial das colunas
    tab.to_parquet(SAIDA / f"features_{conj}.parquet")  # salva
    for (poco, origem, y), n in tab.groupby(["poco", "origem", "y"]).size().items():  # composição
        linhas.append({"conjunto": conj, "poco": poco, "origem": origem, "classe": "slugging" if y == 1 else "normal", "janelas": n})  # registra


# -----------------------------------------------------------------------------
# BLOCO 3 — Conferências e registro
# -----------------------------------------------------------------------------
comp = pd.DataFrame(linhas)  # tabela de composição
comp.to_csv(RAIZ / "results" / "split_v2_composicao.csv", index=False)  # salva
print(comp.to_string(index=False))  # mostra
arqs = {c: set(pd.read_parquet(SAIDA / f"features_{c}.parquet")["arquivo"]) for c in ["train", "val", "test"]}  # arquivos por conjunto
assert not (arqs["train"] & arqs["val"]) and not (arqs["train"] & arqs["test"]) and not (arqs["val"] & arqs["test"])  # nenhum arquivo repetido
pocos = {c: set(pd.read_parquet(SAIDA / f"features_{c}.parquet").query("y == 0")["poco"]) for c in ["train", "val", "test"]}  # poços normais por conjunto
print("poços normais por conjunto:", {c: sorted(p) for c, p in pocos.items()})  # conferência
