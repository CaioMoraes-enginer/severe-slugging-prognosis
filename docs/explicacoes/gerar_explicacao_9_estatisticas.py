import numpy as np
from pathlib import Path

W = np.load(r"C:\Users\caiol\AppData\Local\Temp\claude\2d16c94050612a30\09549d95-8c7c-4936-8d20-fddea036b569\scratchpad\exemplo_janelas.npy")
OUT = Path(r"C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial\Projeto\algoritmo\docs\explicacoes\fase4-as-9-estatisticas.html")
OUT.parent.mkdir(parents=True, exist_ok=True)
SENS = ["P-MON-CKP", "P-TPT", "T-JUS-CKP"]
UN = [("MPa", 1e-6), ("MPa", 1e-6), ("°C", 1.0)]


def stats(v):
    v = np.asarray(v, float); m = v.mean(); d = v - m; m2 = (d ** 2).mean()
    return [m, v.std(ddof=1), (d ** 3).mean() / m2 ** 1.5, (d ** 4).mean() / m2 ** 2 - 3,
            v.min(), v.max(), np.median(v), np.percentile(v, 25), np.percentile(v, 75)]


NOMES = ["Média", "Desvio-padrão", "Assimetria", "Curtose", "Mínimo", "Máximo", "Mediana", "1º quartil (Q1)", "3º quartil (Q3)"]
ESCALA = [True, True, False, False, True, True, True, True, True]  # tem unidade do sensor?


def spark(v, cor):
    v = np.asarray(v, float)[::10]; x = np.linspace(0, 600, len(v))
    lo, hi = v.min(), v.max(); y = 110 - (v - lo) / (hi - lo + 1e-12) * 100
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y))
    return f'<svg viewBox="0 0 600 120" class="spark" role="img"><polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="2"/></svg>'


def fmt(val, k, s):
    if not ESCALA[k]:
        return f"{val:.2f}"
    u, f = UN[s]
    return f"{val * f:.3f} {u}" if u == "MPa" else f"{val:.2f} {u}"


linhas = []
for s, nome in enumerate(SENS):
    a, b = stats(W[0, :, s]), stats(W[1, :, s])
    for k in range(9):
        destaque = ' class="hl"' if (s == 1 and k == 1) else ""
        linhas.append(f"<tr{destaque}><td>{nome}</td><td>{NOMES[k]}</td><td>{fmt(a[k], k, s)}</td><td>{fmt(b[k], k, s)}</td></tr>")
tabela_real = "\n".join(linhas)

spark_n = spark(W[0, :, 1], "var(--teal)")
spark_s = spark(W[1, :, 1], "var(--coral)")

colunas = "".join(f"<span>{n.split(' ')[0].lower()}_{s}</span>" for s in SENS for n in NOMES)

html = f"""<!doctype html>
<html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>As 9 Estatísticas</title>
<style>
:root{{--bg:#f6f8fb;--card:#fff;--ink:#1c2433;--muted:#5b6677;--line:#e2e7ef;--navy:#1d3557;--teal:#2a9d8f;--coral:#e76f51;--gold:#e9a72c;--soft:#eef6f5;--hl:#fff4e0}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{--bg:#0f141c;--card:#171e29;--ink:#e6ebf2;--muted:#9aa6b8;--line:#2a3443;--navy:#8fb3e0;--soft:#16302d;--hl:#3a2e16}}}}
:root[data-theme=dark]{{--bg:#0f141c;--card:#171e29;--ink:#e6ebf2;--muted:#9aa6b8;--line:#2a3443;--navy:#8fb3e0;--soft:#16302d;--hl:#3a2e16}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 'Segoe UI',system-ui,sans-serif}}
.wrap{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:1.8rem;margin:.2em 0;color:var(--navy)}} h2{{color:var(--navy);margin-top:2.2em;font-size:1.3rem}}
.lead{{color:var(--muted)}} .card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:14px 0}}
.flow{{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0}}
.step{{background:var(--card);border:2px solid var(--teal);border-radius:12px;padding:10px 12px;text-align:center;min-width:120px;flex:1}}
.step b{{display:block;color:var(--navy)}} .step small{{color:var(--muted)}}
.arrow{{color:var(--muted);font-size:1.4rem}}
.grid9{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}}
.st{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}}
.st h3{{margin:0 0 4px;font-size:1.02rem;color:var(--navy)}} .st .fam{{font-size:.75rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}}
.f{{font-family:'Cambria Math','Times New Roman',serif;font-size:1.08rem;background:var(--soft);padding:6px 10px;border-radius:8px;display:inline-block;margin:4px 0}}
table{{width:100%;border-collapse:collapse;font-size:.92rem}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left}} th{{color:var(--navy)}}
tr.hl td{{background:var(--hl);font-weight:600}}
.cols{{display:flex;flex-wrap:wrap;gap:4px}} .cols span{{font:12px/1.4 Consolas,monospace;background:var(--soft);border-radius:6px;padding:2px 6px}}
.spark{{width:100%;height:110px;background:var(--card);border:1px solid var(--line);border-radius:10px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} @media(max-width:640px){{.two{{grid-template-columns:1fr}}}}
.warn{{border-left:5px solid var(--gold)}} .q{{border-left:5px solid var(--teal)}}
code{{font-family:Consolas,monospace;background:var(--soft);padding:1px 5px;border-radius:5px}}
.tree{{font:14px/1.5 Consolas,monospace;white-space:pre;overflow-x:auto;background:var(--soft);padding:12px;border-radius:10px}}
</style></head><body><div class="wrap">

<h1>As 9 estatísticas por janela</h1>
<p class="lead">Fase 4 do TCC · Por que o XGBoost precisa delas, de onde vêm as 27 features e como cada conta funciona. Base: Marins et al. (2021), seção 3.1.</p>

<h2>1. O problema que as estatísticas resolvem</h2>
<div class="card">
<p>Cada janela da Fase 3 tem <b>1.800 instantes × 3 sensores = 5.400 números</b>. A LSTM lê isso como sequência, na ordem. O XGBoost <b>não lê ordem</b>: ele recebe uma <b>tabela</b>, em que cada coluna precisa significar a mesma coisa em todas as linhas.</p>
<p>Se déssemos os 5.400 números crus, a coluna "segundo 17 da P-TPT" não teria significado nenhum: num exemplo o segundo 17 cai no pico do ciclo, em outro cai no vale. Por isso a janela é <b>resumida em estatísticas</b>. "Desvio-padrão da P-TPT" quer dizer a mesma coisa em qualquer janela. É assim que Marins et al. (2021) e Turan e Jäschke (2021) transformam o 3W em um problema de classificação comum.</p>
</div>

<h2>2. O caminho, do sensor ao alerta</h2>
<div class="flow">
 <div class="step"><b>Série do sensor</b><small>1 leitura por segundo</small></div><div class="arrow">→</div>
 <div class="step"><b>Janela de 30 min</b><small>1.800 × 3 números</small></div><div class="arrow">→</div>
 <div class="step"><b>9 estatísticas por sensor</b><small>resume cada coluna</small></div><div class="arrow">→</div>
 <div class="step"><b>27 features</b><small>1 linha da tabela</small></div><div class="arrow">→</div>
 <div class="step"><b>XGBoost</b><small>árvores de decisão</small></div><div class="arrow">→</div>
 <div class="step"><b>Probabilidade</b><small>0 a 1</small></div><div class="arrow">→</div>
 <div class="step"><b>Normal ou Slugging</b><small>limiar</small></div>
</div>

<h2>3. Por que 27? São 9 × 3</h2>
<div class="card">
<p>As 9 estatísticas são calculadas <b>separadamente</b> para cada um dos 3 sensores (P-MON-CKP, P-TPT, T-JUS-CKP). Então cada janela vira uma linha com 9 × 3 = <b>27 colunas</b>:</p>
<div class="cols">{colunas}</div>
<p>Com ~85 mil janelas, a tabela final tem ~85 mil linhas × 27 colunas, mais o rótulo (0 normal, 1 slugging).</p>
</div>

<h2>4. As 9 estatísticas, uma por uma</h2>
<p class="lead">Notação: a janela de um sensor é x₁, x₂, …, x<sub>N</sub>, com N = 1.800. A barra em cima (x̄) é a média. Exemplo de bolso para fazer à mão: <b>x = [2, 4, 4, 5, 9]</b> (N = 5).</p>
<div class="grid9">
 <div class="st"><span class="fam">Posição</span><h3>1. Média</h3><span class="f">x̄ = (1/N) Σ xᵢ</span><p>O "nível" da janela. Exemplo: (2+4+4+5+9)/5 = <b>4,8</b>.</p></div>
 <div class="st"><span class="fam">Dispersão</span><h3>2. Desvio-padrão</h3><span class="f">s = √[ Σ(xᵢ − x̄)² / (N − 1) ]</span><p>O quanto o sinal <b>oscila</b> em torno da média. Desvios: −2,8; −0,8; −0,8; 0,2; 4,2 → quadrados somam 26,8 → 26,8/4 = 6,7 → s = <b>2,59</b>. É a assinatura do slugging que achamos na EDA.</p></div>
 <div class="st"><span class="fam">Forma</span><h3>3. Assimetria</h3><span class="f">g₁ = m₃ / m₂^(3/2)</span><p>Com mᵣ = (1/N) Σ(xᵢ − x̄)ʳ. Diz se o sinal passa mais tempo embaixo com picos para cima (positiva) ou o contrário. Exemplo: m₂ = 5,36; m₃ = 10,22 → g₁ = <b>0,82</b> (o 9 puxa a cauda para cima).</p></div>
 <div class="st"><span class="fam">Forma</span><h3>4. Curtose (em excesso)</h3><span class="f">g₂ = m₄ / m₂² − 3</span><p>Mede caudas e picos raros (outliers); o "−3" faz a distribuição normal dar zero. Exemplo: m₄ = 74,69 → 74,69/28,73 − 3 = <b>−0,40</b>.</p></div>
 <div class="st"><span class="fam">Extremos</span><h3>5. Mínimo</h3><span class="f">min(xᵢ)</span><p>O vale da janela. Exemplo: <b>2</b>.</p></div>
 <div class="st"><span class="fam">Extremos</span><h3>6. Máximo</h3><span class="f">max(xᵢ)</span><p>O pico da janela. Exemplo: <b>9</b>. Mínimo e máximo juntos dão a faixa (<i>range</i>) do sinal.</p></div>
 <div class="st"><span class="fam">Posição robusta</span><h3>7. Mediana</h3><span class="f">valor do meio, com os dados ordenados</span><p>Como a média, mas não se deixa puxar por picos. Ordenado: 2, 4, <b>4</b>, 5, 9 → <b>4</b>.</p></div>
 <div class="st"><span class="fam">Dispersão robusta</span><h3>8. 1º quartil (Q1)</h3><span class="f">valor abaixo do qual ficam 25% dos dados</span><p>Exemplo: <b>4</b> (interpolação linear, padrão do NumPy).</p></div>
 <div class="st"><span class="fam">Dispersão robusta</span><h3>9. 3º quartil (Q3)</h3><span class="f">valor abaixo do qual ficam 75% dos dados</span><p>Exemplo: <b>5</b>. A distância Q3 − Q1 mostra a oscilação "típica", sem os extremos.</p></div>
</div>
<div class="card">Mínimo, Q1, mediana, Q3 e máximo formam o <b>resumo de cinco números</b>. Junto com média, desvio-padrão, assimetria e curtose (os quatro primeiros momentos), são as 9 de Marins et al. (2021), seção 3.1.</div>

<h2>5. Agora com dados reais (validação, poços reais)</h2>
<p class="lead">Uma janela de poço normal (WELL-00001) e uma de slugging (WELL-00014). Gráfico: P-TPT ao longo dos 30 min (cada curva na sua própria escala).</p>
<div class="two">
 <div><b style="color:var(--teal)">Normal</b>{spark_n}</div>
 <div><b style="color:var(--coral)">Severe slugging</b>{spark_s}</div>
</div>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>Sensor</th><th>Estatística</th><th>Normal</th><th>Slugging</th></tr></thead><tbody>
{tabela_real}
</tbody></table></div>
<div class="card"><b>Repare no gráfico do slugging:</b> ele mostra uma <b>subida</b> e não uma onda completa. O ciclo dura ~41 min e a janela tem 30 min, então cada janela pega só um pedaço do ciclo; esta pegou a fase em que a pressão sobe (o gás comprimindo atrás do tampão). É por isso que o desvio-padrão sai alto mesmo sem ver o ciclo inteiro, e é o que permite perceber o slugging cedo.</div>
<div class="card q"><b>O que esses números mostram:</b> o desvio-padrão da P-TPT (linha destacada) é cerca de <b>20 vezes maior</b> no slugging. É a oscilação do ciclo, exatamente a "assinatura" da Fase 1. As estatísticas de forma também mudam (a assimetria da P-MON-CKP vai de −0,17 a 2,93).</div>

<h2>6. Como o XGBoost usa as 27 colunas</h2>
<div class="card">
<p>Cada árvore faz perguntas do tipo "esta coluna é maior que um limiar?". Uma árvore pequena poderia ficar assim (exemplo ilustrativo, não é resultado):</p>
<div class="tree">desvio_P-TPT &gt; 150 kPa ?
├── sim → curtose_P-MON-CKP &gt; 2 ?  →  folha: +0,8 (puxa para slugging)
└── não → folha: −0,6 (puxa para normal)</div>
<p>O XGBoost soma <b>centenas</b> dessas árvores, cada uma corrigindo o erro das anteriores (Chen e Guestrin, 2016). A soma vira uma probabilidade de 0 a 1, e um limiar (0,5 por padrão) decide Normal ou Slugging. Como a árvore só compara com limiares, a escala da variável não importa, e por isso o XGBoost dispensa normalização (Hastie et al., 2009, Tabela 10.1).</p>
</div>

<h2>7. Alerta: nível do sensor pode virar "atalho"</h2>
<div class="card warn">
<p>Na tabela real, a <b>média da P-MON-CKP</b> é 6,1 MPa no poço normal e 1,4 MPa no de slugging. Parte dessa diferença pode ser <b>característica de cada poço</b>, não do slugging. Na validação, as janelas normais vêm do WELL-00001 e as de slugging do WELL-00014. Um modelo pode aprender "qual poço é" em vez de "está oscilando". Kapoor e Narayanan (2023) chamam isso de correlação espúria entre as features e o rótulo.</p>
<p>Das 9 estatísticas, <b>6 medem nível</b> (média, mediana, mínimo, máximo, Q1 e Q3) e <b>3 medem oscilação e forma</b> (desvio-padrão, assimetria e curtose). Com a amplitude (máx − mín), decidida em 28/11, o grupo de oscilação e forma passa a ter 4. Isso não invalida o método de Marins; a ablação abaixo mede o peso do atalho. <i>(Correção de 28/11: uma versão anterior desta página incluía "a distância entre quartis" entre as de oscilação, mas Q3 − Q1 não é uma das 9.)</i></p>
</div>

<h2>8. Decisões tomadas (Caio, 28/11/2026)</h2>
<div class="card q"><ol>
<li><b>Conjunto:</b> as 9 de Marins et al. (2021) <b>mais a amplitude</b> (máx − mín) = 10 por sensor, <b>30 features</b>. A amplitude entra porque as árvores não calculam a diferença entre duas colunas sozinhas, Marins descreve mínimo e máximo como a faixa da janela, e a amplitude separou as classes na nossa caracterização (Fase 1).</li>
<li><b>Ablação do atalho de nível:</b> rodar também um XGBoost só com as 4 de oscilação e forma (desvio-padrão, assimetria, curtose, amplitude), para ver quanto do resultado vem do nível de cada poço.</li>
<li><b>Convenções de cálculo:</b> como Marins: desvio com N − 1, assimetria e curtose pelos momentos da janela (curtose com −3), quartis por interpolação linear.</li>
<li><b>Z-score + PCA:</b> só como <b>exploração</b> (olhar distribuições e estrutura das features), sem ser obrigatória para o XGBoost (Hastie et al., 2009) e talvez fora do texto final.</li>
</ol></div>

<h2>9. "Mais janelinhas no barco" ajudam?</h2>
<div class="card">
<p>Para o XGBoost, em geral sim, com um cuidado. Hastie et al. (2009, Tabela 10.1) dão às árvores nota boa em lidar com <b>entradas irrelevantes</b>, e Grinsztajn et al. (2022, p. 1) mostram que é justamente aí que as redes neurais sofrem. Então acrescentar uma janelinha que não ajuda costuma não atrapalhar muito as árvores.</p>
<p>O cuidado: uma janelinha pode mostrar uma pista falsa. É o caso do nível do poço, a correlação espúria de Kapoor e Narayanan (2023). Por isso cada janelinha nova entra junto com um teste que mede se ela ajuda de verdade, como a ablação do item 2.</p>
</div>

<h2>Referências</h2>
<div class="card" style="font-size:.9rem">
<p>MARINS, M. A. et al. Fault detection and classification in oil wells and production/service lines using random forest. <i>Journal of Petroleum Science and Engineering</i>, v. 197, 107879, 2021. Seção 3.1.</p>
<p>TURAN, E. M.; JÄSCHKE, J. Classification of undesirable events in oil well operation. In: 23rd International Conference on Process Control, IEEE, 2021. p. 2.</p>
<p>CHEN, T.; GUESTRIN, C. XGBoost: a scalable tree boosting system. In: 22nd ACM SIGKDD, 2016. p. 785-794.</p>
<p>HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. <i>The Elements of Statistical Learning</i>. 2. ed. Springer, 2009. Seção 10.7, Tabela 10.1, p. 351.</p>
<p>KAPOOR, S.; NARAYANAN, A. Leakage and the reproducibility crisis in machine-learning-based science. <i>Patterns</i>, v. 4, n. 9, 100804, 2023.</p>
<p>Fichamentos completos: <code>bibliografia/fichamentos/</code> no repositório.</p>
</div>
</div></body></html>"""
OUT.write_text(html, encoding="utf-8")
print("ok", OUT)
