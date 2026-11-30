# =============================================================================
# relatorio_partes.py
# -----------------------------------------------------------------------------
# Partes incrementais do relatório de discussões (00_GUIAS_DO_TCC/2_discussoes_e_resultados.html).
# Regra do relatório: nada é apagado; cada rodada de discussão vira uma Parte nova, datada,
# com as decisões, os resultados e a referência de cada afirmação.
# =============================================================================


def _kids(txt):  # caixa "Explicando fácil", no mesmo estilo das Partes 1 a 3
    return f'<div class="kids"><b>🧒 Explicando fácil:</b> {txt}</div>'  # devolve o HTML da caixa


def _conc(txt):  # caixa verde de conclusão, no mesmo estilo das Partes 1 a 3
    return ('<div class="kids" style="background:#eafaf1;border-color:#2a9d8f">'  # abre a caixa verde
            f'📌 <b>Conclusão:</b> {txt}</div>')  # texto da conclusão e fecha a caixa


def _ref(txt):  # linha de referências no fim de cada cartão
    return f'<p style="font-size:.85rem;color:#555;margin-top:12px"><b>📚 Referências:</b> {txt}</p>'  # devolve o parágrafo


def parte4_html():  # Parte 4: da auditoria da limpeza (17/07) até as 30 features (30/11/2026)
    return f"""
<div class="card" style="background:linear-gradient(135deg,#264653,#e76f51);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🧪 PARTE 4: Limpeza auditada, janelamento, bibliografia, DOE e as 30 features · 17/07 a 30/11/2026</h2>
  <p style="opacity:.95;margin:0">Discussões, decisões e resultados desde a Parte 3, <b>acrescentados sem alterar as Partes 1 a 3</b>. Toda afirmação tem a sua referência; o resumo de todas as decisões está em <code>00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md</code>.</p>
</div>

<div class="card">
  <h2>P4.1: A limpeza tinha um erro, e foi corrigido</h2>
  <p>Na auditoria da Fase 2, achamos que a interpolação preenchia os primeiros ~30 s de <b>qualquer</b> lacuna, inclusive as longas e os trechos congelados: 39.150 pontos inventados (0,094% do total). A correção passou a interpolar só lacunas de até 30 s; conferimos 199 de 199 instâncias, sem nenhum ponto inventado, e a disponibilidade das variáveis não mudou.</p>
  {_kids("Era como tapar buraco grande de estrada com um remendo de um metro: parecia consertado, mas o resto continuava buraco. Agora só remendamos buraco pequeno, e buraco grande fica sinalizado como buraco.")}
  {_ref("Vargas et al. (2019), seção 1: NaN e variáveis congeladas são dificuldade real dos dados de poço. O limiar de 30 s ainda precisa de justificativa (planejamento de experimentos, P4.6).")}
</div>

<div class="card">
  <h2>P4.2: O janelamento e as surpresas que ele mostrou</h2>
  <ul>
    <li><b>Janela de 30 min:</b> cobre cerca de 2/3 do ciclo de ~41 min; vê o começo da oscilação sem esperar o ciclo inteiro, o que serve para avisar antes.</li>
    <li><b>Passo de 60 s</b>, <b>3 sensores</b> (P-MON-CKP, P-TPT, T-JUS-CKP), rótulo por instância.</li>
    <li><b>Surpresa 1:</b> o slugging é <b>maioria</b> das janelas (cerca de 9 para 1), o contrário da estimativa preliminar.</li>
    <li><b>Surpresa 2:</b> 87% das janelas de slugging são <b>simuladas</b>. Por isso validação e teste ficaram <b>só com dado real</b>.</li>
  </ul>
  {_conc("Treino 79.021 janelas (93,6% slugging); validação 2.918 e teste 2.873, ambos 100% reais. A nota final do modelo sai de poço real.")}
  {_ref("Vargas et al. (2019), seção 2.1 (periodicidade de 30, 45 ou 60 min) e seção 2.3, Tabela 1 (5 h para confirmar o evento); Turan e Jäschke (2021), p. 2 (tamanho da janela é hiperparâmetro); Kapoor e Narayanan (2023), L3.2 (split por instância).")}
</div>

<div class="card">
  <h2>P4.3: A regra nova: toda decisão sai de uma referência</h2>
  <p>A partir de 28/11/2026, cada decisão de método vira uma afirmação do TCC e precisa responder "quem disse?": quem disse (referência), quem testou (experimento publicado) e quem testou de novo (outro grupo). A bibliografia ficou com 25 referências revisadas por pares, com fichamento e página, na pasta <code>bibliografia/</code>.</p>
  <p><b>Herança do TCC do Ian (mesmo orientador):</b> 3W com o benchmark de Vargas, F1 como métrica principal, dummy, janela deslizante e normalização só no treino. O Ian <b>descartou a classe 3</b> por não ter período normal; o severe slugging é justamente a classe 3, e este TCC ocupa essa lacuna.</p>
  {_ref("Rolim (2024), p. 40, 42, 43, 44 e 46; Vargas et al. (2019), seção 4.1, Regra 4.")}
</div>

<div class="card">
  <h2>P4.4: XGBoost e LSTM: por que comparar os dois</h2>
  <p>São dois jeitos de olhar a mesma janela. O XGBoost recebe um <b>resumo feito por nós</b> (estatísticas da janela) e decide com árvores; a LSTM lê a <b>sequência crua</b> e aprende sozinha o que importa. A comparação diz se o custo do deep learning vale a pena aqui. O SHAP segue na Fase 7 para explicar cada alerta.</p>
  {_ref("Marins et al. (2021), seção 3.1; Turan e Jäschke (2021), p. 2; Grinsztajn et al. (2022), p. 1; Hochreiter e Schmidhuber (1997), p. 1; Bayazitova et al. (2024), p. 13; Lundberg e Lee (2017), p. 1 e 5.")}
</div>

<div class="card">
  <h2>P4.5: As 30 features e o primeiro resultado da Fase 4</h2>
  <p>Cada janela virou <b>30 números</b>: as 9 estatísticas de Marins (média, desvio-padrão, assimetria, curtose, mínimo, máximo, mediana, Q1, Q3) mais a amplitude, para cada um dos 3 sensores, com as convenções de Marins. A conta foi conferida à mão (x = [2, 4, 4, 5, 9]) e com a SciPy.</p>
  <table class="tbl"><tr><th>Desvio-padrão da P-TPT (validação, poços reais)</th><th>Normal</th><th>Severe slugging</th></tr>
  <tr><td>Mediana</td><td>15,1 kPa</td><td>505,0 kPa</td></tr>
  <tr><td>Média</td><td>20,6 kPa</td><td>555,9 kPa</td></tr></table>
  {_conc("A assinatura física da Fase 1 aparece nas features: o desvio-padrão da P-TPT é cerca de 33 vezes maior no slugging. Nenhum valor faltante nas 30 colunas.")}
  <div class="warn"><b>🔬 Achado numérico:</b> as janelas estão em float32. Com pressões na casa de 10⁷ Pa, calcular assimetria e curtose nessa precisão errava até ~2% na curtose. O cálculo passou a ser feito em float64, e aí bate exatamente com a SciPy.</div>
  <div class="warn" style="margin-top:10px"><b>⚠️ Atalho de nível:</b> na validação, normal e slugging vêm de poços diferentes; 6 das estatísticas medem nível e podem ensinar "qual é o poço". Haverá um XGBoost só com as 4 de oscilação e forma para medir esse atalho.</div>
  {_ref("Marins et al. (2021), seção 3.1; Chen e Guestrin (2016), p. 1; Hastie et al. (2009), seção 10.7, Tabela 10.1, p. 351; Kapoor e Narayanan (2023).")}
</div>

<div class="card">
  <h2>P4.6: Planejamento de experimentos para os parâmetros nossos</h2>
  <p>Quatro parâmetros ainda não têm referência própria (congelamento 60 s, interpolação 30 s, passo 60 s, split 70/15/15). Eles passam a ser <b>fatores de um experimento planejado</b>, com o F1 como resposta e as sementes como réplicas. O livro mostra que mudar um fator de cada vez pode levar a uma conclusão errada, porque só o fatorial enxerga <b>interações</b>.</p>
  {_conc("Chute inicial (não decidido): triagem com fatorial fracionário usando o XGBoost nos fatores de dado e janela, ANOVA dos efeitos, e a configuração escolhida vai para a LSTM.")}
  {_ref("Montgomery e Runger (2021), cap. 14, p. 283 a 287; Lujan-Moreno et al. (2018), seções 1, 2.1 e 4.1; Bergstra e Bengio (2012), p. 1; Probst et al. (2019), p. 2; Demšar (2006), p. 1.")}
</div>
"""
