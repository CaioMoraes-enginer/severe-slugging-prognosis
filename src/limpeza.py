"""
Fase 2 — Limpeza dos dados (rota acordada em 04/07/2026).

Escopo (nova direção): classes 0 e 3, poços WELL-00014 (foco) + WELL-00001
(controle) + todas as instâncias SIMULADAS (classe 3). Mantém a separação por
instância (nunca concatena poços) e NÃO reamostra (mantém 1 Hz).

Passos por instância:
  1. Seleciona as variáveis-núcleo (+ ABER-CKP como contexto).
  2. P-PDG: valor 0 -> ausente (sensor morto, não é dado).
  3. Congelados: runs de valor idêntico >= 60 s -> ausente.
  4. NaN: interpola só gaps curtos (< 30 s, no tempo); gaps longos ficam NaN.
  5. Disponibilidade por instância: variável com > 50% ausente após limpeza = indisponível.
  6. NÃO normaliza (normalização é train-only na Fase 3).
  7. Salva parquet limpo em data/interim/limpo/<classe>/ com poco_id, origem, class.

Uso (no venv, a partir da pasta do projeto):  python src/limpeza.py
Saídas: data/interim/limpo/  +  results/eda/limpeza_sumario.csv
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import eda_utils as eu

OUT_DIR = eu.PROJECT_ROOT / "data" / "interim" / "limpo"
SUMARIO = eu.PROJECT_ROOT / "results" / "eda" / "limpeza_sumario.csv"

# variáveis a limpar/manter (núcleo + choke como contexto operacional)
CLEAN_VARS = eu.CORE_VARS + ["ABER-CKP"]
FROZEN_RUN = 60           # >= 60 amostras idênticas (1 Hz -> 60 s) = congelado
INTERP_LIMIT = 30         # interpola gaps de até 30 s
AVAIL_MAX_NA = 50.0       # variável indisponível se > 50% NaN após limpeza

FOCO = "WELL-00014"
CONTROLE = "WELL-00001"


def em_escopo(f) -> bool:
    origem, poco = eu.parse_filename(f.name)
    return origem == "SIMULADO" or poco in (FOCO, CONTROLE)


def frozen_mask(s: pd.Series, run: int = FROZEN_RUN) -> pd.Series:
    """True onde o valor pertence a um run idêntico de comprimento >= run."""
    grp = (s != s.shift()).cumsum()
    tamanho = s.groupby(grp).transform("size")
    return (tamanho >= run) & s.notna()


def interp_short_gaps(s: pd.Series, limit: int = INTERP_LIMIT) -> pd.Series:
    """Interpola no tempo APENAS gaps cujo comprimento TOTAL <= `limit`.
    Gaps longos (e trechos congelados já mascarados) permanecem inteiramente NaN.

    Nota: `Series.interpolate(limit=n)` do pandas preenche os PRIMEIROS n pontos
    de QUALQUER buraco (inclusive longos), o que fabricaria ~30 s de dado na borda
    de gaps longos/congelados. Aqui interpolamos tudo e restauramos NaN onde o
    run de NaN original é maior que `limit` — implementando a regra do dossiê
    ('só gaps curtos são interpolados; congelados nunca são interpolados')."""
    na = s.isna()
    cheio = s.interpolate(method="time", limit_area="inside")
    grp = (na != na.shift()).cumsum()
    runlen = na.groupby(grp).transform("size")
    long_gap = na & (runlen > limit)
    return cheio.mask(long_gap)


def limpar_instancia(f):
    origem, poco = eu.parse_filename(f.name)
    df = eu.load_instance(f)
    n = len(df)
    cols = [c for c in CLEAN_VARS if c in df.columns]
    out = df[cols].copy()

    reg = {"arquivo": f.name, "classe": int(f.parent.name), "poco": poco,
           "origem": origem, "n_amostras": n}

    for c in CLEAN_VARS:
        if c not in out.columns:
            reg[f"{c}_disp"] = 0
            reg[f"{c}_na0"] = reg[f"{c}_frozen"] = reg[f"{c}_na_final"] = np.nan
            continue
        s = out[c]
        na0 = 100 * s.isna().mean()
        # 2) P-PDG morto (=0) -> ausente
        if c == "P-PDG":
            s = s.mask(s == 0)
        # 3) congelados -> ausente
        fz = frozen_mask(s)
        frozen_pct = 100 * fz.mean()
        s = s.mask(fz)
        # 4) interpola SÓ gaps curtos (gap inteiro <= 30 s); longos/congelados ficam NaN
        s = interp_short_gaps(s)
        na_final = 100 * s.isna().mean()
        out[c] = s
        reg[f"{c}_na0"] = round(na0, 1)
        reg[f"{c}_frozen"] = round(frozen_pct, 1)
        reg[f"{c}_na_final"] = round(na_final, 1)
        reg[f"{c}_disp"] = int(na_final <= AVAIL_MAX_NA)

    # metadados + rótulos (nunca usar class/state como feature; ficam só p/ rótulo)
    out["class"] = df["class"] if "class" in df.columns else np.nan
    if "state" in df.columns:
        out["state"] = df["state"]
    out["poco_id"] = poco
    out["origem"] = origem

    dest = OUT_DIR / f.parent.name
    dest.mkdir(parents=True, exist_ok=True)
    out.to_parquet(dest / f.name)
    reg["vars_disponiveis"] = int(sum(reg.get(f"{c}_disp", 0) or 0 for c in CLEAN_VARS))
    return reg


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    escopo = [f for cls in eu.CLASSES for f in eu.list_instances(cls) if em_escopo(f)]
    print(f"Instâncias no escopo: {len(escopo)}")
    regs = []
    for i, f in enumerate(escopo, 1):
        try:
            regs.append(limpar_instancia(f))
        except Exception as e:
            print(f"  ERRO {f.name}: {e}")
        if i % 40 == 0:
            print(f"  ...{i}/{len(escopo)}")
    sm = pd.DataFrame(regs)
    sm.to_csv(SUMARIO, index=False)

    # resumo compacto
    print("\n=== RESUMO POR CLASSE/ORIGEM ===")
    print(sm.groupby(["classe", "origem"]).size().to_string())
    print("\n=== DISPONIBILIDADE DAS VARIÁVEIS (% de instâncias em que ficou usável) ===")
    for c in CLEAN_VARS:
        col = f"{c}_disp"
        if col in sm:
            print(f"  {c:10s}: {100*sm[col].mean():.0f}%")
    print(f"\nOK -> parquets limpos em {OUT_DIR}")
    print(f"OK -> sumário em {SUMARIO}")


if __name__ == "__main__":
    main()
