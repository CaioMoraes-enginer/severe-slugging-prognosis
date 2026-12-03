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


def parte6_html():  # Parte 6: testes de generalização e o MARCO da mudança de rota (30/11/2026)
    import base64  # para embutir as figuras no HTML
    from pathlib import Path  # caminhos
    raiz = Path(__file__).resolve().parents[1]  # raiz do repositório

    def _img(rel):  # lê uma figura e devolve a tag <img> em base64
        f = raiz / rel  # caminho da figura
        if not f.exists():  # se a figura ainda não foi gerada
            return f"<p><i>figura não encontrada: {rel}</i></p>"  # aviso no lugar da figura
        dado = base64.b64encode(f.read_bytes()).decode()  # figura em texto base64
        return f'<img src="data:image/png;base64,{dado}" style="width:100%;border-radius:8px">'  # tag da imagem

    return f"""
<div class="card" style="background:linear-gradient(135deg,#9b2226,#e76f51);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🚩 PARTE 6: Os testes de generalização e o MARCO da mudança de rota · 30/11/2026</h2>
  <p style="opacity:.95;margin:0">A decisão mais importante do TCC até aqui. Do primeiro resultado do XGBoost à descoberta de que o 3W só permite reconhecer o slugging em andamento, e à decisão do Caio por duas camadas: detecção precoce (A) e prognóstico do próximo pico (B). Acrescentada sem alterar as Partes 1 a 5. Nota completa: <code>docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md</code>.</p>
</div>

<div class="card">
  <h2>P6.1: O primeiro resultado e o teto da validação</h2>
  <ul>
    <li><b>Hiperparâmetros (decisão do Caio):</b> padrões ótimos para AUC de Probst et al. (2019, Tabela 3, p. 15), porque vêm de 38 conjuntos de fora e não gastam a validação (Cawley e Talbot, 2010, p. 2102).</li>
    <li><b>Dummy (piso):</b> F1 de slugging 0,70 e PR-AUC 0,538, que é a proporção de slugging na validação (Saito e Rehmsmeier, 2015, p. 7).</li>
    <li><b>XGBoost:</b> F1 = <b>1,000</b> com 30 e com 12 features, zero erros. Não houve vazamento (nenhum arquivo em comum). A validação é fácil demais, porque nela classe = poço.</li>
    <li><b>Consequência:</b> o bootstrap de 1.000 rodadas daria F1 = 1,00 em quase todas. Antes de gastar 4 h nele, era preciso um teste que diferenciasse os modelos.</li>
  </ul>
  {_kids("A prova estava fácil demais: os dois alunos tiraram 10. Para saber quem aprendeu de verdade, foi preciso dar uma prova diferente.")}
  {_ref("Probst et al. (2019), p. 13 e 15; Cawley e Talbot (2010), p. 2102; Saito e Rehmsmeier (2015), p. 7; Geirhos et al. (2020), p. 669 e 670.")}
</div>

<div class="card">
  <h2>P6.2: O caso de uso define o teste (decisão do Caio)</h2>
  <p>O alerta deve servir para <b>poços novos</b> (separar por poço) e para <b>monitorar os mesmos poços</b> (separar pelo tempo). Validar misturando registros do mesmo sujeito superestima muito o acerto: 45% dos estudos revisados por Saeb et al. fazem isso.</p>
  {_ref("Saeb et al. (2017), p. 2 e 7; Roberts et al. (2017), p. 916 e 924; Leinonen et al. (2024), p. 1.")}
</div>

<div class="card">
  <h2>P6.3: Os seis testes (pasta <code>testes/</code>)</h2>
  <table class="tbl"><tr><th>Teste</th><th>30 features</th><th>12 features (oscilação)</th></tr>
  <tr><td>1. Slugging em poço novo (recall)</td><td>0,43</td><td><b>0,89</b>, 0 falso alarme</td></tr>
  <tr><td>2. Poço novo, treino só com real (F1)</td><td>0,00</td><td><b>0,93</b></td></tr>
  <tr><td>3. Adivinhar real × simulado</td><td>0,98 (pela temperatura)</td><td>0,97 (pela oscilação)</td></tr>
  <tr><td>4. Alarme falso em normal novo (com outros poços no treino)</td><td>0,36</td><td><b>0,12</b></td></tr>
  <tr><td>5. Futuro do mesmo poço (F1)</td><td><b>0,998</b></td><td>0,972</td></tr>
  <tr><td>6. Só pressões (8 features): alarme falso</td><td colspan="2">0,30, pior que as 12; o atalho é o nível da temperatura, não a oscilação dela</td></tr>
  </table>
  <ul>
    <li><b>O atalho de nível tem custo real fora do poço conhecido.</b> O modelo de 30 só vence no mesmo poço.</li>
    <li><b>O simulado (OLGA) põe a oscilação em outro ponto.</b> A P-MON-CKP quase não oscila no simulado. Sozinho, ele falha nos slugging fracos; junto do real, quase não muda o modelo de 12.</li>
    <li><b>Para poço novo, falta diversidade de poços normais.</b> Com outros poços normais no treino, o alarme falso cai de 45% para 12%.</li>
  </ul>
  {_ref("Vargas et al. (2019), p. 7 (benchmark do simulado); Marins et al. (2021), p. 8; Leinonen et al. (2024), p. 11 e 14; Roberts et al. (2017); Saeb et al. (2017); Geirhos et al. (2020), p. 667. Detalhes: testes/RESULTADOS_COMPILADOS.md.")}
</div>

<div class="card">
  <h2>P6.4: 🚩 O MARCO: cadê o prognóstico?</h2>
  <p>Ao listar as preocupações, a mais séria foi: <b>o modelo prevê ou só reconhece?</b> A conferência dos rótulos no 3W bruto respondeu:</p>
  <table class="tbl"><tr><th>Classe</th><th>Instâncias reais</th><th>Com período normal antes</th><th>Com transitório (pré-evento)</th></tr>
  <tr><td>1, 2, 5, 6, 7, 8 e 9</td><td>150</td><td>todas</td><td>todas (exceto parte da 9)</td></tr>
  <tr><td><b>3, severe slugging</b></td><td>32</td><td><b>0</b></td><td><b>0</b></td></tr>
  <tr><td>4, instabilidade</td><td>343</td><td>0</td><td>0</td></tr></table>
  <p>O 3W foi rotulado para que o transitório fosse o <b>período pré-evento</b> da classificação antecipada. A classe 3 não tem esse período. Portanto, com qualquer modelo (XGBoost ou LSTM), só é possível <b>reconhecer o slugging em andamento</b>.</p>
  <p><b>Achado extra:</b> em todos os 32 arquivos reais de slugging, a <b>primeira hora não tem rótulo</b>. O pipeline a tratou como slugging, e os erros do modelo de 12 no teste 1 ficaram todos ali.</p>
  {_img("results/reports/figs/marco_mudanca_de_rota.png")}
  {_kids("Para aprender a avisar 'vai chover', é preciso ver o céu antes da chuva. O 3W só gravou o slugging já chovendo. Então dá para reconhecer a chuva rápido e prever quando vem a próxima pancada, mas não o primeiro pingo.")}
  {_ref("Vargas et al. (2019), p. 5 (transitório = pré-evento) e p. 6 (sem rótulo fica como está); Marins et al. (2021), p. 9; tabela em results/marco_rotulos_por_classe.csv; script src/figura_marco_rota.py.")}
</div>

<div class="card">
  <h2>P6.5: A decisão do Caio: duas camadas</h2>
  <ul>
    <li><b>A. Detecção precoce:</b> reconhecer o slugging com 30 min de sinal, contra a janela de <b>5 h</b> dos especialistas (Vargas et al., 2019, seção 2.3, Tabela 1, p. 4). O tamanho da janela (5, 10, 15 e 30 min) entra no DOE.</li>
    <li><b>B. Prognóstico, feito agora com o XGBoost:</b> durante o slugging, prever <b>quantos minutos faltam para o próximo pico de pressão</b>, sempre contra a regra simples "um período depois do último pico". Os ciclos são regulares: variação de 4% no WELL-00014, período mediano de 80 min, 129 picos em 184 h.</li>
    <li><b>Descartado:</b> prever o início a partir de outros eventos (o 3W não rotula essa passagem). Fica como trabalho futuro.</li>
    <li><b>Mantido:</b> "prognóstico" no título.</li>
    <li><b>Nova ordem:</b> camada B → DOE com a janela → LSTM nas duas camadas → SHAP nas duas → teste oficial → escrita.</li>
  </ul>
  {_conc("O TCC sai mais forte: em vez de prometer o que os dados não permitem, ele mede o que é possível (detecção precoce e previsão do próximo ciclo) e mostra, com evidência, por que o início do slugging não é previsível no 3W.")}
  {_ref("Vargas et al. (2019), p. 3 e 4; ciclo de 4 etapas: Pedersen et al. (2017) e revisões de 2024 (a fichar); medida de erro de previsão: Hyndman e Koehler (2006) (a obter).")}
</div>

<div class="card">
  <h2>P6.6: Lembretes do marco (ainda abertos)</h2>
  <ol>
    <li>Decidir o tratamento da primeira hora sem rótulo e refazer os testes 1 e 2.</li>
    <li>Conciliar o período de 41 min (Fase 1) com os 80 a 86 min de agora.</li>
    <li>Fichar pelo Docling os artigos de física do slugging e obter a referência de erro de previsão.</li>
    <li>Gerar as figuras das camadas: B (previsão × regra simples), A (acerto × janela) e a comparação XGBoost × LSTM nas duas.</li>
    <li>Métricas por arquivo (evento detectado ou não), além de por janela.</li>
    <li>Poços normais extras no pipeline oficial (decidido); calibração do limiar e onde aplicar o bootstrap (depois). A versão com 6 features foi descartada.</li>
  </ol>
</div>
"""


def parte7_html():  # Parte 7: o tira-teima do período e da primeira hora sem rótulo (30/11/2026)
    import base64  # para embutir as figuras
    from pathlib import Path  # caminhos
    raiz = Path(__file__).resolve().parents[1]  # raiz do repositório

    def _img(rel):  # figura em base64
        f = raiz / rel  # caminho
        if not f.exists():  # ainda não gerada
            return f"<p><i>figura não encontrada: {rel}</i></p>"  # aviso
        return f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}" style="width:100%;border-radius:8px">'  # imagem

    return f"""
<div class="card" style="background:linear-gradient(135deg,#264653,#9b2226);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">⚖️ PARTE 7: O tira-teima: o período real do slugging e a primeira hora Desconhecida · 30/11/2026</h2>
  <p style="opacity:.95;margin:0">O Caio pediu a prova da verdade dos dois achados do marco, sem induzir a resposta. Acrescentada sem alterar as Partes 1 a 6. Detalhes: <code>docs/dossie-metodologico/fase-4-marco-mudanca-de-rota.md</code>, seção 8.</p>
</div>

<div class="card">
  <h2>P7.1: O período: 41 min era a harmônica; o ciclo real do WELL-00014 tem cerca de 80 a 89 min</h2>
  <p>Quatro métodos independentes, arquivo por arquivo. A função original da Fase 1 foi reproduzida exatamente e deu 41,3 min.</p>
  <table class="tbl"><tr><th>Grupo</th><th>FFT 1 a 60 min (Fase 1)</th><th>FFT 1 a 180 min</th><th>Autocorrelação</th><th>Picos no tempo</th></tr>
  <tr><td>WELL-00014 (31)</td><td>44,9</td><td>89,0</td><td>79,7</td><td>80,6</td></tr>
  <tr><td>Simulado (74)</td><td>39,7</td><td>53,0</td><td>47,8</td><td>53,4</td></tr></table>
  <ul>
    <li>A autocorrelação, que não depende de faixa, concorda com a FFT larga em <b>100%</b> dos arquivos do WELL-00014.</li>
    <li>Em 55% deles, a FFT da Fase 1 dá <b>exatamente a metade</b>: é a harmônica do ciclo em dente de serra, porque a faixa tinha teto de 60 min.</li>
    <li>A mediana de 41 min era puxada pelo simulado (74 de 106 arquivos).</li>
    <li><b>A interpretação antiga ("golfada de 41 min + envelope de 70 min") estava errada:</b> o envelope era o próprio ciclo.</li>
    <li><b>Consequências:</b> a janela de 30 min cobre cerca de 1/3 do ciclo real, não 2/3, então ela vira fator do DOE com níveis maiores</li>
  </ul>
  {_img("results/reports/figs/ritmo_tira_teima_periodo.png")}
  {_kids("O pulso do poço parecia bater a cada 41 minutos, mas o aparelho só media pulsos de até 60. O coração batia a cada 85, e o aparelho contava duas batidas por pulso.")}
  {_ref("Medição própria (src/analise_periodo_ciclos.py; results/periodo_ciclos_por_arquivo.csv); Vargas et al. (2019), p. 3 (periodicidade típica de 30, 45 ou 60 min).")}
</div>

<div class="card">
  <h2>P7.2: A primeira hora Desconhecida</h2>
  <ul>
    <li>Em <b>todo</b> arquivo real do 3W, normal ou de slugging, os primeiros 60 min têm rótulo NaN, que no 3W 2.0 é a classe <b>"Desconhecido"</b> (Vargas et al., 2026, p. 5). O pipeline tinha rotulado essas janelas pelo arquivo.</li>
    <li><b>No WELL-00014,</b> a primeira hora oscila igual ao resto do arquivo. <b>No WELL-00001 (poço novo),</b> a oscilação ainda está crescendo (41% e depois 71% da típica), e o modelo de 12 features dá probabilidade perto de zero ali. Esses eram os "erros".</li>
    <li><b>Decisão do Caio:</b> tirar essas janelas do treino e da avaliação e refazer tudo (<code>src/filtrar_primeira_hora.py</code>). Os originais foram mantidos.</li>
  </ul>
  {_img("results/reports/figs/rotulo_primeira_hora_desconhecida.png")}
  <table class="tbl"><tr><th>Experimento</th><th>30 features</th><th>12 features</th></tr>
  <tr><td>Teste 1, poço novo (recall)</td><td>0,427 → 0,711</td><td>0,891 → <b>1,000</b></td></tr>
  <tr><td>Teste 2, poço novo, real + simulado (F1)</td><td>0,559 → 0,834</td><td>0,941 → <b>1,000</b></td></tr>
  <tr><td>Teste 2, poço novo, só real (F1)</td><td>0,000 → 0,000</td><td>0,934 → 0,989</td></tr>
  <tr><td>Teste 4, alarme falso em normal novo</td><td>0,361 → 0,357</td><td>0,123 → 0,127</td></tr>
  <tr><td>Teste 5, futuro do mesmo poço (F1)</td><td>0,998 → 0,999</td><td>0,972 → 0,980</td></tr></table>
  {_img("results/reports/figs/rotulo_antes_depois_primeira_hora.png")}
  {_conc("Nenhuma conclusão se inverteu: todas ficaram mais nítidas. Sem a hora desconhecida, o modelo de 12 features acerta 100% do slugging no poço novo, e o de 30 continua preso ao atalho. O alarme falso em poços normais novos é outro problema, a falta de diversidade de poços normais no treino.")}
  {_ref("Vargas et al. (2026), p. 5 e 12; Vargas et al. (2019), p. 6; results/comparacao_primeira_hora.csv.")}
</div>
"""


def parte8_html():  # Parte 8: planejamento depois do tira-teima (30/11/2026)
    return f"""
<div class="card" style="background:linear-gradient(135deg,#2a9d8f,#e9c46a);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🧭 PARTE 8: Planejamento depois do tira-teima · 30/11/2026</h2>
  <p style="opacity:.95;margin:0">Janela com método, desenho da camada B (prognóstico do próximo pico), poços normais extras no pipeline oficial e a física do ciclo fichada. Acrescentada sem alterar as Partes 1 a 7. Plano completo: <code>docs/dossie-metodologico/fase-4-plano-pos-tira-teima.md</code>.</p>
</div>

<div class="card">
  <h2>P8.1: Decisões do Caio nesta rodada</h2>
  <ul>
    <li><b>Os poços normais extras ENTRAM no pipeline oficial</b> (WELL-00004 a 00007, que têm os 3 sensores).</li>
    <li><b>Descartados:</b> a versão com 6 features e as tarefas sobre o CIC e o Prof. Daniel.</li>
    <li><b>A calibração do limiar</b> ainda não foi feita; fica opcional, para depois.</li>
    <li><b>Sem pressa:</b> a publicação é por volta de maio de 2027.</li>
  </ul>
</div>

<div class="card">
  <h2>P8.2: A física do ciclo (base da camada B)</h2>
  <ul>
    <li>O ciclo tem 4 etapas: formação da golfada, produção, expulsão (blowout) e surto de gás ou retorno do líquido (Pedersen et al., 2017, p. 271 e 272; Banjara et al., 2025, p. 1).</li>
    <li>As duas primeiras são lentas e as duas últimas rápidas (Banjara et al., 2025, p. 2). Isso dá o <b>dente de serra</b> da P-TPT e explica a harmônica que enganou a FFT da Fase 1.</li>
    <li>A pressão na base sobe no acúmulo e cai no blowout: <b>o pico é um marco físico</b> do ciclo (Alameedy et al., 2025, p. 82).</li>
    <li>Saber quando vem o próximo pico ajuda a atuar no choke antes da golfada (Alameedy et al., 2025, p. 87 e 88; De Maman et al., 2024, p. 1).</li>
    <li>Na literatura, o início do slugging é identificado quando há o regime antes do evento (Casolo, 2022, p. 1 e 10). No 3W, a classe 3 não tem esse regime, o que reforça o marco.</li>
  </ul>
  {_kids("O slugging é como uma caixa d'água que enche devagar e esvazia de uma vez. Se a gente sabe quanto tempo ela leva para encher, dá para avisar antes de ela despejar tudo.")}
</div>

<div class="card">
  <h2>P8.3: Tamanho da janela com método (decisão pendente)</h2>
  <p>Proposta: níveis em frações e múltiplos do período medido (cerca de 85 min): <b>10, 30, 45 e 90 min</b>, com 180 opcional.</p>
  <ul>
    <li><b>Duração em múltiplos do período característico.</b> Com duração igual ao menor período, o reconhecimento fica abaixo de 90%, e melhora acima disso (Xu et al., 2023, p. 8 e 15).</li>
    <li><b>Janela um pouco maior que o evento esperado</b> (Casolo, 2022, p. 6).</li>
    <li><b>Faixa da literatura do 3W:</b> de 3 a 17 min, e com empate fica a janela menor (Turan e Jäschke, 2021, p. 4; Marins et al., 2021, p. 6 e 7).</li>
    <li><b>Limite prático:</b> cerca de 5 h úteis por arquivo real.</li>
  </ul>
</div>

<div class="card">
  <h2>P8.4: Camada B (desenho proposto)</h2>
  <ul>
    <li><b>Alvo:</b> os minutos entre o fim da janela e o próximo pico de pressão.</li>
    <li><b>Referência (piso):</b> a regra periódica simples, "próximo pico = último pico + último período" (um ingênuo sazonal, Hyndman e Koehler, 2006, p. 684).</li>
    <li><b>Medidas:</b> o MAE em minutos e o MAE relativo à regra simples (abaixo de 1, o modelo é melhor), por arquivo (Hyndman e Koehler, 2006, p. 684 e 687).</li>
    <li><b>Variantes:</b> B1 usa só a janela; B2 usa a janela mais os minutos desde o último pico e o último período.</li>
    <li><b>Risco:</b> a regra simples pode ganhar, porque o ciclo do WELL-00014 varia só 4%. Isso também seria resultado.</li>
  </ul>
  {_ref("Pedersen et al. (2017); Banjara et al. (2025); Alameedy et al. (2025); De Maman et al. (2024); Casolo (2022); Xu et al. (2023); Chen et al. (2025); Hyndman e Koehler (2006); Turan e Jäschke (2021); Marins et al. (2021).")}
</div>

<div class="card">
  <h2>P8.5: Poços normais extras no pipeline (decisão pendente: como dividir)</h2>
  <p>Recomendação: dividir <b>por poço inteiro</b>, para que validação e teste tenham poço normal nunca visto (Saeb et al., 2017, p. 2; Roberts et al., 2017, p. 916). Isso também deve resolver o teto da validação (F1 = 1,000), que motivou o marco.</p>
</div>
"""


def parte9_html():  # Parte 9: o desempate 30 × 12 pelo bootstrap de 1.000 rodadas (01 e 02/12/2026)
    import base64  # para embutir as figuras
    from pathlib import Path  # caminhos
    raiz = Path(__file__).resolve().parents[1]  # raiz do repositório

    def _img(rel):  # figura em base64
        f = raiz / rel  # caminho
        if not f.exists():  # ainda não gerada
            return f"<p><i>figura não encontrada: {rel}</i></p>"  # aviso
        return f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}" style="width:100%;border-radius:8px">'  # imagem

    return f"""
<div class="card" style="background:linear-gradient(135deg,#e76f51,#2a9d8f);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">🏁 PARTE 9: O desempate 30 × 12: bootstrap de 1.000 rodadas · 01 e 02/12/2026</h2>
  <p style="opacity:.95;margin:0">Primeiro resultado do modelo com uma regra fixada antes de ver os números. Acrescentada sem alterar as Partes 1 a 8. Scripts: <code>src/bootstrap_desempate.py</code> e <code>src/figura_desempate.py</code>.</p>
</div>

<div class="card">
  <h2>P9.1: A regra e como o erro-padrão foi medido</h2>
  <ul>
    <li><b>Regra (Caio, 30/11, antes de ver os resultados):</b> o modelo de 12 features (só oscilação) vira o principal se o F1 dele ficar a até 1 erro-padrão do F1 do melhor (regra do um erro-padrão, Hastie et al., 2009, p. 244).</li>
    <li><b>Decisão de 01/12:</b> aplicar a regra como combinada, mesmo com a validação do split v2 no teto, e discutir o resultado se ele fosse ruim.</li>
    <li><b>Erro-padrão pelo bootstrap:</b> 1.000 rodadas (Efron e Tibshirani, 1986, p. 72). Em cada uma, os arquivos do treino são sorteados com reposição <b>dentro de cada grupo</b> (poço × classe), mantendo o tamanho do grupo (p. 62 e 63). Depois treinam-se as duas versões e mede-se o F1 na validação. O erro-padrão é o desvio dos 1.000 F1, sem dividir por raiz de 1.000 (eq. 2.4, p. 56).</li>
  </ul>
  {_img("results/reports/figs/metodo_bootstrap_por_grupo.png")}
  {_kids("É como sortear de novo, mil vezes, quais gravações o modelo estuda. Se a nota muda muito de um sorteio para outro, a nota não é muito confiável. O sorteio é feito dentro de cada poço, para nenhum poço sumir do estudo.")}
</div>

<div class="card">
  <h2>P9.2: O resultado: a regra deu NÃO, e o modelo de 30 continua o principal na validação</h2>
  <table class="tbl"><tr><th></th><th>30 features</th><th>12 features</th></tr>
  <tr><td>F1 com o treino completo</td><td>1,000</td><td>0,999 (2 alarmes falsos em 3.476 janelas)</td></tr>
  <tr><td>Erro-padrão (1.000 rodadas)</td><td>0,0001</td><td>0,0165</td></tr>
  <tr><td>Pior rodada</td><td>0,998</td><td>0,775</td></tr></table>
  <ul>
    <li><b>Limite da regra:</b> 1,000 − 0,0001 = 0,9999. O 12 ficou 0,0009 abaixo.</li>
    <li>O 30 tirou 1,000 em 997 das 1.000 rodadas, então o erro-padrão dele é quase zero e a faixa de empate quase some.</li>
    <li><b>Diferença F1(30) − F1(12):</b> intervalo de 95% de 0,000 a 0,047, mediana de 0,002. Em nenhuma rodada o 12 superou o 30.</li>
  </ul>
  {_img("results/reports/figs/desempate_regra_um_erro_padrao.png")}
  {_conc("Resultado e limitação (leitura aceita pelo Caio em 02/12): a regra foi aplicada como pré-registrada e escolheu o modelo de 30. Mas o slugging da validação vem do mesmo poço do treino (WELL-00014), e nela os dois modelos ficam no teto. A validação do 3W não tem poder para separar as versões. A diferença entre elas aparece nos testes de poço novo (Parte 6), em que o 12 foi melhor.")}
  {_ref("Hastie et al. (2009), p. 244 e 249; Efron e Tibshirani (1986), p. 56, 62, 63 e 72; Cawley e Talbot (2010), p. 2080; results/bootstrap_desempate_resumo.csv.")}
</div>

<div class="card">
  <h2>P9.3: O achado: o modelo de 12 sempre separa; o erro é do limiar</h2>
  <ul>
    <li>A PR-AUC mede se o modelo põe as janelas de slugging acima das normais, sem depender de limiar (Saito e Rehmsmeier, 2015, p. 1). Ela deu <b>1,000 em todas as 1.000 rodadas</b> para as duas versões.</li>
    <li>Então os erros do 12 não são de reconhecer o slugging. Na pior rodada, as probabilidades das janelas normais sobem e passam de 0,5, mas todas continuam abaixo das de slugging. Um limiar de 0,98 acertaria tudo.</li>
    <li>Isso liga com a <b>calibração do limiar</b>, que continua opcional (decisão em aberto 7 do guia 4).</li>
  </ul>
  {_img("results/reports/figs/desempate_separacao_perfeita_limiar.png")}
  {_kids("O modelo sempre coloca os alunos na fila certa, do mais baixo ao mais alto. O erro está só na régua da porta: em alguns sorteios ela ficou na altura errada, e uns alunos baixos passaram como altos.")}
  {_ref("Saito e Rehmsmeier (2015), p. 1 e 7; results/bootstrap_desempate_rodadas.csv.")}
</div>
"""


def parte10_html():  # Parte 10: camada B, passo 1, o alvo (minutos até o próximo pico) (02/12/2026)
    import base64  # para embutir as figuras
    from pathlib import Path  # caminhos
    raiz = Path(__file__).resolve().parents[1]  # raiz do repositório

    def _img(rel):  # figura em base64
        f = raiz / rel  # caminho
        if not f.exists():  # ainda não gerada
            return f"<p><i>figura não encontrada: {rel}</i></p>"  # aviso
        return f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}" style="width:100%;border-radius:8px">'  # imagem

    return f"""
<div class="card" style="background:linear-gradient(135deg,#264653,#457b9d);color:#fff">
  <h2 style="color:#fff;border-left-color:#fff">📍 PARTE 10: Camada B, passo 1: os picos da P-TPT e o alvo · 02/12/2026</h2>
  <p style="opacity:.95;margin:0">Como o alvo da camada B foi montado, como foi conferido, o que a bibliografia diz e as duas decisões em aberto. Acrescentada sem alterar as Partes 1 a 9. Scripts: <code>src/camada_b_alvo.py</code> e <code>src/figura_camada_b_alvo.py</code>.</p>
</div>

<div class="card">
  <h2>P10.1: O que é o alvo e por que o pico</h2>
  <ul>
    <li><b>Alvo:</b> para cada janela de 30 min de slugging, os <b>minutos entre o fim da janela e o próximo pico de pressão da P-TPT</b>.</li>
    <li><b>Por que o pico:</b> ele marca o fim do acúmulo de líquido no riser, logo antes do blowout (Pedersen et al., 2017, p. 271 e 272; Alameedy et al., 2025, p. 82). Na formação da golfada, a pressão do gás chega ao máximo quando o líquido enche o riser (Casolo, 2022, p. 2). Prever o pico é prever a golfada.</li>
    <li><b>Dados:</b> os 106 arquivos de slugging limpos da Fase 2 (32 reais e 74 simulados). As janelas usadas são as das tabelas sem a primeira hora Desconhecida (Vargas et al., 2026, p. 5).</li>
  </ul>
  {_kids("É como prever quando a panela de pressão vai apitar. O apito é o pico. Olhando só os últimos 30 minutos do barulho, quantos minutos faltam para o próximo apito?")}
</div>

<div class="card">
  <h2>P10.2: Como foi rodado (metodologia, passo a passo)</h2>
  <ol>
    <li><b>Preparar o sinal:</b> P-TPT a 1 Hz, com os buracos curtos preenchidos por interpolação.</li>
    <li><b>Período de cada arquivo:</b> pela autocorrelação, calculada pela FFT (o mesmo método do tira-teima da Parte 7). Em 6 simulados a autocorrelação não teve pico claro, e nesses casos foi usado o período do D2.</li>
    <li><b>Detector D1</b> (<code>find_peaks</code> do SciPy, Virtanen et al., 2020, p. 263): média móvel de 60 s; distância mínima entre picos de 50% do período do arquivo; proeminência mínima de 30% da amplitude (percentil 95 menos percentil 5).</li>
    <li><b>Detector D2</b> (AMPD, Scholkmann et al., 2012, p. 589 e 590): não tem parâmetro nenhum. Tira a tendência linear, procura máximos em todas as escalas e fica com os pontos que são máximo em todas elas. Aqui ele roda num sinal resumido a um ponto a cada 30 s, porque a matriz dele cresce com o quadrado do tamanho do sinal.</li>
    <li><b>Conferência:</b> período pelos picos × período pela autocorrelação (tolerância de 15%), e concordância D1 × D2: dois picos são o mesmo quando ficam a menos de 15% do período um do outro.</li>
    <li><b>Grade de sensibilidade do D1:</b> suavização de 30, 60 e 120 s × distância de 30%, 50% e 70% × proeminência de 10% a 50%. São 45 combinações, todas medidas nos 106 arquivos.</li>
    <li><b>Alvo:</b> próximo pico do D1 depois do fim da janela, menos o fim da janela, em minutos. Janelas sem pico depois delas no mesmo arquivo ficam sem alvo.</li>
    <li><b>Sem olhar o futuro:</b> um pico só é <b>confirmado</b> quando a pressão já caiu 30% da amplitude abaixo dele. A regra simples e a variante B2 só usam picos confirmados até o fim da janela.</li>
    <li><b>Regra periódica simples (o piso):</b> último pico confirmado mais o último período confirmado, somando períodos até passar do fim da janela. É o ingênuo sazonal de Hyndman e Koehler (2006, p. 684).</li>
  </ol>
</div>

<div class="card">
  <h2>P10.3: Os picos se conferem por três caminhos</h2>
  <table class="tbl"><tr><th>Grupo (mediana por arquivo)</th><th>Período, autocorrelação</th><th>Período, picos D1</th><th>Concordância D1 × D2</th><th>Variação do período (CV)</th><th>Atraso até confirmar</th></tr>
  <tr><td>WELL-00014 (31 arquivos)</td><td>79,7 min</td><td>80,6 min</td><td>1,00</td><td>4%</td><td>13 min</td></tr>
  <tr><td>WELL-00001 (1 arquivo)</td><td>55,6 min</td><td>49,7 min</td><td>0,91</td><td>16%</td><td>10 min</td></tr>
  <tr><td>Simulado (74 arquivos)</td><td>54,4 min</td><td>54,2 min</td><td>0,99</td><td>1%</td><td>10 min</td></tr></table>
  {_img("results/reports/figs/camada_b_picos_sobre_sinal.png")}
  {_img("results/reports/figs/camada_b_conferencia_detectores.png")}
  <ul>
    <li><b>A grade mostra que os parâmetros quase não importam:</b> a fração de arquivos com concordância de pelo menos 0,9 fica entre 68% e 73% em quase toda a grade. O que causa discordância é o arquivo, não o ajuste.</li>
    <li>9 dos 106 arquivos ficam com o período fora de ± 15% da autocorrelação; só 1 deles é real.</li>
  </ul>
  {_ref("Scholkmann et al. (2012), p. 589 e 590; Virtanen et al. (2020), p. 263; results/camada_b_picos_por_arquivo.csv; results/camada_b_sensibilidade.csv.")}
</div>

<div class="card">
  <h2>P10.4: O alvo em dente de serra</h2>
  {_img("results/reports/figs/camada_b_alvo_dente_de_serra.png")}
  <ul>
    <li>São 74.950 janelas de slugging, e <b>67.580 delas têm alvo</b> (61.115 simuladas e 6.465 reais).</li>
    <li>No real, a mediana do alvo é de 32 min e o máximo, de 99 min. No simulado, a mediana é de 19 min, com cauda até 526 min.</li>
    <li><b>A regra simples erra cerca de 14 min quando o período muda</b> de um ciclo para o outro. Antes do segundo pico confirmado, ela nem tem período para usar.</li>
  </ul>
  {_kids("O alvo é um relógio de contagem regressiva: desce até zero no apito e recomeça. O desafio é adivinhar onde o relógio está olhando só o barulho recente.")}
</div>

<div class="card">
  <h2>P10.5: Os arquivos irregulares e o que a bibliografia diz</h2>
  {_img("results/reports/figs/camada_b_distribuicao_alvo.png")}
  <ul>
    <li><b>15 arquivos têm detecção duvidosa</b> (concordância abaixo de 0,8 ou período fora de ± 15%).
      <ul>
        <li>12 são simulados com uma "corcova" entre os ciclos grandes: o AMPD conta a corcova como pico, e o D1 não. Scholkmann et al. (2012, p. 590) avisam que o AMPD só funciona bem se a maior frequência não passar de 4 vezes a menor, e a corcova quebra essa condição.</li>
        <li>3 são do WELL-00014, com só 3 ou 4 picos cada (efeito de borda).</li>
        <li>Nenhum é do teste.</li>
      </ul></li>
    <li><b>Pico errado gera alvo errado, que é ruído no rótulo.</b> Frénay e Verleysen (2014) tratam de classificação, então aqui a leitura é por analogia:
      <ul>
        <li>boosting de árvores é sensível a rótulo errado (p. 849 e 851 a 853);</li>
        <li>rótulo errado na avaliação engana o erro medido (p. 850 e 862);</li>
        <li>filtrar pela concordância de vários métodos, com voto por consenso, é conservador (p. 854 e 855);</li>
        <li>tirar os suspeitos funciona melhor que corrigir, mas limpar demais também piora (p. 856).</li>
      </ul></li>
    <li><b>O parâmetro do D1 não tem artigo próprio:</b> o artigo do SciPy não define a proeminência nem a distância mínima. A justificativa é a grade de sensibilidade mais a concordância com o AMPD, que não tem parâmetros. Scholkmann et al. (2012, p. 589) apontam justamente a escolha de parâmetros como o ponto fraco dos detectores gerais.</li>
  </ul>
  <table class="tbl"><tr><th>Janelas com alvo</th><th>(a) e (c) todas</th><th>(b) sem os 15 arquivos</th><th>(d) consenso por pico</th></tr>
  <tr><td>Simulado, treino</td><td>61.115</td><td>51.694</td><td>58.897</td></tr>
  <tr><td>Real, treino</td><td>4.685</td><td>4.255</td><td>4.359</td></tr>
  <tr><td>Real, validação</td><td>1.052</td><td>876</td><td>899</td></tr>
  <tr><td>Real, teste</td><td>728</td><td>728</td><td>728</td></tr></table>
  {_ref("Scholkmann et al. (2012), p. 589, 590, 597 a 599; Frénay e Verleysen (2014), p. 845, 848 a 856, 862 e 863; Virtanen et al. (2020), p. 263.")}
</div>

<div class="card">
  <h2>P10.6: Decisões do Caio (02/12/2026)</h2>
  <ol>
    <li><b>Decisão 14, parâmetros do D1: mantidos</b> (60 s, 50% e 30%). A justificativa é a grade de sensibilidade e a concordância com o AMPD.</li>
    <li><b>Decisão 15, arquivos irregulares: opção (d), consenso por pico,</b> no treino e na avaliação. Só entram as janelas cujo próximo pico os dois detectores acham. A opção (a), com todas as janelas, roda à parte como checagem. Ficam 58.897 janelas simuladas e 4.359 reais no treino, 899 na validação e 728 no teste. As outras opções eram (b) tirar os 15 arquivos e (c) reportar separado.</li>
  </ol>
  {_conc("O alvo existe, se confere por três caminhos e está pronto para a regressão. O WELL-00014 tem ciclo muito regular (4%), então a regra simples deve ser difícil de bater: isso também será resultado.")}
</div>
"""
