"""
Utilitários de EDA — Fase 1 do TCC (Prognóstico de Severe Slugging).

Módulo reutilizável para carregar o 3W dataset (classes 0 e 3), montar o
inventário das instâncias e gerar os gráficos exploratórios.

IMPORTANTE (Fase 1): aqui só se OBSERVA e DOCUMENTA. Nenhuma limpeza,
filtragem ou normalização é aplicada aos dados brutos.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- #
# Caminhos
# --------------------------------------------------------------------------- #
# src/ fica em <projeto>/src/, então o projeto é o parent deste arquivo.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "data" / "raw" / "3W" / "dataset"
RESULTS_DIR = PROJECT_ROOT / "results" / "eda"
FIG_DIR = RESULTS_DIR / "figuras"

# Classes usadas no TCC
CLASSES = [0, 3]
CLASS_NAMES = {0: "Operação Normal", 3: "Intermitência Severa (Slugging)"}

# Variáveis mais relevantes para o slugging que estão presentes em TODOS os
# arquivos de classe 3 (confirmado na inspeção do dataset baixado).
PRESSURE_VARS = ["P-PDG", "P-TPT", "P-MON-CKP"]
TEMP_VARS = ["T-TPT", "T-JUS-CKP"]
CORE_VARS = PRESSURE_VARS + TEMP_VARS

# Frequência de amostragem do 3W: 1 Hz (uma amostra por segundo).
SAMPLING_HZ = 1.0


# --------------------------------------------------------------------------- #
# Carregamento
# --------------------------------------------------------------------------- #
def parse_filename(name: str) -> tuple[str, str]:
    """Extrai (origem, poço) do nome do arquivo.

    Exemplos:
        WELL-00001_20170201010207.parquet -> ("REAL", "WELL-00001")
        SIMULATED_00001.parquet           -> ("SIMULADO", "SIMULATED")
        DRAWN_00001.parquet               -> ("DESENHADO", "DRAWN")
    """
    stem = name.split("_")[0]
    if stem.startswith("WELL"):
        return "REAL", stem            # stem = WELL-00001
    if stem.startswith("SIMULATED"):
        return "SIMULADO", "SIMULATED"
    if stem.startswith("DRAWN") or stem.startswith("HAND"):
        return "DESENHADO", stem
    return "OUTRO", stem


def list_instances(cls: int) -> list[Path]:
    """Lista todos os arquivos .parquet de uma classe."""
    return sorted((DATASET_ROOT / str(cls)).glob("*.parquet"))


def load_instance(path: str | Path, columns: list[str] | None = None) -> pd.DataFrame:
    """Carrega uma instância (parquet) do 3W. Índice = timestamp (1 Hz)."""
    return pd.read_parquet(path, columns=columns)


def elapsed_hours(df: pd.DataFrame) -> np.ndarray:
    """Vetor de tempo decorrido em horas desde o início da instância."""
    if isinstance(df.index, pd.DatetimeIndex):
        secs = (df.index - df.index[0]).total_seconds().to_numpy()
    else:
        secs = np.arange(len(df)) / SAMPLING_HZ
    return secs / 3600.0


# --------------------------------------------------------------------------- #
# Inventário
# --------------------------------------------------------------------------- #
def build_inventory(classes: list[int] = CLASSES) -> pd.DataFrame:
    """Monta o inventário instância-a-instância das classes indicadas.

    Uma linha por arquivo, com origem, poço, duração, distribuição de rótulos
    e % de NaN nas variáveis-chave. Lê apenas as colunas necessárias (rápido).
    """
    needed = CORE_VARS + ["class"]
    rows: list[dict] = []

    for cls in classes:
        for f in list_instances(cls):
            df = pd.read_parquet(f, columns=[c for c in needed])
            origem, poco = parse_filename(f.name)
            n = len(df)

            cls_col = df["class"]
            n_na = int(cls_col.isna().sum())
            n_0 = int((cls_col == 0).sum())
            n_3 = int((cls_col == 3).sum())
            n_103 = int((cls_col == 103).sum())

            row = {
                "classe": cls,
                "arquivo": f.name,
                "origem": origem,
                "poco": poco,
                "n_amostras": n,
                "duracao_h": round(n / 3600.0, 2),
                "rot_0": n_0,
                "rot_3": n_3,
                "rot_103": n_103,
                "rot_NA": n_na,
                "pct_NA_rotulo": round(100 * n_na / n, 1) if n else np.nan,
            }
            for c in CORE_VARS:
                row[f"NA%_{c}"] = round(100 * df[c].isna().mean(), 1)
            rows.append(row)

    return pd.DataFrame(rows)


def summarize(inv: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Gera tabelas-resumo a partir do inventário."""
    por_classe_origem = (
        inv.groupby(["classe", "origem"])
        .agg(
            n_instancias=("arquivo", "count"),
            n_pocos=("poco", "nunique"),
            duracao_h_media=("duracao_h", "mean"),
            duracao_h_total=("duracao_h", "sum"),
        )
        .round(2)
        .reset_index()
    )

    var_cols = [f"NA%_{c}" for c in CORE_VARS]
    na_por_var = (
        inv.groupby("classe")[var_cols].mean().round(1).reset_index()
    )

    return {
        "por_classe_origem": por_classe_origem,
        "na_por_variavel": na_por_var,
    }
