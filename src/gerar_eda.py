"""
Gera os artefatos da EDA (Fase 1): tabelas-resumo (CSV) e gráficos (PNG).

Uso (dentro do venv, a partir da pasta do projeto):
    python src/gerar_eda.py

Saídas em results/eda/ e results/eda/figuras/.
Não modifica nada em data/raw/.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # backend sem janela (só salva arquivos)
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

import eda_utils as eu

sns.set_theme(style="whitegrid", context="notebook")


def _minmax(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    lo, hi = np.nanmin(x), np.nanmax(x)
    if not np.isfinite(lo) or not np.isfinite(hi) or hi == lo:
        return np.zeros_like(x)
    return (x - lo) / (hi - lo)


def _downsample(df, n=2500):
    """Reduz a instância para ~n pontos, só para plotagem leve."""
    if len(df) <= n:
        return df
    step = len(df) // n
    return df.iloc[::step]


# --------------------------------------------------------------------------- #
def gerar_tabelas():
    eu.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    print("Montando inventário (pode levar ~1 min)...")
    inv = eu.build_inventory()
    inv.to_csv(eu.RESULTS_DIR / "inventario_instancias.csv", index=False)

    resumos = eu.summarize(inv)
    for nome, tab in resumos.items():
        tab.to_csv(eu.RESULTS_DIR / f"resumo_{nome}.csv", index=False)

    print("\n=== RESUMO POR CLASSE E ORIGEM ===")
    print(resumos["por_classe_origem"].to_string(index=False))
    print("\n=== % MÉDIA DE NaN POR VARIÁVEL-CHAVE ===")
    print(resumos["na_por_variavel"].to_string(index=False))

    # destaque do rótulo transiente 103 (relevante p/ prognóstico)
    n103 = int((inv["rot_103"] > 0).sum())
    print(f"\nInstâncias com rótulo transiente 103 presente: {n103} de {len(inv)}")
    return inv


# --------------------------------------------------------------------------- #
def fig_contagem(inv):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    tab = inv.groupby(["classe", "origem"]).size().unstack(fill_value=0)
    tab.plot(kind="bar", ax=ax)
    ax.set_title("Nº de instâncias por classe e origem")
    ax.set_xlabel("classe")
    ax.set_ylabel("nº de instâncias (.parquet)")
    ax.set_xticklabels(
        [f"{c} — {eu.CLASS_NAMES[c]}" for c in tab.index], rotation=0, fontsize=8
    )
    ax.legend(title="origem")
    fig.tight_layout()
    fig.savefig(eu.FIG_DIR / "01_contagem_por_origem.png", dpi=130)
    plt.close(fig)


def fig_duracao(inv):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for cls in eu.CLASSES:
        d = inv.loc[inv["classe"] == cls, "duracao_h"]
        ax.hist(d, bins=30, alpha=0.6, label=f"classe {cls} — {eu.CLASS_NAMES[cls]}")
    ax.set_title("Distribuição da duração das instâncias")
    ax.set_xlabel("duração (horas)")
    ax.set_ylabel("nº de instâncias")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(eu.FIG_DIR / "02_duracao_instancias.png", dpi=130)
    plt.close(fig)


def _selecionar_slugging(n=5):
    files = eu.list_instances(3)
    sim = [f for f in files if f.name.startswith("SIMULATED")]
    real = [f for f in files if f.name.startswith("WELL")]
    escolha = sim[:3] + real[:2]
    return escolha[:n]


def fig_slugging_grid():
    """~5 instâncias de slugging: pressões normalizadas p/ ver a oscilação."""
    escolhidos = _selecionar_slugging(5)
    fig, axes = plt.subplots(len(escolhidos), 1, figsize=(10, 2.2 * len(escolhidos)))
    for ax, f in zip(np.atleast_1d(axes), escolhidos):
        df = _downsample(eu.load_instance(f, columns=eu.PRESSURE_VARS + ["class"]))
        t = eu.elapsed_hours(df)
        for var in eu.PRESSURE_VARS:
            if df[var].notna().any():
                ax.plot(t, _minmax(df[var].to_numpy()), lw=0.8, label=var)
        origem, poco = eu.parse_filename(f.name)
        ax.set_title(f"{f.name}  ({origem})", fontsize=9)
        ax.set_ylabel("norm.")
        ax.legend(fontsize=7, ncol=3, loc="upper right")
    axes_last = np.atleast_1d(axes)[-1]
    axes_last.set_xlabel("tempo (horas)")
    fig.suptitle(
        "Padrão oscilatório do Severe Slugging — pressões (min-max normalizadas)",
        y=1.005,
        fontsize=12,
    )
    fig.tight_layout()
    fig.savefig(eu.FIG_DIR / "03_slugging_padrao_pressao.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def fig_normal_vs_slugging(inv):
    """Contraste: uma instância normal (estável) vs uma de slugging (oscilante)."""
    var = "P-TPT"  # presente e confiável nas duas classes
    normais = inv[(inv["classe"] == 0) & (inv[f"NA%_{var}"] == 0)]
    f0 = eu.DATASET_ROOT / "0" / normais.iloc[0]["arquivo"]
    f3 = _selecionar_slugging(1)[0]

    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=False)
    for ax, f, titulo in [
        (axes[0], f0, "Classe 0 — Operação Normal (estável)"),
        (axes[1], f3, "Classe 3 — Severe Slugging (oscilação periódica)"),
    ]:
        df = _downsample(eu.load_instance(f, columns=[var]))
        t = eu.elapsed_hours(df)
        ax.plot(t, df[var].to_numpy(), lw=0.8, color="tab:red")
        ax.set_title(f"{titulo}\n{f.name}", fontsize=9)
        ax.set_ylabel(f"{var}")
    axes[1].set_xlabel("tempo (horas)")
    fig.suptitle(f"Normal vs Slugging — variável {var}", fontsize=12)
    fig.tight_layout()
    fig.savefig(eu.FIG_DIR / "04_normal_vs_slugging.png", dpi=130)
    plt.close(fig)


def fig_slugging_detalhe():
    """Uma instância de slugging com as 5 variáveis-chave (unidades reais)."""
    f = _selecionar_slugging(1)[0]
    df = _downsample(eu.load_instance(f, columns=eu.CORE_VARS + ["class"]))
    t = eu.elapsed_hours(df)
    vars_ok = [v for v in eu.CORE_VARS if df[v].notna().any()]
    fig, axes = plt.subplots(len(vars_ok), 1, figsize=(10, 1.8 * len(vars_ok)), sharex=True)
    for ax, var in zip(np.atleast_1d(axes), vars_ok):
        cor = "tab:blue" if var in eu.PRESSURE_VARS else "tab:orange"
        ax.plot(t, df[var].to_numpy(), lw=0.8, color=cor)
        ax.set_ylabel(var, fontsize=8)
    np.atleast_1d(axes)[-1].set_xlabel("tempo (horas)")
    fig.suptitle(f"Detalhe de uma instância de slugging — {f.name}", fontsize=12)
    fig.tight_layout()
    fig.savefig(eu.FIG_DIR / "05_slugging_detalhe_variaveis.png", dpi=130)
    plt.close(fig)


# --------------------------------------------------------------------------- #
def main():
    eu.FIG_DIR.mkdir(parents=True, exist_ok=True)
    inv = gerar_tabelas()
    print("\nGerando figuras...")
    fig_contagem(inv)
    fig_duracao(inv)
    fig_slugging_grid()
    fig_normal_vs_slugging(inv)
    fig_slugging_detalhe()
    print(f"OK. Tabelas em {eu.RESULTS_DIR} e figuras em {eu.FIG_DIR}")


if __name__ == "__main__":
    main()
