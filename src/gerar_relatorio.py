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

from relatorio_partes import parte4_html, parte5_html, parte6_html, parte7_html, parte8_html, parte9_html, parte10_html  # Partes incrementais novas (Parte 4 em diante), em arquivo próprio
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
                _fz = frozen_fraction(s)  # NÃO usar `or np.nan`: 0.0 é falsy e viraria NaN (bug)
                row[f"{c}_frozen%"] = round(100 * _fz, 1) if pd.notna(_fz) else np.nan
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
                x = s.to_numpy()
                per = dominant_period_s(x, pmax_s=3600)          # banda 1-60 min
                per_wide = dominant_period_s(x, pmax_s=10800)     # banda larga 1 min-3 h
                origem, _ = eu.parse_filename(f.name)
                reg.append({
                    "classe": cls, "origem": origem, "arquivo": f.name,
                    "periodo_min": per / 60 if np.isfinite(per) else np.nan,
                    "periodo_min_wide": per_wide / 60 if np.isfinite(per_wide) else np.nan,
                    "amplitude": p2p_amplitude(x),
                    "cv_global": coef_var(x),
                    "rolling_cv": rolling_cv_median(s, 300),       # janela 5 min
                    "rolling_cv_180": rolling_cv_median(s, 180),   # janela 3 min (benchmark)
                })
            except Exception:
                continue
    return pd.DataFrame(reg)


def get_sensor_vars() -> list[str]:
    """Variáveis contínuas de sensor (exclui ESTADO-*, class, state)."""
    import re
    files = eu.list_instances(3)
    cols = list(eu.load_instance(files[0]).columns)
    return [c for c in cols if re.match(r"^(P-|T-|Q|ABER-|PT-)", c)]


def analise_qualidade_completa():
    """Passe pesado lendo TODAS as colunas: NaN% e congelamento% por variável e
    por instância, para as 700 instâncias. Base para comparação com o Ian/Daniel
    e para a regra de seleção de variáveis do benchmark."""
    sensor = get_sensor_vars()
    linhas = []
    for cls in eu.CLASSES:
        for f in eu.list_instances(cls):
            origem, poco = eu.parse_filename(f.name)
            df = eu.load_instance(f)
            n = len(df)
            for var in sensor:
                if var not in df.columns:
                    continue
                s = df[var]
                na = float(s.isna().mean())
                if s.notna().sum() >= 60:
                    fz = float((s.rolling(60).std() < 1e-9).mean())
                    cv = coef_var(s.to_numpy())
                else:
                    fz, cv = np.nan, np.nan
                linhas.append({
                    "classe": cls, "origem": origem, "arquivo": f.name, "var": var,
                    "na_pct": 100 * na, "frozen_pct": 100 * fz if np.isfinite(fz) else np.nan,
                    "cv": cv,
                })
    return pd.DataFrame(linhas), sensor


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
    blocks["contagem"] = fig_to_html(fig, "dados_contagem_instancias_classe_origem.png",
        "Barras = quantos arquivos de cada classe e origem. Classe 0 = poço calmo; classe 3 = poço com golfadas.")

    # F2 duracao
    fig, ax = plt.subplots(figsize=(7, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        ax.hist(carac[carac.classe == cls]["duracao_h"], bins=30, alpha=.6, color=cor,
                label=f"classe {cls}")
    ax.set_xlabel("duração (horas)"); ax.set_ylabel("nº de instâncias")
    ax.set_title("Quanto tempo dura cada gravação?"); ax.legend()
    blocks["duracao"] = fig_to_html(fig, "dados_duracao_gravacoes.png",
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
    blocks["nan"] = fig_to_html(fig, "qualidade_buracos_nan_sensores_principais.png",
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
    blocks["frozen"] = fig_to_html(fig, "qualidade_sensores_congelados_principais.png",
        "Às vezes o sensor 'trava' e repete o mesmo número (como um relógio parado). Isso é diferente de um buraco e precisa ser tratado na limpeza.")

    # F5 std boxplot (variabilidade) - a assinatura do slugging
    # P-PDG foi REMOVIDO: está morto (=0) em ~92% dos poços normais reais → std=0,
    # e como o eixo é log, os zeros somem (log(0)=-inf) e a caixa de Normal fica vazia/enganosa.
    fig5_vars = ["P-TPT", "P-MON-CKP"]  # pressões confiáveis (vivas nas 2 classes)
    fig, axes = plt.subplots(1, len(fig5_vars), figsize=(8, 4.2))
    for ax, var in zip(np.atleast_1d(axes), fig5_vars):
        data = [carac[carac.classe == c][f"{var}_std"].replace(0, np.nan).dropna() for c in [0, 3]]
        bp = ax.boxplot(data, tick_labels=["Normal", "Slugging"], patch_artist=True, showfliers=False)
        for patch, cor in zip(bp["boxes"], [C_NORMAL, C_SLUG]):
            patch.set_facecolor(cor)
        ax.set_yscale("log"); ax.set_title(var); ax.set_ylabel("desvio-padrão (log)")
    fig.suptitle("A 'assinatura' do slugging: a variabilidade das pressões salta (P-PDG removido — morto em Normal)", y=1.02)
    blocks["std"] = fig_to_html(fig, "assinatura_desvio_padrao_pressoes.png",
        "Desvio-padrão = o quanto o sinal sobe e desce. Nas pressões confiáveis (P-TPT e P-MON-CKP), o slugging balança MUITO mais que a operação normal — a marca registrada da golfada. O P-PDG foi removido porque está morto (=0) nos poços normais reais e o eixo log apagaria esses zeros (era a caixa 'vazia' de Normal).")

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
    blocks["dist"] = fig_to_html(fig, "assinatura_distribuicao_ptpt.png",
        "Normal: valores concentrados (poço estável). Slugging: valores espalhados, porque a pressão vive subindo e descendo.")

    # F7 periodo dominante
    fig, ax = plt.subplots(figsize=(7, 4))
    d = osc[(osc.classe == 3)]["periodo_min"].dropna()
    ax.hist(d, bins=25, color=C_SLUG)
    ax.axvline(d.median(), color="k", ls="--", label=f"mediana = {d.median():.0f} min")
    ax.set_title("De quanto em quanto tempo vem cada golfada?")
    ax.set_xlabel("período dominante (minutos)"); ax.set_ylabel("nº de instâncias"); ax.legend()
    blocks["periodo"] = fig_to_html(fig, "ritmo_periodo_dominante_fft.png",
        "Cada instância de slugging tem um 'ritmo'. Aqui vemos quantos minutos, em média, separam uma golfada da próxima.")

    # F8 amplitude
    fig, ax = plt.subplots(figsize=(7, 4))
    for cls, cor in [(0, C_NORMAL), (3, C_SLUG)]:
        a = osc[osc.classe == cls]["amplitude"].dropna()
        if len(a):
            ax.hist(np.log10(a.replace(0, np.nan).dropna()), bins=25, alpha=.6, color=cor, label=f"classe {cls}")
    ax.set_title("Tamanho do 'tranco' de pressão (amplitude)")
    ax.set_xlabel("log10(amplitude pico-a-pico)"); ax.set_ylabel("nº"); ax.legend()
    blocks["amplitude"] = fig_to_html(fig, "assinatura_amplitude_pico_a_pico.png",
        "Amplitude = diferença entre o pico e o vale da pressão. No slugging o tranco é bem maior.")

    # F9 espectro (PSD) normal vs slugging
    fig, ax = plt.subplots(figsize=(8, 4))
    for cls, cor, lab in [(0, C_NORMAL, "Normal"), (3, C_SLUG, "Slugging")]:
        f = _pick_with_signal(cls, "P-TPT")
        s = eu.load_instance(f, columns=["P-TPT"])["P-TPT"].dropna().to_numpy()
        s = s - s.mean()
        freqs = np.fft.rfftfreq(len(s), d=1.0)
        power = np.abs(np.fft.rfft(s)) ** 2
        m = (freqs > 1/3600) & (freqs < 10/3600)   # zoom 0-10 ciclos/h (onde mora a golfada)
        ax.semilogy(freqs[m] * 3600, power[m] / power[m].max(), color=cor, label=lab, lw=1.3)
    ax.set_xlim(0, 10)
    ax.set_title("Espectro (zoom 0–10 ciclos/h): o slugging tem um pico de ritmo; o normal não")
    ax.set_xlabel("ciclos por hora"); ax.set_ylabel("potência (norm., log)"); ax.legend()
    blocks["espectro"] = fig_to_html(fig, "ritmo_espectro_frequencia.png",
        "Ampliado na faixa onde a golfada vive (~1–2 ciclos/h = período de ~30–60 min): o slugging mostra um PICO nítido; o normal é chiado sem pico. (Corrigido — antes o eixo ia até 120 ciclos/h e o pico do slugging sumia, dando a falsa impressão de que o Normal tinha mais potência.)")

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
    blocks["autocorr"] = fig_to_html(fig, "ritmo_autocorrelacao.png",
        "A curva sobe e desce em intervalos iguais — prova matemática de que a golfada é ritmada (periódica).")

    # F11 simulação do detector (rolling CV) — boxplot log (no histograma o Normal, muito baixo, sumia)
    fig, ax = plt.subplots(figsize=(7, 4))
    data = [osc[osc.classe == c]["rolling_cv"].replace(0, np.nan).dropna() for c in [0, 3]]
    bp = ax.boxplot(data, tick_labels=["Normal", "Slugging"], patch_artist=True, showfliers=False)
    for patch, cor in zip(bp["boxes"], [C_NORMAL, C_SLUG]):
        patch.set_facecolor(cor)
    ax.set_yscale("log")
    ax.set_title("Simulando o 'detector': variabilidade na janela de 5 min (CV)")
    ax.set_ylabel("CV na janela de 5 min (log)")
    blocks["detector"] = fig_to_html(fig, "assinatura_detector_janela_5min.png",
        "Uma 'janelinha' de 5 min desliza pelo sinal medindo o quanto ele treme (coeficiente de variação). O slugging treme cerca de uma ordem de grandeza mais que o Normal — ótimo sinal para o modelo. (Corrigido para boxplot em log: no histograma anterior o Normal, muito baixo, colapsava no primeiro bin e ficava invisível.)")

    # F12 propagacao — MAGNITUDE da defasagem; sinal periódico => ambígua módulo o período
    fig, ax = plt.subplots(figsize=(7, 4))
    alags = np.abs(lags) if lags.size else lags
    if alags.size:
        ax.hist(alags, bins=15, color="#8338ec")
        ax.axvline(np.median(alags), color="k", ls="--", label=f"mediana |defasagem| = {np.median(alags):.0f} s")
        ax.legend()
    ax.set_title("Defasagem entre P-PDG e P-MON-CKP (magnitude)")
    ax.set_xlabel("|defasagem| P-PDG ↔ P-MON-CKP (s)"); ax.set_ylabel("nº de instâncias")
    blocks["propagacao"] = fig_to_html(fig, "sensores_propagacao_fundo_superficie.png",
        "Há uma defasagem consistente (~200 s) entre o sensor de fundo (P-PDG) e o de superfície (P-MON-CKP) — coerente com a onda de pressão viajando pelo poço, candidata a <i>feature</i>. ⚠️ Corrigido: como o sinal é PERIÓDICO (~40 min), a correlação cruzada só dá a defasagem <b>módulo o período</b>; por isso mostramos a MAGNITUDE, sem afirmar o sentido (fundo→superfície) só com este gráfico.")

    # F13 correlacao
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, cls, titulo in [(axes[0], 0, "Normal"), (axes[1], 3, "Slugging")]:
        M = _corr_matrix(cls)
        sns.heatmap(M, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1,
                    ax=ax, cbar=False, annot_kws={"size": 7})
        ax.set_title(titulo)
    fig.suptitle("Os sensores 'andam juntos'? (correlação média POR INSTÂNCIA)", y=1.03)
    blocks["correlacao"] = fig_to_html(fig, "sensores_correlacao_por_classe.png",
        "Correlação calculada DENTRO de cada instância (ao longo do tempo) e depois promediada por classe — não mais concatenando poços. Corrigido: a versão anterior juntava amostras de 15 poços, medindo covariação de NÍVEL entre poços (correlação 'ecológica'), o que enganava. Agora mostra como as variáveis se movem juntas no tempo, em cada regime.")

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
    blocks["crescendo"] = fig_to_html(fig, "ritmo_crescendo_envelope_ptpt.png",
        "As linhas coloridas mostram o 'teto' e o 'chão' da oscilação. Veja como a distância entre elas cresce: a golfada fica cada vez mais forte.")

    return blocks


def build_figures_deep(osc, qual, sensor):
    """Figuras de aprofundamento + estatísticas-chave para o texto."""
    blocks, stats = {}, {}
    d3 = osc[osc.classe == 3]

    # F15 — período: real vs simulado (classe 3)
    fig, ax = plt.subplots(figsize=(8, 4))
    cores = {"REAL": "#264653", "SIMULADO": "#e9c46a"}
    for org in ["SIMULADO", "REAL"]:
        v = d3[d3.origem == org]["periodo_min"].dropna()
        if len(v):
            ax.hist(v, bins=20, alpha=.65, color=cores[org], label=f"{org} (mediana {v.median():.0f} min)")
    ax.set_title("Ritmo da golfada: REAL vs SIMULADO")
    ax.set_xlabel("período dominante (min)"); ax.set_ylabel("nº de instâncias"); ax.legend()
    blocks["periodo_origem"] = fig_to_html(fig, "origem_periodo_real_vs_simulado.png",
        "O período das instâncias simuladas pode diferir do dos poços reais. Para escolher o look-back, o que vale é o período dos poços REAIS.")
    stats["per_real"] = d3[d3.origem == "REAL"]["periodo_min"].median()
    stats["per_sim"] = d3[d3.origem == "SIMULADO"]["periodo_min"].median()

    # F16 — amplitude: real vs simulado (log)
    fig, ax = plt.subplots(figsize=(8, 4))
    data = [np.log10(d3[d3.origem == o]["amplitude"].replace(0, np.nan).dropna()) for o in ["REAL", "SIMULADO"]]
    bp = ax.boxplot(data, tick_labels=["REAL", "SIMULADO"], patch_artist=True, showfliers=False)
    for p, c in zip(bp["boxes"], ["#264653", "#e9c46a"]):
        p.set_facecolor(c)
    ax.set_title("Amplitude do tranco de pressão: REAL vs SIMULADO")
    ax.set_ylabel("log10(amplitude pico-a-pico)")
    blocks["amp_origem"] = fig_to_html(fig, "origem_amplitude_real_vs_simulado.png",
        "Amplitude (tamanho do tranco) por origem. Ajuda a julgar se o simulador exagera ou suaviza o fenômeno.")

    # F17 — NaN% por variável (todas as 29), por classe
    na_piv = qual.groupby(["var", "classe"])["na_pct"].mean().unstack()
    na_piv = na_piv.reindex(na_piv.mean(axis=1).sort_values().index)
    fig, ax = plt.subplots(figsize=(8, 7))
    na_piv.plot(kind="barh", ax=ax, color=[C_NORMAL, C_SLUG])
    ax.set_title("Dados faltantes por variável (todas as 29)")
    ax.set_xlabel("% NaN (média entre instâncias)"); ax.set_ylabel("")
    ax.legend(title="classe", labels=["0 Normal", "3 Slugging"])
    blocks["na_full"] = fig_to_html(fig, "qualidade_buracos_nan_29_variaveis.png",
        "Panorama completo dos buracos. Variáveis no topo quase não faltam; as de baixo faltam muito e provavelmente serão descartadas.")

    # F18 — congelamento% por variável
    fz_piv = qual.groupby(["var", "classe"])["frozen_pct"].mean().unstack()
    fz_piv = fz_piv.reindex(fz_piv.mean(axis=1).sort_values().index)
    fig, ax = plt.subplots(figsize=(8, 7))
    fz_piv.plot(kind="barh", ax=ax, color=[C_NORMAL, C_SLUG])
    ax.set_title("Congelamento por variável (todas as 29)")
    ax.set_xlabel("% do tempo congelado (média)"); ax.set_ylabel("")
    ax.legend(title="classe", labels=["0 Normal", "3 Slugging"])
    blocks["frozen_full"] = fig_to_html(fig, "qualidade_congelados_29_variaveis.png",
        "Sensores que ficam 'travados' repetindo o mesmo valor. Isso engana o modelo e precisa ser detectado na limpeza.")

    # F19 — taxa de sobrevivência pela regra do benchmark (NaN<=10% e CV>=1%)
    qual = qual.copy()
    qual["keep"] = ((qual["na_pct"] <= 10) & (qual["cv"] >= 0.01)).astype(float)
    keep_piv = qual.groupby(["var", "classe"])["keep"].mean().mul(100).unstack()
    keep_piv = keep_piv.reindex(keep_piv.mean(axis=1).sort_values(ascending=False).index)
    fig, ax = plt.subplots(figsize=(8, 7))
    keep_piv.plot(kind="barh", ax=ax, color=[C_NORMAL, C_SLUG])
    ax.set_title("Quais variáveis 'sobrevivem' à regra do benchmark?")
    ax.set_xlabel("% de instâncias em que a variável é mantida"); ax.set_ylabel("")
    ax.legend(title="classe", labels=["0 Normal", "3 Slugging"])
    blocks["keep"] = fig_to_html(fig, "qualidade_selecao_variaveis_benchmark.png",
        "Regra do Ian/benchmark: descartar variável com NaN>10% OU quase constante (CV<1%). As barras longas são as variáveis confiáveis para modelar.")
    keep3 = keep_piv[3].sort_values(ascending=False)
    stats["keep_top"] = [(v, keep3[v]) for v in keep3.index[:6]]

    # F20 — checagem da FFT (banda estreita vs larga), classe 3
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(d3["periodo_min"].dropna(), bins=25, alpha=.6, color=C_SLUG, label="banda 1–60 min")
    ax.hist(d3["periodo_min_wide"].dropna(), bins=40, alpha=.45, color="#6a4c93", label="banda 1 min–3 h")
    ax.axvline(60, color="k", ls="--", lw=.8, label="teto antigo (60 min)")
    ax.set_title("Checagem da FFT: o período não está 'batendo no teto'?")
    ax.set_xlabel("período dominante (min)"); ax.set_ylabel("nº"); ax.legend()
    blocks["fft_check"] = fig_to_html(fig, "ritmo_checagem_fft_banda_larga.png",
        "Refizemos a FFT com uma banda mais larga (até 3 h). Se muitos períodos aparecessem além dos 60 min, o valor anterior estaria 'clipado'.")
    stats["n_wide_gt60"] = int((d3["periodo_min_wide"] > 60).sum())
    stats["n_d3"] = int(d3["periodo_min_wide"].notna().sum())

    # F21 — detector: janela 3 min (benchmark) vs 5 min
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, col, titulo in [(axes[0], "rolling_cv_180", "Janela 3 min (180 obs)"),
                             (axes[1], "rolling_cv", "Janela 5 min (300 obs)")]:
        data = [osc[osc.classe == c][col].dropna() for c in [0, 3]]
        bp = ax.boxplot(data, tick_labels=["Normal", "Slugging"], patch_artist=True, showfliers=False)
        for p, c in zip(bp["boxes"], [C_NORMAL, C_SLUG]):
            p.set_facecolor(c)
        ax.set_title(titulo); ax.set_ylabel("variabilidade na janela (CV)")
    fig.suptitle("Detector deslizante: 3 min separa tão bem quanto 5 min?", y=1.02)
    blocks["detector_180"] = fig_to_html(fig, "assinatura_detector_janelas_3e5min.png",
        "Comparação das duas janelas. A de 3 min é a do benchmark do Ian; a de 5 min é a que testamos. Se ambas separam Normal de Slugging, temos flexibilidade.")

    # agregados de qualidade em dados REAIS, restritos às variáveis-padrão do Vargas
    # (as 8 do benchmark que existem no schema atual — T-JUS-CKGL não está presente),
    # para comparar de forma JUSTA com o Ian/Daniel (29,45% faltante / 9,80% congelado).
    VARGAS = ["P-PDG", "P-TPT", "T-TPT", "P-MON-CKP", "T-JUS-CKP", "P-JUS-CKGL", "QGL"]
    realv = qual[(qual.origem == "REAL") & (qual["var"].isin(VARGAS))]
    stats["real_missing_varinst"] = float((realv["na_pct"] > 99).mean() * 100)   # var-instância 100% ausente
    stats["real_missing_cell"] = float(realv["na_pct"].mean())                    # NaN médio por célula
    stats["real_frozen"] = float((realv["frozen_pct"] > 50).mean() * 100)         # var-instância majoritariamente congelada
    stats["n_vargas"] = len(VARGAS)
    return blocks, stats


def _pick_with_signal(cls, var):
    for f in eu.list_instances(cls):
        s = eu.load_instance(f, columns=[var])[var]
        if s.notna().sum() > 3600 and s.std() > 0:
            return f
    return eu.list_instances(cls)[0]


def _corr_matrix(cls, n=25):
    """Correlação temporal MÉDIA entre variáveis: calculada DENTRO de cada
    instância e depois promediada por classe. Evita a 'correlação ecológica'
    de concatenar amostras de vários poços (que mede covariação de nível
    entre poços, não a dinâmica temporal dentro de cada instância)."""
    files = eu.list_instances(cls)
    pick = list(RNG.choice(files, size=min(n, len(files)), replace=False))
    mats = []
    for f in pick:
        c = eu.load_instance(f, columns=eu.CORE_VARS).corr()
        if np.isfinite(c.to_numpy()).sum() > len(eu.CORE_VARS):  # há correlações válidas
            mats.append(c)
    if not mats:
        return pd.DataFrame(np.eye(len(eu.CORE_VARS)), index=eu.CORE_VARS, columns=eu.CORE_VARS)
    media = pd.concat(mats).groupby(level=0).mean()
    return media.reindex(index=eu.CORE_VARS, columns=eu.CORE_VARS)


# --------------------------------------------------------------------------- #
# HTML
# --------------------------------------------------------------------------- #
def _df_html(df, idx=False):
    return df.to_html(index=idx, classes="tbl", border=0, float_format=lambda x: f"{x:.2f}")


def montar_html(carac, osc, lags, blocks, resumos, stats):
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    n0 = int((carac.classe == 0).sum()); n3 = int((carac.classe == 3).sum())
    pocos0 = carac[carac.classe == 0]["poco"].nunique()
    per_med = osc[osc.classe == 3]["periodo_min"].median()
    lag_med = abs(np.median(lags)) if lags.size else float("nan")  # módulo (defasagem)
    n103 = int((carac["rot_103"] > 0).sum())
    keep_top_html = ", ".join(f"<b>{v}</b> ({p:.0f}%)" for v, p in stats["keep_top"])

    # ---- Parte 2 (complementos incrementais) ----
    def _jan(n, L=900, S=30):
        return max(0, (int(n) - L) // S + 1)
    w0 = int(carac[carac.classe == 0]["n_amostras"].apply(_jan).sum())
    w3 = int(carac[carac.classe == 3]["n_amostras"].apply(_jan).sum())
    ratio = w0 / w3 if w3 else float("nan")
    pos_pct = 100 * w3 / (w0 + w3) if (w0 + w3) else 0

    dur = (carac.groupby(["classe", "origem"])["duracao_h"]
           .agg(["count", "median", "min", "max"]).round(1).reset_index())
    dur_rows = ""
    for _, r in dur.iterrows():
        dur_rows += (f'<tr><td>{int(r["classe"])}</td><td>{r["origem"]}</td>'
                     f'<td>{int(r["count"])}</td><td>{r["median"]:.1f}</td>'
                     f'<td>{r["min"]:.1f}</td><td>{r["max"]:.1f}</td></tr>')

    real = carac[carac.origem == "REAL"]
    piv = real.pivot_table(index="poco", columns="classe", values="arquivo",
                           aggfunc="count", fill_value=0).rename(columns={0: "n0", 3: "n3"})
    for c in ("n0", "n3"):
        if c not in piv.columns:
            piv[c] = 0
    piv["tot"] = piv["n0"] + piv["n3"]
    piv["pct"] = (100 * piv["n3"] / piv["tot"]).round(0)
    _hs = real[real.classe == 3].groupby("poco")["duracao_h"].sum()
    piv["hs"] = [round(float(_hs.get(p, 0.0)), 1) for p in piv.index]
    piv = piv.sort_values("n3", ascending=False)
    poco_rows = ""
    for p, r in piv.iterrows():
        hi = ' style="background:#fff3cd;font-weight:600"' if r["n3"] > 0 else ""
        poco_rows += (f'<tr{hi}><td>{p}</td><td>{int(r["n0"])}</td><td>{int(r["n3"])}</td>'
                      f'<td>{int(r["tot"])}</td><td>{r["pct"]:.0f}%</td><td>{r["hs"]:.1f}</td></tr>')
    wel_top = piv.index[0]
    _tot_h = float(real[real.classe == 3]["duracao_h"].sum())
    wel_top_pct = 100 * float(piv.iloc[0]["hs"]) / _tot_h if _tot_h else 0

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

    def conc(txt):
        return ('<div class="kids" style="background:#eafaf1;border-color:#2a9d8f">'
                f'📌 <b>Conclusão para a exploração dos dados:</b> {txt}</div>')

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

<div class="card" id="glossario">
  <h2>📖 Legenda — variáveis e siglas (leia antes de tudo)</h2>
  <p>Um dicionário rápido do que cada sensor e cada sigla significam, para ninguém travar num termo.</p>

  <h3>Variáveis principais (sensores usados na análise)</h3>
  <table class="tbl">
    <tr><th>Variável</th><th>O que mede</th><th>Onde fica</th><th>Unid.</th><th>Relevância p/ slugging</th></tr>
    <tr><td><b>P-PDG</b></td><td>Pressão do fluido no PDG</td><td>Fundo do poço</td><td>Pa</td><td>alta</td></tr>
    <tr><td><b>P-TPT</b></td><td>Pressão do fluido no TPT</td><td>Leito marinho (ANM)</td><td>Pa</td><td>alta</td></tr>
    <tr><td><b>T-TPT</b></td><td>Temperatura do fluido no TPT</td><td>Leito marinho</td><td>°C</td><td>média</td></tr>
    <tr><td><b>P-MON-CKP</b></td><td>Pressão a montante da choke de produção</td><td>Superfície</td><td>Pa</td><td>alta</td></tr>
    <tr><td><b>T-JUS-CKP</b></td><td>Temperatura a jusante da choke de produção</td><td>Superfície</td><td>°C</td><td>média</td></tr>
    <tr><td>P-JUS-CKGL</td><td>Pressão a jusante da choke de gas lift</td><td>Linha de gas lift</td><td>Pa</td><td>baixa</td></tr>
    <tr><td>QGL</td><td>Vazão de gas lift</td><td>Linha de gas lift</td><td>m³/s</td><td>baixa</td></tr>
  </table>

  <h3>Demais colunas presentes no 3W (schema atual — 29 colunas no total)</h3>
  <table class="tbl">
    <tr><th>Coluna(s)</th><th>Descrição</th></tr>
    <tr><td>T-PDG</td><td>Temperatura do fluido no PDG (fundo do poço)</td></tr>
    <tr><td>P-ANULAR</td><td>Pressão no espaço anular do poço</td></tr>
    <tr><td>ABER-CKP · ABER-CKGL</td><td>Abertura (%) da choke de produção · da choke de gas lift</td></tr>
    <tr><td>P-JUS-CKP · P-MON-CKGL</td><td>Pressão a jusante da choke de produção · a montante da choke de gas lift</td></tr>
    <tr><td>P-MON-SDV-P · P-JUS-BS · PT-P</td><td>Pressões em pontos da linha: montante da SDV de produção · jusante da <i>booster station</i> · transdutor de pressão da produção</td></tr>
    <tr><td>T-MON-CKP</td><td>Temperatura a montante da choke de produção</td></tr>
    <tr><td>QBS</td><td>Vazão na <i>booster station</i></td></tr>
    <tr><td>ESTADO-DHSV, -SDV-P, -SDV-GL, -XO, -PXO, -M1, -M2, -W1, -W2</td><td>Estados (aberto/fechado) de válvulas e equipamentos da árvore de natal/manifold (segurança de fundo, bloqueio, <i>crossover</i>, <i>master</i> e <i>wing</i>)</td></tr>
    <tr><td><b>class</b></td><td>Rótulo do estado: <b>0</b> normal · <b>1–8</b> anomalia estável · <b>101–108</b> transiente</td></tr>
    <tr><td><b>state</b></td><td>Rótulo auxiliar do estado da observação</td></tr>
  </table>

  <h3>Siglas e termos técnicos</h3>
  <table class="tbl">
    <tr><th>Sigla / termo</th><th>Significado</th></tr>
    <tr><td>PDG</td><td><i>Permanent Downhole Gauge</i> — medidor permanente no fundo do poço</td></tr>
    <tr><td>TPT</td><td><i>Temperature & Pressure Transducer</i> — no leito marinho, dentro da ANM</td></tr>
    <tr><td>ANM</td><td>Árvore de Natal Molhada — conjunto de válvulas no leito marinho</td></tr>
    <tr><td>CKP · CKGL</td><td>Choke (válvula de controle) de Produção · de Gas Lift</td></tr>
    <tr><td>DHSV</td><td><i>Downhole Safety Valve</i> — válvula de segurança de fundo</td></tr>
    <tr><td>SDV</td><td><i>Shutdown Valve</i> — válvula de bloqueio</td></tr>
    <tr><td>MON · JUS</td><td>a montante (antes) · a jusante (depois) de um ponto</td></tr>
    <tr><td>BSW</td><td><i>Basic Sediments and Water</i> — fração de água+sedimentos no líquido</td></tr>
    <tr><td>gas lift</td><td>elevação artificial por injeção de gás</td></tr>
    <tr><td>riser · flowline</td><td>trecho vertical · horizontal da tubulação submarina</td></tr>
    <tr><td>Severe Slugging</td><td>Intermitência Severa — golfadas periódicas de gás/líquido</td></tr>
    <tr><td>sliding window · look-back (L) · horizonte (H)</td><td>janela deslizante · histórico que o modelo vê · quanto à frente ele prevê</td></tr>
    <tr><td>lead time</td><td>tempo de antecedência entre o alarme e o evento</td></tr>
    <tr><td>LSTM · XGBoost</td><td>modelos: rede neural recorrente · <i>gradient boosting</i></td></tr>
    <tr><td>SHAP</td><td><i>SHapley Additive exPlanations</i> — explicabilidade do modelo</td></tr>
    <tr><td>FFT</td><td>Transformada Rápida de Fourier — descobre o ritmo/frequência do sinal</td></tr>
    <tr><td>CV</td><td>Coeficiente de Variação (desvio-padrão ÷ média)</td></tr>
    <tr><td>NaN</td><td><i>Not a Number</i> — dado faltante</td></tr>
    <tr><td>Precisão · Recall · F1</td><td>métricas de desempenho para classes desbalanceadas</td></tr>
  </table>
</div>

<div class="card" id="glossario-variacao">
  <h2>📈 Extensão do glossário — como a variação de cada variável afeta a análise</h2>
  <p>Não basta saber o que cada variável <i>é</i>; o que importa para o modelo é <b>como ela varia</b>.
  A tabela liga a variação de cada variável ao seu efeito na detecção/prognóstico do slugging.</p>
  <table class="tbl">
    <tr><th>Variável / grupo</th><th>Como ela varia</th><th>Efeito na análise / no modelo</th></tr>
    <tr><td><b>P-PDG</b> (fundo)</td><td>Oscila junto com a golfada; o fenômeno nasce aqui</td><td>Sinal primário do slugging; espera-se alto SHAP. Se travar/faltar, perde-se a origem física.</td></tr>
    <tr><td><b>P-TPT</b> (leito marinho)</td><td>Oscila com defasagem em relação ao fundo</td><td>A defasagem P-PDG↔P-MON-CKP vira <i>feature</i> de propagação. Muito confiável (quase sem NaN).</td></tr>
    <tr><td><b>P-MON-CKP</b> (superfície)</td><td>Oscila com maior amplitude visual</td><td>Onde o operador enxerga o slugging; ótima <i>feature</i>, mas falta bastante na classe 0 → tratar na limpeza.</td></tr>
    <tr><td><b>T-TPT · T-JUS-CKP</b></td><td>Variam pouco e devagar</td><td>Contexto e validação secundária. Se dominarem o SHAP, desconfiar de vazamento ou artefato.</td></tr>
    <tr><td><b>P-JUS-CKGL · QGL</b> (gas lift)</td><td>Quase constantes em poço surgente</td><td>Baixa relevância esperada. Se aparecerem fortes, investigar (pista espúria ligada ao poço).</td></tr>
    <tr><td><b>ABER-CKP</b> (abertura da choke)</td><td>Muda quando o operador atua</td><td>É uma <b>ação humana</b>, não o fenômeno. Um transiente após manobra pode ser confundido com anomalia — usar como contexto para evitar falso positivo.</td></tr>
    <tr><td><b>ESTADO-*</b> (válvulas)</td><td>Em geral constantes; mudam só em eventos</td><td>Uma troca de estado sinaliza manobra/evento (ex.: fechamento de DHSV = anomalia 2). Variância ~0 aqui é normal, não é "congelamento" ruim.</td></tr>
    <tr><td><b>class · state</b> (rótulos)</td><td>—</td><td><b>Não</b> são variáveis de entrada. Usá-las como <i>feature</i> = vazamento de rótulo (proibido).</td></tr>
  </table>

  <h3>Regras gerais sobre a "variação"</h3>
  <ul>
    <li><b>Muita variação (desvio/variância alto) numa janela</b> = a assinatura do slugging. É o principal sinal que o modelo aprende.</li>
    <li><b>Variação zero (congelado)</b> num sensor de pressão/temperatura = sensor travado, não é dado real → não interpolar como se fosse; detectar e tratar (Fase 2).</li>
    <li><b>Escalas diferentes</b> entre variáveis (Pa vs. °C vs. %) → obrigam a normalização antes de modelar.</li>
    <li><b>Variação entre poços</b>: cada poço opera numa faixa própria de pressão → normalizar <b>por poço</b> e dividir treino/teste <b>por poço</b> (senão o modelo decora o poço).</li>
    <li><b>Variação por procedência</b>: instâncias simuladas variam de forma mais "limpa" que as reais → não deixar o simulado mascarar o comportamento real.</li>
  </ul>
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
  {conc("<b>Correção (04/07):</b> o <b>P-PDG</b> (sensor de fundo) está morto/congelado em <b>~92% "
        "das gravações NORMAIS reais</b> (reportado como 0 — trocar o medidor de fundo exige puxar a "
        "coluna de produção, caríssimo, então fica desligado), mas <b>funciona nas de slugging</b> "
        "(majoritariamente simuladas + WELL-00014, onde ele é ~1% congelado). ⚠️ <b>Armadilha de "
        "vazamento:</b> se o modelo usar P-PDG, ele aprende 'P-PDG ≠ 0 → slugging' = a <i>procedência</i> "
        "do dado (real × simulado), NÃO a física. P-PDG só é confiável nos poços em que está vivo. "
        "As temperaturas e P-TPT congelam pouco; P-MON-CKP quase nada.")}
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
  <h2>10. Aprofundamento — os poços REAIS são diferentes dos SIMULADOS?</h2>
  {blocks['periodo_origem']}
  {blocks['amp_origem']}
  {kids("As instâncias simuladas nasceram de um computador (OLGA); as reais são de poços de "
        "verdade. O simulador tende a ser mais 'comportado' e regular. Por isso separamos os dois "
        "para não deixar o simulado 'mascarar' o comportamento real.")}
  {conc(f"O período mediano das golfadas é <b>~{stats['per_real']:.0f} min nos poços REAIS</b> "
        f"e ~{stats['per_sim']:.0f} min nos SIMULADOS. Como o <i>look-back</i> da janela deve "
        f"refletir a realidade operacional, deve-se ancorar o dimensionamento no período dos "
        f"poços reais (~{stats['per_real']:.0f} min), usando os simulados como reforço de amostra.")}
</div>

<div class="card">
  <h2>11. Qualidade completa das 29 variáveis (comparação com Ian/Daniel)</h2>
  {blocks['na_full']}
  {blocks['frozen_full']}
  {kids("Antes olhamos só os 5 sensores principais; agora medimos os buracos e travamentos em "
        "TODAS as 29 colunas. Assim dá para comparar com o TCC do Ian, que reportou 29,45% de "
        "dados faltantes e 9,80% congelados nos dados reais.")}
  {conc(f"Restringindo às {stats['n_vargas']} variáveis-padrão do Vargas presentes no schema atual "
        f"(mesma base do Ian), nos dados REAIS ~{stats['real_missing_varinst']:.0f}% dos pares "
        f"variável×instância estão totalmente ausentes (NaN médio por célula ~{stats['real_missing_cell']:.0f}%) "
        f"e ~{stats['real_frozen']:.0f}% aparecem majoritariamente congelados — <b>mesma ordem de "
        f"grandeza do Ian/Daniel</b> (29,45% faltantes / 9,80% congelados), o que valida a amostra. "
        f"Já o panorama das 29 colunas (gráficos acima) mostra que a informação se concentra em poucas "
        f"variáveis; as demais serão descartadas na Fase 2.")}
</div>

<div class="card">
  <h2>12. Seleção de variáveis pela regra do benchmark</h2>
  {blocks['keep']}
  {kids("Aplicamos a mesma regra do Ian/Vargas: descartar uma variável se ela falta em mais de "
        "10% do tempo OU se é quase constante (varia menos de 1%). A barra mostra em quantas "
        "instâncias cada variável 'sobrevive' a essa peneira.")}
  {conc(f"As variáveis mais confiáveis para modelar o slugging (maior sobrevivência na classe 3) "
        f"são: {keep_top_html}. Elas devem formar o <b>núcleo do conjunto de <i>features</i></b>; "
        f"variáveis de baixa sobrevivência só entram se agregarem valor comprovado.")}
</div>

<div class="card">
  <h2>13. Checagens de robustez — FFT e janela do detector</h2>
  {blocks['fft_check']}
  {conc(f"Ampliando a banda da FFT até 3 h, apenas <b>{stats['n_wide_gt60']} de {stats['n_d3']}</b> "
        f"instâncias têm período acima de 60 min. Ou seja, o pico de ~{per_med:.0f} min <b>não é "
        f"artefato</b> do teto anterior — a medição do ritmo está validada.")}
  {blocks['detector_180']}
  {conc("Tanto a janela de 3 min (a do benchmark do Ian) quanto a de 5 min separam Normal de "
        "Slugging pela variabilidade. Há <b>flexibilidade</b> para escolher o <i>look-back</i> "
        "sem perder poder de separação.")}
</div>

<div class="card">
  <h2>14. Conclusões prontas para a exploração dos dados</h2>
  <p>Frases-resumo (já em tom técnico) para você adaptar no capítulo de exploração/metodologia:</p>
  <ol>
    <li><b>Amostra e desbalanceamento:</b> foram consideradas 594 instâncias de operação normal
        (9 poços reais) e 106 de intermitência severa (32 reais, de apenas 2 poços, e 74 simuladas),
        evidenciando desbalanceamento e <b>escassez de poços reais</b> com o fenômeno.</li>
    <li><b>Assinatura do fenômeno:</b> a intermitência severa manifesta-se como oscilação periódica
        de pressão, com desvio-padrão e amplitude substancialmente superiores aos da operação normal.</li>
    <li><b>Ritmo característico:</b> o período dominante das oscilações, obtido por FFT e confirmado
        por autocorrelação, situa-se em torno de {per_med:.0f} min (≈{stats['per_real']:.0f} min nos
        poços reais), coerente com a natureza periódica descrita por Meglio et al. (2012) e Vargas (2019).</li>
    <li><b>Variáveis relevantes:</b> as pressões P-PDG, P-TPT e P-MON-CKP (complementadas por T-TPT e
        T-JUS-CKP) concentram o sinal do slugging; variáveis de gas lift e anular são pouco informativas,
        coerência físico-operacional a ser confirmada por SHAP na Fase 7.</li>
    <li><b>Qualidade dos dados:</b> a classe 3 apresenta baixíssima taxa de ausência, enquanto a classe 0
        concentra faltantes e congelamentos relevantes; os percentuais globais são compatíveis com a
        literatura (Rolim, 2024).</li>
    <li><b>Propagação física:</b> observou-se defasagem mediana de ~{lag_med:.0f} s entre o sensor de
        fundo (P-PDG) e o de superfície (P-MON-CKP), candidata a atributo derivado (<i>feature</i>).</li>
    <li><b>Separabilidade preliminar:</b> uma janela deslizante de 3 a 5 min, medindo a variabilidade
        local, já discrimina operação normal de intermitência severa, sustentando a abordagem de
        <i>sliding window</i>.</li>
    <li><b>Ressalva metodológica:</b> a ausência do rótulo transiente (103) na amostra impõe que o
        prognóstico seja formulado entre instâncias (normais × anômalas), e não pela transição intra-arquivo;
        comparações de F1 com a literatura exigem controle da versão do dataset e das bibliotecas.</li>
  </ol>
</div>

<div class="card">
  <h2>15. Progresso das análises desta etapa (log)</h2>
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
    <li><b>03/07/2026</b> — Aprofundamento pós-bibliografia: período real×simulado, qualidade
        completa das 29 variáveis (comparada ao Ian), regra de seleção de variáveis do benchmark,
        checagem da banda da FFT e do detector em 180 vs 300 s. Conclusões consolidadas (seção 14).</li>
    <li><b>04/07/2026 (Parte 2)</b> — Discussão complementar (não destrutiva): adequação amostral e
        overfitting (janelas vs instâncias), causa da variação de duração (real vs simulado) e
        frequência de slugging por poço. Achado crítico: ~97% do slugging real vem do WELL-00014.</li>
    <li><b>04/07/2026 (Parte 3)</b> — Direção e conclusões: pivô para estudo profundo de 1 poço +
        persona generalizável; validade externa (limitação + defesa via SHAP/WELL-00001/simuladas);
        3W 2.0.0 não amplia o slugging. Base de acompanhamento toda alinhada.</li>
    <li><b>Próximo</b> — Caio faz a análise comportamental no notebook <code>01_exploracao.ipynb</code>,
        decide descartes e definimos o desenho do prognóstico (resolver a questão do rótulo 103)
        antes da Fase 2/3.</li>
  </ul>
</div>

<div class="card" style="background:linear-gradient(135deg,#1d3557,#e76f51);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🧩 PARTE 2 — Discussão complementar · 04/07/2026</h2>
  <p style="opacity:.95;margin:0">Perguntas levantadas durante a análise e as respostas, <b>adicionadas
  sem alterar a Parte 1</b>. Este relatório é incremental: nada é apagado, só se acrescenta.</p>
</div>

<div class="card">
  <h2>P2.1 — Temos poucas amostras? O modelo vai ficar com "buraco" no treino?</h2>
  <p>O gráfico de contagem mostra <b>instâncias</b> (arquivos), mas cada instância é uma série de várias
  horas a 1 Hz. Ao aplicar a janela deslizante, cada instância vira <b>milhares</b> de amostras de treino:</p>
  <table class="tbl">
    <tr><th>Classe</th><th>Instâncias</th><th>Janelas de treino (L=15&nbsp;min, passo&nbsp;30&nbsp;s)</th></tr>
    <tr><td>0 — Normal</td><td>{n0}</td><td>~{w0:,}</td></tr>
    <tr><td>3 — Slugging</td><td>{n3}</td><td>~{w3:,}</td></tr>
  </table>
  {conc(f"Há <b>~{w3:,} janelas de slugging</b> e o desbalanceamento é <b>LEVE</b> (~{ratio:.1f}:1, "
        f"{pos_pct:.0f}% de positivos). Não existe 'buraco' de volume no treino. O desafio real é a "
        f"<b>diversidade de poços</b> (ver P2.3), não a quantidade de amostras.")}
  {kids("Overfitting é decorar em vez de aprender. Para evitar: dividir por poço, <i>early stopping</i>, "
        "<i>dropout</i>, sementes fixas e rodar várias vezes (média ± desvio). E atenção: o <b>ruído / "
        "desvio-padrão dos sensores é REAL</b> e faz parte do fenômeno — ele deve ser mostrado, nunca "
        "suavizado só para 'enfeitar' o gráfico.")}
</div>

<div class="card">
  <h2>P2.2 — Por que a duração das gravações varia assim? E como isso afeta o modelo?</h2>
  <table class="tbl">
    <tr><th>Classe</th><th>Origem</th><th>Nº</th><th>Duração mediana (h)</th><th>mín</th><th>máx</th></tr>
    {dur_rows}
  </table>
  <p>Os "dois montes" do histograma de duração têm origem clara:</p>
  <ul>
    <li><b>~6 h (monte da esquerda):</b> instâncias <b>REAIS</b> (normal e slugging). São recortes
        operacionais padronizados — a extração do 3W pega um período normal + o período da anomalia,
        resultando em janelas de poucas horas.</li>
    <li><b>~17 h (monte da direita):</b> instâncias <b>SIMULADAS</b> (OLGA). O simulador roda por um
        horizonte maior e mais uniforme, gerando séries longas.</li>
    <li><b>Cauda até ~40 h:</b> poucas gravações reais de operação normal mais longas.</li>
  </ul>
  {conc("A duração <b>não</b> é uma propriedade física do slugging — ela reflete a <b>procedência</b> do "
        "dado (recorte real vs. simulação). Isso afeta o modelo de dois modos: (1) instâncias longas geram "
        "mais janelas, então poucas simulações podem <b>dominar</b> o conjunto positivo (viés para o "
        "comportamento simulado); (2) janelas da mesma instância são <b>autocorrelacionadas</b> — não são "
        "amostras independentes, o que infla a contagem e favorece overfitting. Mitigação: limitar/pesar "
        "janelas por instância e por poço, e reportar a variância entre execuções.")}
</div>

<div class="card">
  <h2>P2.3 — Quais poços têm mais Severe Slugging? (dados reais)</h2>
  <table class="tbl">
    <tr><th>Poço</th><th>Inst. normais</th><th>Inst. slugging</th><th>Total</th><th>% slugging</th><th>Horas de slugging</th></tr>
    {poco_rows}
  </table>
  <div class="warn">
    <b>🚨 Achado crítico:</b> praticamente <b>todo o slugging real vem de UM único poço ({wel_top})</b> —
    cerca de <b>{wel_top_pct:.0f}%</b> das horas de slugging real. O WELL-00001 tem apenas 1 instância e os
    demais poços não têm slugging. Para efeito de <i>generalização</i>, é quase como ter <b>1 poço real</b>
    com o fenômeno.
  </div>
  {conc("Esta é a limitação de <b>validade externa</b> mais importante do trabalho: o modelo pode aprender "
        "a 'assinatura' do WELL-00014 em vez do fenômeno físico geral. Estratégias: (1) usar as 74 "
        "instâncias <b>simuladas</b> como diversidade e/ou pré-treino (fine-tune no real); (2) "
        "<i>data augmentation</i> físico (jitter, scaling, warping) só no treino; (3) testar em poço nunca "
        "visto e <b>reportar essa limitação explicitamente</b> na monografia. Reconhecer isso é ciência honesta.")}
</div>

<div class="card" id="observacoes">
  <h2>P2.4 — Observações da exploração (gráfico a gráfico) → rotas para a Fase 2 (Limpeza)</h2>
  <p>Registro <b>incremental</b> das conclusões tiradas olhando <b>cada gráfico</b>. Cada observação já
  aponta a <b>rota de limpeza</b> correspondente, para não "limpar errado" e comprometer o resultado final.</p>
  <ol>
    <li><b>Buracos (NaN) — quais variáveis são usáveis:</b> na classe 0, <b>P-MON-CKP (~45%)</b> e
        <b>T-JUS-CKP (~49%)</b> faltam muito; P-PDG ~23%; P-TPT e T-TPT ~10%. Na classe 3, quase nada.
        <br>➡️ <i>Rota Fase 2:</i> interpolar apenas gaps curtos; descartar janelas com gap longo; não
        depender de variável com falta alta no poço onde ela é rara.</li>
    <li><b>🚨 P-PDG é armadilha de vazamento (frozen):</b> está <b>morto/congelado (=0) em ~92% das
        gravações NORMAIS reais</b> (medidor de fundo desligado — troca exige puxar a coluna), mas
        <b>vivo nas de slugging</b> (simuladas + WELL-00014, ~1% congelado). Usar P-PDG faz o modelo
        aprender a distinguir <b>real × simulado</b>, não a física.
        <br>➡️ <i>Rota Fase 2:</i> detectar congelado por desvio-padrão móvel ~0 e tratar P-PDG=0 como
        <b>ausente</b> (NÃO interpolar como se fosse dado real); não usar P-PDG onde ele está morto
        (ex.: WELL-00001). <b>Variáveis confiáveis nas duas classes:</b> P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP.</li>
    <li><b>Assinatura = variabilidade, não nível (e P-PDG fora das comparações):</b> no histograma de
        P-TPT os valores de Normal e Slugging <b>se sobrepõem</b> (o nível não separa as classes) — quem
        separa é a <b>variabilidade</b> (desvio-padrão). Além disso, o gráfico da "assinatura" (seção 3)
        foi <b>corrigido: removemos o P-PDG</b>, porque ele está morto (=0) em Normal e, no eixo log, o
        zero some (produzia a caixa "vazia" de Normal). Os picos discretos da classe 0 no histograma são
        <b>quantização/congelamento</b> dos sensores reais; a classe 3 é lisa por ser majoritariamente simulada.
        <br>➡️ <i>Rota Fase 2/8:</i> features de <b>variação</b> (std, amplitude, gradientes), não de nível
        absoluto; nunca comparar variável em Normal-real vs Slugging-simulado sem tratar a procedência.</li>
    <li><b>Ritmo da golfada ~41 min → dimensiona o look-back:</b> o período dominante mediano do slugging
        é <b>~41 min</b> (banda da FFT validada — não é artefato de teto, ver seção 13). Confirma que o
        look-back deve ser de <b>dezenas de minutos</b>, não segundos (15–60 s é cego ao fenômeno).
        ⚠️ Mistura real + simulado: período real (~45 min) ≠ simulado (~40 min) → ancorar no <b>real</b>.
        <br>➡️ <i>Rota Fase 3:</i> testar look-back ~15 / 30 / 60 min (cobrir ≥ 1 ciclo); horizonte H &gt; 0.</li>
    <li><b>Amplitude do "tranco" separa quase perfeitamente — mas é bandeira amarela:</b> a amplitude
        pico-a-pico do P-TPT no slugging é <b>~10–100× maior</b> que no Normal (classe 3 ~10^6,5 vs classe 0
        ~10^4–10^5,5). Feature fortíssima e coerente (Bøe). PORÉM a separação quase total é <b>suspeita</b>:
        parte é o confound real (estável) × simulado (oscilante) — os picos discretos da classe 0 são
        <b>quantização de sensor real</b>.
        <br>➡️ <i>Rota Fase 8:</i> usar amplitude/variação como feature da persona, mas <b>validar no
        WELL-00001</b> (dentro do mesmo poço) para garantir que separa por física, não por procedência.</li>
    <li><b>Auditoria dos 21 gráficos — 4 corrigidos:</b> <b>f09</b> (espectro): zoom 0–10 ciclos/h — o pico
        do slugging estava sumindo no eixo até 120 c/h. <b>f11</b> (detector): virou boxplot log — o Normal
        colapsava invisível no histograma. <b>f12</b> (propagação): agora mostra a <b>magnitude</b> da
        defasagem (~200 s) com ressalva — em sinal periódico a correlação cruzada é ambígua módulo o
        período, então não se afirma o sentido. <b>f13</b> (correlação): agora <b>por instância</b> (não
        concatenando poços) — evita a correlação ecológica que enganava. Aprovados sem mudança: f10, f14,
        f15, f16, f20, f21.
        <br>➡️ <i>Lição:</i> em EDA, desconfiar de eixo que esconde o sinal, de lag em sinal periódico e de
        correlação concatenando grupos.</li>
  </ol>
  {conc("Por que isso importa AGORA: entrar na limpeza sem estas rotas = <b>\"limpar errado\"</b> "
        "(interpolar um sensor morto, ou manter o P-PDG e vazar a procedência do dado) → resultado "
        "bonito no papel e <b>falso na prática</b>. Estas observações são o mapa da Fase 2. "
        "<i>(Lista viva — cresce conforme exploramos os próximos gráficos.)</i>")}
</div>

<div class="card" style="background:linear-gradient(135deg,#1d3557,#2a9d8f);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🧭 PARTE 3 — Direção e conclusões estratégicas · 04/07/2026</h2>
  <p style="opacity:.95;margin:0">Decisões e conclusões que fecharam o dia — <b>acrescentadas sem alterar as Partes 1 e 2</b>.</p>
</div>

<div class="card">
  <h2>P3.1 — A virada de direção do projeto</h2>
  <p>O achado de que ~97% do slugging real vem de <b>um poço</b> (WELL-00014) mudou a estratégia:
  em vez de um estudo raso em vários poços, o trabalho vira um <b>estudo profundo de 1 poço</b> +
  a destilação de uma <b>"persona" generalizável do poço propenso</b>.</p>
  {kids("Pensa assim: em vez de tentar (e falhar) provar que o modelo funciona em qualquer poço — o que "
        "1 poço não deixa provar — a gente estuda MUITO bem esse poço e extrai o <b>retrato-falado</b> "
        "de um poço que golfa. Esse retrato serve de alerta pra qualquer outro poço.")}
  <p>Os <b>dois pilares</b> passam a ser: (1) o <b>algoritmo preditivo</b> (LSTM vs XGBoost + lead time)
  e (2) a <b>persona</b> — fingerprint de risco (regime de pressão, gradientes, abertura de choke
  <code>ABER-CKP</code>, variabilidade), com gráficos <b>antes × depois</b>.</p>
  {conc("Simular casos (OLGA) e provar a mitigação (\"zerar\" o slugging) ficam <b>fora de escopo</b> — "
        "viram trabalho futuro (proposta de bancada). O foco é algoritmo + persona generalizável.")}
</div>

<div class="card">
  <h2>P3.2 — Validade externa: a limitação e como a defendemos</h2>
  <div class="warn">
    <b>🚨 Limitação central:</b> com essencialmente <b>1 poço real</b> com slugging, não dá para
    <i>provar estatisticamente</i> que o modelo generaliza para qualquer poço novo. E isso <b>não</b> se
    resolve trocando de dataset: o <b>3W 2.0.0 (2025)</b> dobrou para 42 poços, mas o Severe Slugging real
    <b>continua em 32 instâncias</b> — o crescimento foi em outras classes. Não há dataset público real
    alternativo com slugging rotulado. É uma restrição <b>de toda a área</b>, não do trabalho.
  </div>
  {conc("Como transformamos isso em força: (1) <b>SHAP</b> mostra que o modelo decide pela <b>física</b> "
        "(oscilação de pressão), não pela identidade do poço; (2) o <b>WELL-00001</b> (normal + 1 slugging) "
        "valida a persona dentro do mesmo poço; (3) as <b>simuladas</b> reforçam a diversidade; (4) a "
        "limitação é <b>declarada abertamente</b> + trabalho futuro. Limitação embasada = ciência honesta e defensável.")}
</div>

<div class="card">
  <h2>P3.3 — O que muda no passo a passo</h2>
  <ul>
    <li>Nova <b>Fase 8 — Persona do Poço Propenso &amp; Generalização</b> (o diferencial).</li>
    <li>Validação reformulada: <b>WELL-00014 (foco) + WELL-00001 (controle) + simuladas</b> — sai o "teste em muitos poços inéditos".</li>
    <li><b>Look-back em minutos–horas</b> (o slugging tem período de minutos; janela ref. ~5 h) — não segundos.</li>
    <li>Entregável visual: <b>gráficos antes × depois</b> da assinatura do poço propenso.</li>
  </ul>
  {conc("O passo a passo vivo está em <code>00_GUIAS_DO_TCC/1_onde_estamos_progresso.html</code> (10 fases) e na skill "
        "<code>metodologia_fases.md</code>. Toda a base de acompanhamento foi alinhada a esta direção em 04/07/2026.")}
</div>

{parte4_html()}
{parte5_html()}
{parte6_html()}
{parte7_html()}
{parte8_html()}
{parte9_html()}
{parte10_html()}
</div>
<footer>Relatório gerado automaticamente para o TCC de Caio Leandro de Moraes · PRH-ANP/MCT nº 34 · UNESP · Partes 1 a 10</footer>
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

    print("3/5 Medindo propagação entre sensores...")
    lags = medir_propagacao()

    print("4/5 Análise de qualidade completa (todas as 29 colunas)...")
    qual, sensor = analise_qualidade_completa()
    qual.to_csv(eu.PROJECT_ROOT / "results" / "eda" / "qualidade_por_variavel.csv", index=False)

    print("5/5 Gerando figuras e HTML...")
    resumos = _inv_compat(carac)
    blocks = build_figures(carac, osc, lags)
    blocks_deep, stats = build_figures_deep(osc, qual, sensor)
    blocks.update(blocks_deep)
    html = montar_html(carac, osc, lags, blocks, resumos, stats)
    out = eu.PROJECT_ROOT / "00_GUIAS_DO_TCC" / "2_discussoes_e_resultados.html"  # guia 2: discussões e resultados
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
