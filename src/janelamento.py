"""
Fase 3 — Janelamento (sliding window) para prognóstico de severe slugging.

Decisões (ver dossiê 'Fase 3 - Janelamento'):
  - look-back = 1800 amostras (30 min @1 Hz); stride = 60 s.
  - features (principal) = P-MON-CKP, P-TPT, T-JUS-CKP (núcleo anti-vazamento).
  - rótulo por INSTÂNCIA: janela de classe 3 -> 1 (Slugging), classe 0 -> 0 (Normal).
    (Não há rótulo 103 -> não existe onset intra-arquivo; prognóstico entre instâncias.)
  - janela descartada se tiver QUALQUER NaN nas features.
  - SPLIT HONESTO (real-no-teste): validação e teste = SÓ dado REAL
    (WELL-00014 Slugging + WELL-00001 Normal, separados por instância);
    os SIMULADOS vão todos para o TREINO (reforço/pré-treino). WELL-00001
    Slugging (1 instância) vai para o treino.
  - NÃO normaliza aqui: arrays salvos SEM escala (o scaler é train-only na Fase 4,
    onde roda a ablação global × per-instância × per-poço).

Uso (no venv, a partir da pasta do projeto):  python src/janelamento.py
Saída: data/processed/janelas_L1800_s60_3feat/  (X/y .npy + meta .csv + manifesto .json)
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd

import eda_utils as eu

LIMPO = eu.PROJECT_ROOT / "data" / "interim" / "limpo"
FEATURES = ["P-MON-CKP", "P-TPT", "T-JUS-CKP"]
LOOK_BACK = 1800      # 30 min @1 Hz
STRIDE = 60           # 60 s entre janelas
SEED = 42
FRACS = (0.70, 0.15, 0.15)   # treino/val/teste (aplicado ao dado REAL por instância)
FOCO, CONTROLE = "WELL-00014", "WELL-00001"

TAG = f"janelas_L{LOOK_BACK}_s{STRIDE}_{len(FEATURES)}feat"
OUT = eu.PROJECT_ROOT / "data" / "processed" / TAG


def rotulo(classe: int) -> int:
    return 1 if classe == 3 else 0


def starts_validos(df: pd.DataFrame) -> np.ndarray:
    """Índices de início de janelas [i, i+L) SEM NaN nas features, com passo STRIDE."""
    arr = df[FEATURES].to_numpy(dtype=np.float32)
    invalid = np.isnan(arr).any(axis=1).astype(np.int64)
    cum = np.concatenate(([0], np.cumsum(invalid)))     # cum[j] = nº de inválidos antes de j
    n = len(arr)
    if n < LOOK_BACK:
        return np.empty(0, dtype=np.int64)
    cand = np.arange(0, n - LOOK_BACK + 1, STRIDE)
    ok = (cum[cand + LOOK_BACK] - cum[cand]) == 0     # nenhum inválido dentro da janela
    return cand[ok]


def inventario():
    """Lista instâncias no escopo agrupadas por papel no split."""
    grupos = {"normal_real": [], "slug14": [], "slug01": [], "sim": []}
    for cls in eu.CLASSES:                       # [0, 3]
        for f in sorted((LIMPO / str(cls)).glob("*.parquet")):
            origem, poco = eu.parse_filename(f.name)
            if cls == 0 and poco == CONTROLE:
                grupos["normal_real"].append(f)
            elif cls == 3 and origem == "SIMULADO":
                grupos["sim"].append(f)
            elif cls == 3 and poco == FOCO:
                grupos["slug14"].append(f)
            elif cls == 3 and poco == CONTROLE:
                grupos["slug01"].append(f)
    return grupos


def dividir(files, rng):
    """70/15/15 por INSTÂNCIA (nomes ordenados p/ reprodutibilidade)."""
    nomes = sorted(f.name for f in files)
    perm = rng.permutation(len(nomes))
    n = len(nomes)
    n_tr = int(round(FRACS[0] * n))
    n_va = int(round(FRACS[1] * n))
    tr = {nomes[i] for i in perm[:n_tr]}
    va = {nomes[i] for i in perm[n_tr:n_tr + n_va]}
    te = {nomes[i] for i in perm[n_tr + n_va:]}
    return tr, va, te


def main():
    rng = np.random.default_rng(SEED)
    g = inventario()
    print("Instâncias no escopo:", {k: len(v) for k, v in g.items()})

    # split por instância: val/teste SÓ com real; simulado e slug01 -> treino
    n_tr, n_va, n_te = dividir(g["normal_real"], rng)
    s_tr, s_va, s_te = dividir(g["slug14"], rng)
    destino = {}   # nome_arquivo -> split
    for nm in n_tr: destino[nm] = "train"
    for nm in n_va: destino[nm] = "val"
    for nm in n_te: destino[nm] = "test"
    for nm in s_tr: destino[nm] = "train"
    for nm in s_va: destino[nm] = "val"
    for nm in s_te: destino[nm] = "test"
    for f in g["sim"] + g["slug01"]:
        destino[f.name] = "train"

    todos = g["normal_real"] + g["slug14"] + g["slug01"] + g["sim"]

    # ---- Passo 1: contar janelas por split (pré-alocação) ----
    plano = {s: [] for s in ("train", "val", "test")}   # (f, starts, y, origem, poco)
    contagem = {s: 0 for s in plano}
    for f in todos:
        origem, poco = eu.parse_filename(f.name)
        cls = int(f.parent.name)
        df = pd.read_parquet(f, columns=FEATURES)
        st = starts_validos(df)
        if len(st) == 0:
            continue
        sp = destino[f.name]
        plano[sp].append((f, st, rotulo(cls), origem, poco))
        contagem[sp] += len(st)
    print("Janelas por split:", contagem)

    OUT.mkdir(parents=True, exist_ok=True)
    F = len(FEATURES)
    resumo = {}
    for sp in ("train", "val", "test"):
        m = contagem[sp]
        X = np.empty((m, LOOK_BACK, F), dtype=np.float32)
        y = np.empty(m, dtype=np.int8)
        meta = []
        pos = 0
        for f, st, lab, origem, poco in plano[sp]:
            arr = pd.read_parquet(f, columns=FEATURES).to_numpy(dtype=np.float32)
            for s0 in st:
                X[pos] = arr[s0:s0 + LOOK_BACK]
                y[pos] = lab
                meta.append((f.name, poco, origem, int(f.parent.name), int(s0)))
                pos += 1
        np.save(OUT / f"X_{sp}.npy", X)
        np.save(OUT / f"y_{sp}.npy", y)
        dfm = pd.DataFrame(meta, columns=["arquivo", "poco", "origem", "classe", "start_idx"])
        dfm.to_csv(OUT / f"meta_{sp}.csv", index=False)
        resumo[sp] = {
            "n_janelas": int(m),
            "n_positivas": int(y.sum()),
            "n_negativas": int((y == 0).sum()),
            "frac_positiva": round(float(y.mean()), 4) if m else None,
            "n_instancias": int(dfm["arquivo"].nunique()),
            "por_origem": dfm.groupby("origem").size().to_dict(),
            "por_poco": dfm.groupby("poco").size().to_dict(),
        }
        del X, y
        print(f"  [{sp}] salvo: {resumo[sp]}")

    manifesto = {
        "tag": TAG,
        "look_back": LOOK_BACK, "stride": STRIDE, "features": FEATURES,
        "seed": SEED, "fracs": FRACS,
        "rotulo": "por instância (classe 3 -> 1, classe 0 -> 0; sem 103)",
        "split": "real-no-teste: val/test só REAL (WELL-00014 slug + WELL-00001 normal); simulado+slug01 -> treino",
        "normalizacao": "NENHUMA (arrays sem escala; scaler train-only na Fase 4)",
        "splits": resumo,
    }
    with open(OUT / "manifesto.json", "w", encoding="utf-8") as fh:
        json.dump(manifesto, fh, ensure_ascii=False, indent=2)
    print(f"\nOK -> arrays + manifesto em {OUT}")
    return manifesto


if __name__ == "__main__":
    main()
