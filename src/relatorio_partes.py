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


def parte5_html():  # Parte 5: o atalho de nível medido nas 30 features e a decisão do Caio (30/11/2026)
    import base64  # para embutir a figura no HTML, como as outras Partes fazem
    from pathlib import Path  # caminho da figura
    fig = Path(__file__).resolve().parents[1] / "results" / "reports" / "figs" / "atalho_auc_nivel_vs_oscilacao.png"  # figura gerada por src/figura_atalho_nivel.py
    img = base64.b64encode(fig.read_bytes()).decode() if fig.exists() else ""  # figura em texto base64 (vazio se ainda não foi gerada)
    return f"""
<div class="card" style="background:linear-gradient(135deg,#2a9d8f,#264653);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🔎 PARTE 5: O atalho de nível, medido · 30/11/2026</h2>
  <p style="opacity:.95;margin:0">Discussão do Caio sobre o primeiro resultado das 30 features. Pergunta: o modelo vai aprender o slugging ou vai aprender qual é o poço? Acrescentada sem alterar as Partes 1 a 4.</p>
</div>

<div class="card">
  <h2>P5.1: Na validação e no teste, classe = poço</h2>
  <p>Todo normal da validação e do teste vem do <b>WELL-00001</b>; todo slugging vem do <b>WELL-00014</b>. Os dois poços operam em níveis bem diferentes (medianas por conjunto):</p>
  <table class="tbl"><tr><th>Conjunto</th><th>Poço</th><th>Classe</th><th>Temperatura média</th><th>P-TPT média</th><th>Desvio da P-TPT</th></tr>
  <tr><td>treino</td><td>simulado</td><td>slugging</td><td>82 °C</td><td>10,5 MPa</td><td>665 kPa</td></tr>
  <tr><td>treino</td><td>WELL-00001</td><td>normal</td><td>69,5 °C</td><td>14,1 MPa</td><td>22 kPa</td></tr>
  <tr><td>treino</td><td>WELL-00001</td><td>slugging (1 arquivo)</td><td>69,3 °C</td><td>14,1 MPa</td><td>160 kPa</td></tr>
  <tr><td>treino</td><td>WELL-00014</td><td>slugging</td><td>29 °C</td><td>14,9 MPa</td><td>388 kPa</td></tr>
  <tr><td>validação</td><td>WELL-00001</td><td>normal</td><td>83 °C</td><td>9,7 MPa</td><td>15 kPa</td></tr>
  <tr><td>validação</td><td>WELL-00014</td><td>slugging</td><td>29 °C</td><td>15,0 MPa</td><td>505 kPa</td></tr>
  <tr><td>teste</td><td>WELL-00001</td><td>normal</td><td>69,5 °C</td><td>14,1 MPa</td><td>30 kPa</td></tr>
  <tr><td>teste</td><td>WELL-00014</td><td>slugging</td><td>31 °C</td><td>14,8 MPa</td><td>396 kPa</td></tr></table>
  {_kids("É como uma prova em que todas as respostas certas estão escritas em caneta azul e as erradas em caneta preta. Dá para tirar 10 olhando a cor da caneta, sem saber a matéria. O modelo pode tirar 10 olhando a temperatura (qual poço), sem entender o slugging.")}
  {_ref("Geirhos et al. (2020), p. 665 e 667: relação sistemática entre classe e contexto cria oportunidade de atalho; Kapoor e Narayanan (2023) (correlação espúria).")}
</div>

<div class="card">
  <h2>P5.2: Quanto cada feature separa sozinha (AUC)</h2>
  <p>Medida: AUC da curva ROC usando uma única feature (0,5 = chute; 1,0 = separação perfeita). Tabela completa em <code>results/atalho_auc_por_feature.csv</code>; script <code>src/figura_atalho_nivel.py</code>.</p>
  <table class="tbl"><tr><th>Feature</th><th>Grupo</th><th>Treino</th><th>Validação</th><th>Teste</th><th>Dentro do WELL-00001</th></tr>
  <tr><td>amplitude da P-TPT</td><td>oscilação</td><td>0,976</td><td>1,000</td><td>0,998</td><td>0,977</td></tr>
  <tr><td>desvio da P-TPT</td><td>oscilação</td><td>0,974</td><td>1,000</td><td>0,997</td><td>0,973</td></tr>
  <tr><td>desvio da T-JUS-CKP</td><td>oscilação</td><td>0,945</td><td>0,917</td><td>0,957</td><td>0,775</td></tr>
  <tr><td>Q1 da T-JUS-CKP</td><td>nível</td><td>0,545</td><td>1,000</td><td>1,000</td><td>0,727</td></tr>
  <tr><td>média da T-JUS-CKP</td><td>nível</td><td>0,567</td><td>1,000</td><td>1,000</td><td>0,644</td></tr>
  <tr><td>média da P-TPT</td><td>nível</td><td>0,591</td><td>0,955</td><td>0,859</td><td>0,519</td></tr></table>
  {'<img src="data:image/png;base64,' + img + '" style="width:100%;margin-top:12px">' if img else ""}
  <p style="font-size:.85rem;color:#555">Figura <code>atalho_auc_nivel_vs_oscilacao.png</code>. (a) Cada ponto é uma feature: as de nível (laranja) são inúteis no treino e perfeitas na validação, o desenho típico de atalho. (b) Dentro do mesmo poço, a pista do poço some e só a oscilação da P-TPT continua separando.</p>
  {_conc("A oscilação da pressão no TPT separa as classes nos três conjuntos e também dentro de um mesmo poço (AUC ≈ 0,97). As features de nível da temperatura separam a validação e o teste com AUC = 1,000 porque reconhecem o poço, e não o slugging. O slugging é um efeito de pressão.")}
  <div class="warn"><b>⚠️ Risco nos dois sentidos:</b> o modelo pode aprender "frio = slugging" (WELL-00014) e também pode chamar de slugging o normal da validação, que está a 83 °C e 9,7 MPa, parecido com o regime simulado. As features de nível podem inflar a nota ou derrubá-la; nenhuma das duas coisas mede o slugging.</div>
  <div class="warn" style="margin-top:10px"><b>Limitação da checagem no mesmo poço:</b> o WELL-00001 tem só 1 arquivo de slugging (330 janelas), todo no treino. É a melhor comparação controlada que a base permite, não uma prova geral.</div>
  {_ref("Geirhos et al. (2020), p. 668 a 670: o aprendizado discriminativo usa qualquer pista suficiente; atalhos se revelam ao testar fora da distribuição de treino.")}
</div>

<div class="card">
  <h2>P5.3: A temperatura do WELL-00001 não está travada</h2>
  <p>A mediana exata de 69,5 °C levantou a suspeita de sensor travado. Checagem: nenhum dos 92 arquivos do WELL-00001 tem a temperatura parada; dentro de cada janela ela varia de 0,6 a 1,0 °C (amplitude mediana). É só um ponto de operação estável. A limpeza da Fase 2 já trata travamento (sensor congelado vira ausente).</p>
  {_ref("Vargas et al. (2019), seção 1: variáveis congeladas são dificuldade real dos dados de poço.")}
</div>

<div class="card">
  <h2>P5.4: Decisão do Caio (30/11/2026)</h2>
  <ul>
    <li><b>Seguir o plano:</b> XGBoost com as 30 features e a ablação com as 12 de oscilação e forma, avaliados lado a lado. A diferença entre os dois mede o atalho.</li>
    <li><b>Declarar a limitação</b> no texto: na validação e no teste, classe = poço, por causa da base (praticamente um poço real com slugging).</li>
    <li><b>Critério de desempate fixado antes de ver o resultado:</b> se a ablação ficar perto do modelo completo na validação, a ablação vira o modelo principal na Fase 6. A margem de "perto" ainda está em aberto. O teste só é usado uma vez, no fim.</li>
    <li><b>Descartado:</b> rever o split para misturar poços (o WELL-00001 só tem 1 arquivo de slugging).</li>
    <li><b>Para a Fase 5 (anotado):</b> a LSTM lê a série bruta, com o nível junto, e pode cair no mesmo atalho; a versão equivalente da ablação seria tirar a média de cada janela.</li>
    <li><b>Para a Fase 7:</b> o SHAP deve mostrar se a temperatura domina o modelo de 30 features (prova visual do atalho).</li>
  </ul>
  {_kids("Antes do jogo, combinamos a regra: se o time só com os jogadores 'da física' empatar com o time completo, ele é o titular. Assim ninguém muda a regra depois de ver o placar.")}
  {_ref("Geirhos et al. (2020), p. 668 a 670; Cawley e Talbot (2010), p. 2079, 2080 e 2103 (escolher o modelo olhando os dados da avaliação dá estimativa otimista); Lundberg e Lee (2017), p. 1.")}
</div>

<div class="card">
  <h2>P5.5: Outra base para comparar? (levantado, não decidido)</h2>
  <p>O Caio perguntou se há outra base. Pelo que se sabe, o 3W é a única pública com poços reais rotulados para esse tipo de evento. Alternativas levantadas, <b>ainda sem conferência</b>: base do circuito trifásico da Cranfield (laboratório); simulação própria com modelo simplificado de riser; dentro do 3W, treinar só no simulado e testar no real; dados abertos do Volve (diários, sem rótulo de slugging, não servem). Nenhuma entra no texto antes de ler os artigos.</p>
</div>

<div class="card">
  <h2>P5.6: Respostas do Caio (30/11/2026): margem, LSTM e outra base</h2>
  <ul>
    <li><b>Margem do desempate: regra do um erro-padrão.</b> A versão de 12 features vira a principal se o F1 dela na validação ficar a até 1 erro-padrão do F1 da versão de 30. Nenhum valor fixo (0,02 ou 0,05) tinha fonte; o livro de Hastie et al. (2009) manda escolher o modelo mais simples dentro de um erro-padrão do melhor, e a versão de 12 é a mais simples. O erro-padrão vem das rodadas repetidas, que precisam variar os dados e não só a semente do XGBoost (senão sai pequeno demais); como variar fica para definir junto com o DOE.</li>
    <li><b>Alternativa considerada e não adotada:</b> margem fixa de 0,01 (Benavoli et al., 2017, JMLR, p. 12), definida para acurácia e não para F1.</li>
    <li><b>LSTM:</b> duas versões lado a lado, com o sinal original e com a média de cada janela subtraída (só sobra a oscilação). Espelha a ablação 30 × 12 do XGBoost.</li>
    <li><b>Outra base:</b> não entra; fica em trabalhos futuros.</li>
    <li><b>Correção sobre a P5.3 (dentro do WELL-00001):</b> as 330 janelas vêm de um único arquivo e se sobrepõem (janela de 30 min, passo de 60 s); cobrem cerca de 6 h, o que dá umas 12 janelas independentes. No texto, essa comparação entra como estudo de caso ilustrativo, não como prova estatística.</li>
  </ul>
  {_kids("Combinamos que empate é quando a diferença é menor que o tamanho do sorteio: se jogar de novo pode inverter o placar, os dois times estão empatados, e fica o mais simples.")}
  {_ref("Hastie, Tibshirani e Friedman (2009), seção 7.10, p. 244, e p. 61 (regra do um erro-padrão); Benavoli et al. (2017), p. 12 (alternativa não adotada); Geirhos et al. (2020), p. 667 a 670.")}
</div>
"""
