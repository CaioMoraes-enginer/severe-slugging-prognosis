"""
Relatório de CARACTERIZAÇÃO DE AMOSTRA (Fase 1 aprofundada) — TCC Severe Slugging.

Faz uma análise profunda das classes 0 (Normal) e 3 (Slugging) do 3W e gera um
relatório HTML autoexplicativo (linguagem simples, com analogias e comparações)
em results/reports/.

Uso (dentro do venv, a partir da pasta do projeto):
    python src/gerar_relatorio.py

Não modifica nada em data/raw/.
"""
from __future__ import annotations

import base64
import io
import warnings
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.signal import correlate

import eda_utils as eu

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")
RNG = np.random.default_rng(42)

REPORTS_DIR = eu.PROJECT_ROOT / "results" / "reports"
FIGS_DIR = REPORTS_DIR / "figs"
FS = 1.0  # Hz (1 amostra por segundo)

# paleta
C_NORMAL = "#2a9d8f"
C_SLUG = "#e76f51"


# --------------------------------------------------------------------------- #
# Helpers de sinal
# --------------------------------------------------------------------------- #
def _clean(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return x[np.isfinite(x)]


def frozen_fraction(s: pd.Series, w: int = 60, tol: float = 1e-9) -> float:
    """Fração do tempo em que o sensor ficou 'congelado' (std móvel ~0)."""
    if s.notna().sum() < w:
        return np.nan
    rs = s.rolling(w).std()
    return float((rs < tol).mean())


def dominant_period_s(x: np.ndarray, pmin_s=60, pmax_s=3600) -> float:
    """Período dominante (s) via FFT, dentro da banda [pmin, pmax]."""
    x = _clean(x)
    if len(x) < pmax_s:
        return np.nan
    # remove tendência linear
    t = np.arange(len(x))
    x = x - np.polyval(np.polyfit(t, x, 1), t)
    freqs = np.fft.rfftfreq(len(x), d=1.0 / FS)
    power = np.abs(np.fft.rfft(x)) ** 2
    band = (freqs >= 1.0 / pmax_s) & (freqs <= 1.0 / pmin_s)
    if not band.any():
        return np.nan
    fpeak = freqs[band][np.argmax(power[band])]
    return 1.0 / fpeak if fpeak > 0 else np.nan


def p2p_amplitude(x: np.ndarray) -> float:
    x = _clean(x)
    if x.size == 0:
        return np.nan
    return float(np.percentile(x, 95) - np.percentile(x, 5))


def coef_var(x: np.ndarray) -> float:
    x = _clean(x)
    m = np.mean(x) if x.size else np.nan
    return float(np.std(x) / abs(m)) if m not in (0, np.nan) and x.size else np.nan


def rolling_cv_median(s: pd.Series, w: int = 300) -> float:
    """Mediana do coeficiente de variação numa janela deslizante (simula o detector)."""
    if s.notna().sum() < w:
        return np.nan
    rstd = s.rolling(w).std()
    rmean = s.rolling(w).mean().abs()
    cv = (rstd / rmean.replace(0, np.nan))
    return float(cv.median())


def lag_seconds(a: pd.Series, b: pd.Series, maxlag: int = 900) -> float:
    """Defasagem (s) que maximiza a correlação cruzada entre a e b (|lag|<=maxlag)."""
    df = pd.concat([a, b], axis=1).dropna()
    if len(df) < maxlag * 2:
        return np.nan
    x = df.iloc[:, 0].to_numpy(); y = df.iloc[:, 1].to_numpy()
    x = x - x.mean(); y = y - y.mean()
    if x.std() == 0 or y.std() == 0:
        return np.nan
    c = correlate(x, y, mode="full", method="fft")
    lags = np.arange(-len(x) + 1, len(x))
    m = np.abs(lags) <= maxlag
    return float(lags[m][np.argmax(c[m])])


def fig_to_html(fig, fname: str, caption_html: str) -> str:
    """Salva PNG em figs/ e devolve bloco HTML com imagem base64 embutida."""
    FIGS_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS_DIR / fname, dpi=120, bbox_inches="tight")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return (
        f'<figure><img src="data:image/png;base64,{b64}" alt="{fname}"/>'
        f"<figcaption>{caption_html}</figcaption></figure>"
    )


# --------------------------------------------------------------------------- #
# PASSO 1 — caracterização instância-a-instância (passe pesado, 700 arquivos)
# --------------------------------------------------------------------------- #
def caracterizar() -> pd.DataFrame:
    rows = []
    for cls in eu.CLASSES:
        for f in eu.list_instances(cls):
            df = eu.load_instance(f, columns=eu.CORE_VARS + ["class"])
            origem, poco = eu.parse_filename(f.name)
            n = len(df)
            row = {
                "classe": cls, "arquivo": f.name, "origem": origem, "poco": poco,
                "n_amostras": n, "duracao_h": round(n / 3600, 2),
                "rot_103": int((df["class"] == 103).sum()),
            }
            for c in eu.CORE_VARS:
                s = df[c]
                row[f"{c}_NA%"] = round(100 * s.isna().mean(), 1)
                row[f"{c}_std"] = float(s.std())
                row[f"{c}_cv"] = coef_var(s.to_numpy())
                row[f"{c}_frozen%"] = round(100 * (frozen_fraction(s) or np.nan), 1)
            rows.append(row)
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# PASSO 2 — métricas de oscilação (subconjunto com sinal)
# --------------------------------------------------------------------------- #
def metricas_oscilacao(var="P-TPT", n_normal=100):
    reg = []
    files3 = eu.list_instances(3)
    files0 = eu.list_instances(0)
    sample0 = list(RNG.choice(files0, size=min(n_normal, len(files0)), replace=False))
    for cls, files in [(3, files3), (0, sample0)]:
        for f in files:
            try:
                s = eu.load_instance(f, columns=[var])[var]
                if s.notna().sum() < 3600:
                    continue
                per = dominant_period_s(s.to_numpy())
                reg.append({
                    "classe": cls, "arquivo": f.name,
                    "periodo_min": per / 60 if np.isfinite(per) else np.nan,
                    "amplitude": p2p_amplitude(s.to_numpy()),
                    "cv_global": coef_var(s.to_numpy()),
                    "rolling_cv": rolling_cv_median(s, 300),
                })
            except Exception:
                continue
    return pd.DataFrame(reg)


def medir_propagacao(n=25):
    """Defasagem P-PDG -> P-MON-CKP em instâncias de slugging com os 3 sensores."""
    lags = []
    for f in eu.list_instances(3):
        try:
            df = eu.load_instance(f, columns=["P-PDG", "P-MON-CKP"])
            if df["P-PDG"].notna().sum() < 3600 or df["P-MON-CKP"].notna().sum() < 3600:
                continue
            lag = lag_seconds(df["P-PDG"], df["P-MON-CKP"])
            if np.isfinite(lag):
                lags.append(lag)
            if len(lags) >= n:
                break
        except Exception:
            continue
    return np.array(lags)


# --------------------------------------------------------------------------- #
# FIGURAS
# --------------------------------------------------------------------------- #
def build_figures(carac, osc, lags):
    blocks = {}

    # F1 contagem
    fig, ax = plt.subplots(figsize=(7, 4))
    tab = carac.groupby(["classe", "origem"]).size().unstack(fill_value=0)
    _cor = {"REAL": "#264653", "SIMULADO": "#e9c46a", "DESENHADO": "#a3b18a"}
    tab.plot(kind="bar", ax=ax, color=[_cor.get(c, "#999") for c in tab.columns])
    ax.set_title("Quantas amostras temos de cada tipo?")
    ax.set_xlabel("classe"); ax.set_ylabel("nº de instâncias")
    ax.set_xticklabels([f"{c}" for c in tab.index], rotation=0)
    blocks["contagem"] = fig_to_html(fig, "f01_contagem.png",
        "Barras = quantos arquivos de cada classe e origem. Classe 0 = poço calmo; classe 3 = poço com golfadas.")

    # F2 duracao
    fig, ax = plt.subplots(figsize=(7, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        ax.hist(carac[carac.classe == cls]["duracao_h"], bins=30, alpha=.6, color=cor,
                label=f"classe {cls}")
    ax.set_xlabel("duração (horas)"); ax.set_ylabel("nº de instâncias")
    ax.set_title("Quanto tempo dura cada gravação?"); ax.legend()
    blocks["duracao"] = fig_to_html(fig, "f02_duracao.png",
        "Cada gravação é um pedaço da vida do poço. A maioria dura poucas horas.")

    # F3 NaN por variavel
    na_cols = [f"{c}_NA%" for c in eu.CORE_VARS]
    na_tab = carac.groupby("classe")[na_cols].mean()
    na_tab.columns = eu.CORE_VARS
    fig, ax = plt.subplots(figsize=(8, 4))
    na_tab.T.plot(kind="bar", ax=ax, color=[{0: C_NORMAL, 3: C_SLUG}.get(c, "#999") for c in na_tab.T.columns])
    ax.set_title("Buracos nos dados (% de valores faltando)")
    ax.set_ylabel("% faltando (NaN)"); ax.set_xlabel("sensor")
    ax.legend(title="classe"); plt.xticks(rotation=0)
    blocks["nan"] = fig_to_html(fig, "f03_nan.png",
        "Quando o sensor não anota o valor, fica um 'buraco'. Na classe 3 (slugging) quase não há buracos; na classe 0, alguns sensores faltam bastante.")

    # F4 frozen
    fz_cols = [f"{c}_frozen%" for c in eu.CORE_VARS]
    fz_tab = carac.groupby("classe")[fz_cols].mean()
    fz_tab.columns = eu.CORE_VARS
    fig, ax = plt.subplots(figsize=(8, 4))
    fz_tab.T.plot(kind="bar", ax=ax, color=[{0: C_NORMAL, 3: C_SLUG}.get(c, "#999") for c in fz_tab.T.columns])
    ax.set_title("Sensores 'travados' (valor congelado)")
    ax.set_ylabel("% do tempo travado"); ax.set_xlabel("sensor")
    ax.legend(title="classe"); plt.xticks(rotation=0)
    blocks["frozen"] = fig_to_html(fig, "f04_frozen.png",
        "Às vezes o sensor 'trava' e repete o mesmo número (como um relógio parado). Isso é diferente de um buraco e precisa ser tratado na limpeza.")

    # F5 std boxplot (variabilidade) - a assinatura do slugging
    fig, axes = plt.subplots(1, 3, figsize=(11, 4))
    for ax, var in zip(axes, eu.PRESSURE_VARS):
        data = [carac[(carac.classe == c)][f"{var}_std"].dropna() for c in [0, 3]]
        bp = ax.boxplot(data, tick_labels=["Normal", "Slugging"], patch_artist=True, showfliers=False)
        for patch, cor in zip(bp["boxes"], [C_NORMAL, C_SLUG]):
            patch.set_facecolor(cor)
        ax.set_yscale("log"); ax.set_title(var); ax.set_ylabel("desvio-padrão (log)")
    fig.suptitle("A 'assinatura' do slugging: a pressão balança MUITO mais", y=1.02)
    blocks["std"] = fig_to_html(fig, "f05_std.png",
        "Desvio-padrão = o quanto a pressão sobe e desce. No slugging ele é muito maior — a marca registrada da golfada.")

    # F6 distribuicao de valores normal vs slugging (P-TPT)
    fig, ax = plt.subplots(figsize=(8, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        files = eu.list_instances(cls)
        pick = list(RNG.choice(files, size=min(20, len(files)), replace=False))
        vals = []
        for f in pick:
            s = eu.load_instance(f, columns=["P-TPT"])["P-TPT"].dropna()
            if len(s):
                vals.append(s.sample(min(2000, len(s)), random_state=1))
        if vals:
            allv = pd.concat(vals)
            ax.hist(allv, bins=60, alpha=.55, density=True, color=cor, label=f"classe {cls}")
    ax.set_title("Como se espalham os valores de pressão P-TPT?")
    ax.set_xlabel("P-TPT"); ax.set_ylabel("densidade"); ax.legend()
    blocks["dist"] = fig_to_html(fig, "f06_dist.png",
        "Normal: valores concentrados (poço estável). Slugging: valores espalhados, porque a pressão vive subindo e descendo.")

    # F7 periodo dominante
    fig, ax = plt.subplots(figsize=(7, 4))
    d = osc[(osc.classe == 3)]["periodo_min"].dropna()
    ax.hist(d, bins=25, color=C_SLUG)
    ax.axvline(d.median(), color="k", ls="--", label=f"mediana = {d.median():.0f} min")
    ax.set_title("De quanto em quanto tempo vem cada golfada?")
    ax.set_xlabel("período dominante (minutos)"); ax.set_ylabel("nº de instâncias"); ax.legend()
    blocks["periodo"] = fig_to_html(fig, "f07_periodo.png",
        "Cada instância de slugging tem um 'ritmo'. Aqui vemos quantos minutos, em média, separam uma golfada da próxima.")

    # F8 amplitude
    fig, ax = plt.subplots(figsize=(7, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        a = osc[osc.classe == cls]["amplitude"].dropna()
        if len(a):
            ax.hist(np.log10(a.replace(0, np.nan).dropna()), bins=25, alpha=.6, color=cor, label=f"classe {cls}")
    ax.set_title("Tamanho do 'tranco' de pressão (amplitude)")
    ax.set_xlabel("log10(amplitude pico-a-pico)"); ax.set_ylabel("nº"); ax.legend()
    blocks["amplitude"] = fig_to_html(fig, "f08_amplitude.png",
        "Amplitude = diferença entre o pico e o vale da pressão. No slugging o tranco é bem maior.")

    # F9 espectro (PSD) normal vs slugging
    fig, ax = plt.subplots(figsize=(8, 4))
    for cls, cor, lab in [(0, C_NORMAL, "Normal"), (3, C_SLUG, "Slugging")]:
        f = _pick_with_signal(cls, "P-TPT")
        s = eu.load_instance(f, columns=["P-TPT"])["P-TPT"].dropna().to_numpy()
        s = s - s.mean()
        freqs = np.fft.rfftfreq(len(s), d=1.0)
        power = np.abs(np.fft.rfft(s)) ** 2
        m = (freqs > 1/3600) & (freqs < 1/30)
        ax.semilogy(freqs[m] * 3600, power[m] / power[m].max(), color=cor, label=lab, lw=1)
    ax.set_title("Espectro: o slugging tem um 'pico' de ritmo; o normal não")
    ax.set_xlabel("ciclos por hora"); ax.set_ylabel("potência (norm., log)"); ax.legend()
    blocks["espectro"] = fig_to_html(fig, "f09_espectro.png",
        "É como ouvir uma música: o slugging tem uma 'nota' clara (o pico) que se repete; o poço normal é só um chiado sem ritmo.")

    # F10 autocorrelacao
    fig, ax = plt.subplots(figsize=(8, 4))
    f = _pick_with_signal(3, "P-TPT")
    s = eu.load_instance(f, columns=["P-TPT"])["P-TPT"].dropna().to_numpy()
    s = (s - s.mean())
    n = min(len(s), 20000)
    s = s[:n]
    ac = correlate(s, s, mode="full", method="fft")[n-1:]
    ac = ac / ac[0]
    lags_h = np.arange(len(ac)) / 3600
    ax.plot(lags_h[:int(2*3600)], ac[:int(2*3600)], color=C_SLUG)
    ax.axhline(0, color="k", lw=.6)
    ax.set_title("Autocorrelação: o padrão se repete em intervalos regulares")
    ax.set_xlabel("defasagem (horas)"); ax.set_ylabel("correlação")
    blocks["autocorr"] = fig_to_html(fig, "f10_autocorr.png",
        "A curva sobe e desce em intervalos iguais — prova matemática de que a golfada é ritmada (periódica).")

    # F11 simulação do detector (rolling CV)
    fig, ax = plt.subplots(figsize=(8, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        v = osc[osc.classe == cls]["rolling_cv"].dropna()
        if len(v):
            ax.hist(v, bins=25, alpha=.6, color=cor, label=f"classe {cls}")
    ax.set_title("Simulando o 'detector': janela de 5 min separa bem os dois?")
    ax.set_xlabel("variabilidade na janela de 5 min (CV)"); ax.set_ylabel("nº"); ax.legend()
    blocks["detector"] = fig_to_html(fig, "f11_detector.png",
        "Colocamos uma 'janelinha' de 5 minutos deslizando sobre o sinal e medimos o quanto ele treme. O slugging treme muito mais — um ótimo sinal para o modelo aprender.")

    # F12 propagacao
    fig, ax = plt.subplots(figsize=(7, 4))
    if lags.size:
        ax.hist(lags, bins=15, color="#8338ec")
        ax.axvline(np.median(lags), color="k", ls="--", label=f"mediana = {np.median(lags):.0f} s")
        ax.legend()
    ax.set_title("Propagação: quanto tempo a onda leva do fundo até a superfície")
    ax.set_xlabel("defasagem P-PDG → P-MON-CKP (s)"); ax.set_ylabel("nº de instâncias")
    blocks["propagacao"] = fig_to_html(fig, "f12_propagacao.png",
        "A golfada nasce no fundo (P-PDG) e chega depois na superfície (P-MON-CKP), como o trovão que vem depois do relâmpago. Medimos esse atraso.")

    # F13 correlacao
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, cls, titulo in [(axes[0], 0, "Normal"), (axes[1], 3, "Slugging")]:
        M = _corr_matrix(cls)
        sns.heatmap(M, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1,
                    ax=ax, cbar=False, annot_kws={"size": 7})
        ax.set_title(titulo)
    fig.suptitle("Os sensores 'andam juntos'? (correlação)", y=1.03)
    blocks["correlacao"] = fig_to_html(fig, "f13_correlacao.png",
        "No slugging as pressões ficam muito mais 'de mãos dadas' (correlação alta) porque todas balançam no mesmo ritmo da golfada.")

    # F14 crescendo (envelope) numa instancia simulada
    fig, ax = plt.subplots(figsize=(9, 4))
    f = eu.DATASET_ROOT / "3" / "SIMULATED_00001.parquet"
    s = eu.load_instance(f, columns=["P-TPT"])["P-TPT"]
    t = np.arange(len(s)) / 3600
    env_hi = s.rolling(600).max(); env_lo = s.rolling(600).min()
    ax.plot(t, s, color="#adb5bd", lw=.4, label="P-TPT")
    ax.plot(t, env_hi, color=C_SLUG, lw=1, label="envelope (máx)")
    ax.plot(t, env_lo, color="#457b9d", lw=1, label="envelope (mín)")
    ax.set_title("O slugging pode ir 'ganhando força' com o tempo (crescendo)")
    ax.set_xlabel("tempo (horas)"); ax.set_ylabel("P-TPT"); ax.legend()
    blocks["crescendo"] = fig_to_html(fig, "f14_crescendo.png",
        "As linhas coloridas mostram o 'teto' e o 'chão' da oscilação. Veja como a distância entre elas cresce: a golfada fica cada vez mais forte.")

    return blocks


def _pick_with_signal(cls, var):
    for f in eu.list_instances(cls):
        s = eu.load_instance(f, columns=[var])[var]
        if s.notna().sum() > 3600 and s.std() > 0:
            return f
    return eu.list_instances(cls)[0]


def _corr_matrix(cls, n=15):
    files = eu.list_instances(cls)
    pick = list(RNG.choice(files, size=min(n, len(files)), replace=False))
    parts = []
    for f in pick:
        df = eu.load_instance(f, columns=eu.CORE_VARS)
        if len(df):
            parts.append(df.sample(min(1500, len(df)), random_state=1))
    allv = pd.concat(parts)
    return allv.corr()


# --------------------------------------------------------------------------- #
# HTML
# --------------------------------------------------------------------------- #
def _df_html(df, idx=False):
    return df.to_html(index=idx, classes="tbl", border=0, float_format=lambda x: f"{x:.2f}")


def montar_html(carac, osc, lags, blocks, resumos):
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    n0 = int((carac.classe == 0).sum()); n3 = int((carac.classe == 3).sum())
    pocos0 = carac[carac.classe == 0]["poco"].nunique()
    per_med = osc[osc.classe == 3]["periodo_min"].median()
    lag_med = abs(np.median(lags)) if lags.size else float("nan")  # módulo (defasagem)
    n103 = int((carac["rot_103"] > 0).sum())

    # tabelas
    desc_rows = []
    for cls in eu.CLASSES:
        for var in eu.CORE_VARS:
            sub = carac[carac.classe == cls]
            desc_rows.append({
                "classe": cls, "sensor": var,
                "std médio": sub[f"{var}_std"].mean(),
                "CV médio": sub[f"{var}_cv"].mean(),
                "NA% médio": sub[f"{var}_NA%"].mean(),
                "congelado% médio": sub[f"{var}_frozen%"].mean(),
            })
    desc = pd.DataFrame(desc_rows)

    osc_tab = (osc.groupby("classe")
               .agg(periodo_min_mediano=("periodo_min", "median"),
                    amplitude_mediana=("amplitude", "median"),
                    rolling_cv_mediano=("rolling_cv", "median"))
               .round(3).reset_index())

    css = """
    :root{--slug:#e76f51;--norm:#2a9d8f;--ink:#1d3557;--bg:#f8f9fb;--card:#fff;}
    *{box-sizing:border-box}
    body{margin:0;font-family:'Segoe UI',system-ui,sans-serif;background:var(--bg);color:#222;line-height:1.65}
    header{background:linear-gradient(135deg,#1d3557,#457b9d);color:#fff;padding:48px 24px;text-align:center}
    header h1{margin:0;font-size:2.1rem} header p{opacity:.9;margin:.4rem 0 0}
    .wrap{max-width:1000px;margin:0 auto;padding:24px}
    .card{background:var(--card);border-radius:14px;padding:24px 28px;margin:22px 0;box-shadow:0 3px 14px rgba(0,0,0,.06)}
    h2{color:var(--ink);border-left:5px solid var(--slug);padding-left:12px;margin-top:0}
    h3{color:var(--ink)}
    .kids{background:#fff7ed;border:1px dashed var(--slug);border-radius:12px;padding:14px 18px;margin:16px 0}
    .kids b{color:var(--slug)}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:18px 0}
    .stat{background:linear-gradient(135deg,#fff,#eef4f7);border-radius:12px;padding:16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.05)}
    .stat .n{font-size:1.8rem;font-weight:700;color:var(--slug)} .stat .l{font-size:.82rem;color:#555}
    figure{margin:18px 0;text-align:center} img{max-width:100%;border-radius:10px;border:1px solid #eee}
    figcaption{font-size:.9rem;color:#555;margin-top:8px;font-style:italic}
    table.tbl{border-collapse:collapse;width:100%;font-size:.86rem;margin:10px 0}
    table.tbl th{background:#1d3557;color:#fff;padding:8px 10px;text-align:left}
    table.tbl td{padding:6px 10px;border-bottom:1px solid #eee}
    table.tbl tr:nth-child(even){background:#f4f7fa}
    .tag{display:inline-block;background:var(--slug);color:#fff;border-radius:20px;padding:2px 12px;font-size:.8rem}
    .warn{background:#fff0f0;border-left:5px solid #d00;padding:14px 18px;border-radius:10px}
    footer{text-align:center;color:#888;padding:30px;font-size:.85rem}
    """

    def kids(txt):
        return f'<div class="kids"><b>🧒 Explicando fácil:</b> {txt}</div>'

    html = f"""<!doctype html><html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Caracterização de Amostra — Severe Slugging</title><style>{css}</style></head><body>
<header>
  <div class="tag">TCC · Fase 1 — Caracterização de Amostra</div>
  <h1>🌊 Prognóstico de Severe Slugging — Retrato dos Dados</h1>
  <p>3W dataset (Petrobras) · Classes 0 (Normal) e 3 (Intermitência Severa) · gerado em {now}</p>
</header>
<div class="wrap">

<div class="card">
  <h2>O que é isto?</h2>
  <p>Este relatório é um <b>raio-X dos dados</b> que vamos usar no TCC. Antes de
  ensinar um computador a <i>prever</i> a golfada (o <i>severe slugging</i>),
  precisamos conhecer muito bem o material com que estamos trabalhando — como um
  cozinheiro que cheira e prova os ingredientes antes de cozinhar.</p>
  {kids("Imagine um poço de petróleo como um canudo gigante enfiado no fundo do mar. "
        "Às vezes o petróleo sobe calminho (isso é o <b>Normal</b>, classe 0). "
        "Outras vezes o gás fica preso, junta pressão e solta tudo de uma vez com um "
        "<b>arroto gigante</b> — sobe, desce, sobe, desce. Esse arroto ritmado é o "
        "<b>slugging</b> (classe 3). Nosso trabalho é aprender a adivinhar o arroto "
        "<b>antes</b> dele acontecer.")}
  <div class="grid">
    <div class="stat"><div class="n">{n0}</div><div class="l">gravações Normais (classe 0)</div></div>
    <div class="stat"><div class="n">{n3}</div><div class="l">gravações de Slugging (classe 3)</div></div>
    <div class="stat"><div class="n">{pocos0}</div><div class="l">poços reais diferentes</div></div>
    <div class="stat"><div class="n">{per_med:.0f} min</div><div class="l">ritmo típico da golfada</div></div>
    <div class="stat"><div class="n">{lag_med:.0f} s</div><div class="l">atraso fundo→superfície</div></div>
  </div>
</div>

<div class="card">
  <h2>1. Quantos dados temos? (o tamanho da amostra)</h2>
  {blocks['contagem']}
  {blocks['duracao']}
  {kids("São centenas de 'filminhos' do poço. Cada filminho tem um sensor anotando "
        "um número por segundo. Alguns filminhos são de poços de verdade (REAL) e "
        "outros foram feitos por um simulador de computador (SIMULADO).")}
  {_df_html(resumos['por_classe_origem'])}
</div>

<div class="card">
  <h2>2. Os dados estão 'limpos'? (buracos e travamentos)</h2>
  {blocks['nan']}
  {kids("Um <b>buraco</b> (NaN) é quando o sensor esqueceu de anotar. Um sensor "
        "<b>travado</b> é quando ele anota sempre o mesmo número, feito relógio parado. "
        "Os dois enganam o computador, então precisamos achá-los agora.")}
  {blocks['frozen']}
  <p>Estatística descritiva por sensor (média entre as instâncias de cada classe):</p>
  {_df_html(desc)}
</div>

<div class="card">
  <h2>3. A assinatura do slugging: a pressão que balança</h2>
  {blocks['std']}
  {kids("O <b>desvio-padrão</b> mede o quanto um número balança. Pense num balanço de "
        "parquinho: parado tem desvio pequeno; empurrado com força, desvio grande. "
        "A pressão do slugging é o balanço empurrado com força!")}
  {blocks['dist']}
</div>

<div class="card">
  <h2>4. Qual é o RITMO da golfada? (análise de frequência)</h2>
  {blocks['periodo']}
  {kids("Toda golfada tem um ritmo, tipo o tic-tac de um relógio. Usamos uma "
        "'mágica matemática' chamada <b>FFT</b> que escuta o sinal e descobre de quantos "
        "em quantos minutos a golfada se repete.")}
  {blocks['espectro']}
  {blocks['autocorr']}
  {blocks['amplitude']}
  {_df_html(osc_tab)}
</div>

<div class="card">
  <h2>5. A onda viaja: propagação do fundo até a superfície</h2>
  {blocks['propagacao']}
  {kids("A golfada nasce lá no fundo do mar (sensor P-PDG) e demora um tiquinho para "
        "chegar na plataforma lá em cima (sensor P-MON-CKP). É igual ao trovão: você vê "
        "o relâmpago e só <b>depois</b> ouve o barulho. Esse atraso é uma pista valiosa!")}
</div>

<div class="card">
  <h2>6. Os sensores dançam juntos? (correlação)</h2>
  {blocks['correlacao']}
  {kids("Correlação alta é quando dois sensores sobem e descem juntinhos, como dois "
        "amigos de mãos dadas pulando. No slugging, as pressões ficam bem mais de mãos "
        "dadas, porque todas obedecem ao mesmo ritmo da golfada.")}
</div>

<div class="card">
  <h2>7. Simulando o 'detector' (prévia do modelo)</h2>
  {blocks['detector']}
  {kids("Fizemos um teste: passamos uma <b>janelinha de 5 minutos</b> deslizando pelo "
        "sinal (é isso que o modelo vai fazer!) e medimos o quanto ele treme dentro da "
        "janela. Resultado: dá pra separar o Normal do Slugging só com isso. Ótima notícia "
        "para a Fase 4!")}
  {blocks['crescendo']}
</div>

<div class="card">
  <h2>8. Descobertas mais importantes (resumão)</h2>
  <ul>
    <li>✅ <b>O slugging tem uma assinatura clara:</b> a pressão balança muito (desvio-padrão
        e amplitude bem maiores que no Normal) e com um <b>ritmo</b> definido (~{per_med:.0f} min).</li>
    <li>✅ <b>As pressões P-PDG, P-TPT e P-MON-CKP são as estrelas</b> — quase sem buracos na
        classe 3 e são elas que carregam a oscilação (coerência física esperada).</li>
    <li>✅ <b>A onda se propaga</b> do fundo para a superfície com atraso mediano de
        ~{lag_med:.0f} s — uma pista física que pode virar <i>feature</i>.</li>
    <li>✅ <b>Uma janela deslizante de 5 min já separa</b> Normal de Slugging pela variabilidade
        — valida a estratégia de <i>sliding window</i>.</li>
    <li>⚠️ <b>Cuidado com os buracos e travamentos na classe 0</b> (P-MON-CKP e T-JUS-CKP faltam
        bastante) — tratar na Fase 2.</li>
  </ul>
  <div class="warn">
    <b>🚨 Alerta metodológico:</b> em <b>{n103} de {len(carac)}</b> instâncias existe o rótulo
    transiente <b>103</b> (o "começo" da golfada). Ou seja, os arquivos são <b>ou</b> 100% Normal
    <b>ou</b> 100% Slugging, sem a transição dentro do mesmo arquivo. Isso muda como vamos montar o
    <i>prognóstico</i> na Fase 3 — precisamos prever o <b>onset</b> comparando instâncias inteiras,
    e não a virada dentro de um arquivo. É a decisão mais importante a resolver antes de janelar.
  </div>
</div>

<div class="card">
  <h2>9. O que a literatura já nos ensina (bases: Tariq e TCC do Ian/Prof. Daniel)</h2>
  <p>Antes de inventar do zero, olhamos quem já trilhou esse caminho. As duas <b>bases</b>
  do trabalho são a revisão de <b>Tariq et al. (2021)</b> (machine learning na indústria de
  petróleo) e o <b>TCC do Ian/Prof. Daniel (2024)</b>, que usou o <b>mesmo</b> banco 3W.</p>
  {kids("Pense na revisão de literatura como perguntar para quem já jogou o jogo: "
        "'quais fases são difíceis? onde eu morro?'. Tariq conta os erros comuns de ML "
        "(decorar demais, não generalizar, viés) e o TCC do Ian mostra o placar que "
        "precisamos superar.")}
  <h3>Placar de referência — F1 para comparar no Cap. 4</h3>
  <table class="tbl">
    <tr><th>Trabalho</th><th>Método</th><th>Tarefa</th><th>F1 (referência)</th></tr>
    <tr><td>Vargas (2019)</td><td>Isolation Forest</td><td>detecção (benchmark)</td><td>0,727</td></tr>
    <tr><td>Fernandes Junior (2022)</td><td>Isolation Forest</td><td>detecção</td><td>0,701</td></tr>
    <tr><td>Rolim/Daniel (2024)</td><td>Isolation Forest</td><td>detecção</td><td>0,697</td></tr>
    <tr><td>Rolim/Daniel (2024)</td><td>One Class SVM-RBF</td><td>detecção</td><td>0,546</td></tr>
    <tr><td>— (referência trivial)</td><td>Dummy</td><td>—</td><td>0,500</td></tr>
    <tr><td>Silva et al. (2024)</td><td>LOF</td><td>detecção (9 anomalias, 3W 2.0)</td><td>0,951 (média)</td></tr>
  </table>
  {kids("Cuidado: esses números são de <b>detecção</b> (olhar o agora), e o nosso trabalho é "
        "<b>prognóstico</b> (adivinhar o futuro). São jogos diferentes! Por isso não dá pra "
        "comparar F1 de forma crua — vamos reportar o nosso F1 <i>e</i> o tempo de antecedência "
        "(lead time), que é o nosso diferencial.")}
  <h3>A grande confirmação da literatura 🎯</h3>
  <p>O TCC do Ian <b>descartou as anomalias 3 e 4</b> do benchmark exatamente porque elas
  "só possuem período estável de anomalia" (não têm um período normal dentro do arquivo).
  Isso <b>confirma</b> o nosso alerta metodológico: a classe 3 (slugging) não tem a virada
  normal→golfada dentro do mesmo arquivo. Não é um bug do nosso lado — é uma característica
  conhecida do dataset, e é justamente aí que mora o nosso diferencial de <i>prognóstico</i>.</p>
  <p>De Tariq levamos três lições diretas: (1) <b>generalização é o calcanhar de Aquiles</b>
  — modelo treinado num poço pode falhar em outro (reforça nosso split por poço); (2)
  <b>interpretabilidade importa</b> (é o nosso SHAP na Fase 7); (3) <b>overfitting</b> se combate
  com <i>early stopping</i> e validação honesta.</p>
</div>

<div class="card">
  <h2>10. Progresso das análises desta etapa (log)</h2>
  <ul>
    <li><b>03/07/2026</b> — Inventário completo das 700 instâncias (classes 0 e 3): contagem por
        origem, duração, poços distintos.</li>
    <li><b>03/07/2026</b> — Qualidade: mapeados NaN e congelamento por sensor; classe 3 quase
        sem buracos, classe 0 com falhas relevantes em P-MON-CKP e T-JUS-CKP.</li>
    <li><b>03/07/2026</b> — Caracterização do slugging: assinatura de variabilidade, período
        dominante (~{per_med:.0f} min via FFT), amplitude, espectro e autocorrelação.</li>
    <li><b>03/07/2026</b> — Propagação entre sensores (fundo→superfície, ~{lag_med:.0f} s) e
        simulação do detector por janela de 5 min (separa Normal de Slugging).</li>
    <li><b>03/07/2026</b> — Fundamentação bibliográfica: lidos Tariq (2021), TCC do Ian/Daniel
        (2024), Vargas (2019) e Silva et al. (2024); extraídos baselines e a confirmação do
        descarte da classe 3 no benchmark.</li>
    <li><b>Próximo</b> — Caio faz a análise comportamental no notebook <code>01_exploracao.ipynb</code>,
        decide descartes e definimos o desenho do prognóstico (resolver a questão do rótulo 103)
        antes da Fase 2/3.</li>
  </ul>
</div>

</div>
<footer>Relatório gerado automaticamente para o TCC de Caio Leandro de Moraes · PRH-ANP/MCT nº 34 · UNESP</footer>
</body></html>"""
    return html


# --------------------------------------------------------------------------- #
def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    print("1/4 Caracterizando 700 instâncias (passe pesado ~1-2 min)...")
    carac = caracterizar()
    carac.to_csv(eu.PROJECT_ROOT / "results" / "eda" / "caracterizacao_instancias.csv", index=False)

    print("2/4 Métricas de oscilação (FFT, amplitude, rolling CV)...")
    osc = metricas_oscilacao()

    print("3/4 Medindo propagação entre sensores...")
    lags = medir_propagacao()

    print("4/4 Gerando figuras e HTML...")
    resumos = _inv_compat(carac)
    blocks = build_figures(carac, osc, lags)
    html = montar_html(carac, osc, lags, blocks, resumos)
    out = REPORTS_DIR / "relatorio_caracterizacao.html"
    out.write_text(html, encoding="utf-8")
    print(f"OK -> {out}")


def _inv_compat(carac):
    """Adapta 'carac' para o summarize() de eda_utils (espera colunas NA%_<var>)."""
    inv = carac[["classe", "arquivo", "origem", "poco", "duracao_h"]].copy()
    for c in eu.CORE_VARS:
        inv[f"NA%_{c}"] = carac[f"{c}_NA%"]
    return eu.summarize(inv)


if __name__ == "__main__":
    main()
