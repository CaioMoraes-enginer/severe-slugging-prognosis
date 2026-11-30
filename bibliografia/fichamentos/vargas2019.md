# vargas2019

**Citação (ABNT):** VARGAS, R. E. V. et al. A realistic and public dataset with rare undesirable real events in oil wells. **Journal of Petroleum Science and Engineering**, v. 181, 106223, 2019.

- **DOI:** 10.1016/j.petrol.2019.106223 (https://doi.org/10.1016/j.petrol.2019.106223)
- **Acesso:** Elsevier (login UNESP)
- **PDF local:** `PRH bolsa/Bibliografias/A realistic and public dataset with rare undesirable real events in oil wells.pdf`
- **Etapa da metodologia:** Dados (3W); janela; métricas
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- Seção 2.1, item 3: o severe slugging tem periodicidade bem definida, em torno de 30, 45 ou 60 min. No WELL-00014 o período real medido é de cerca de 80 a 89 min, mais longo que essa faixa (os 41 min da Fase 1 eram harmônica; tira-teima de 30/11/2026).
- Seção 2.3, Tabela 1: janela de 5 h usada por especialistas para confirmar o severe slugging (confirmação, não antecipação).
- Seção 4.1, Regra 4: calcular precisão, recall e F1 em cada rodada; apresentar média e desvio-padrão entre rodadas; F1 médio como métrica principal.
- Seção 1: NaN e variáveis congeladas são dificuldades reais dos dados de poço (base da limpeza da Fase 2).
- p. 5 (seção 3): os casos simulados (OLGA) e desenhados existem para diminuir o desbalanceamento dos eventos raros reais.
- p. 3 (seção 2.1, classe 3): periodicidade bem definida (cerca de 30, 45 ou 60 min) e intensidade; detectado com antecedência, permite ações na operação do poço. Base da camada B (prognóstico do próximo ciclo).
- p. 4 (seção 2.1, classe 4): a instabilidade de fluxo pode evoluir para severe slugging; prognosticá-la evita o evento mais severo (trabalho futuro, opção C do marco).
- p. 4 (seção 2.3, Tabela 1): janela usada pelos especialistas da Petrobras para confirmar cada evento; severe slugging = 5 h. Base da camada A (detecção precoce com 30 min).
- p. 5 (seção 3): rótulos por instante: normal, transitório e regime permanente; o transitório foi pensado como período pré-evento para a classificação antecipada. A classe 3 não tem esse período (0 de 32 reais): base do MARCO da Fase 4.
- p. 6 (seção 4): nos benchmarks, observações sem rótulo devem ser mantidas como estão. Em todos os arquivos reais de slugging, a primeira hora está sem rótulo (pendência do marco).
- p. 7 (seção 4.1, benchmark do impacto dos simulados): regra 3, deixar uma instância real de fora por rodada (leave one real instance out); em cada rodada, sete pipelines com treinos diferentes (só real, só simulado, só desenhado, real + simulado etc.) e exatamente o mesmo teste (a instância real deixada de fora), com o mesmo número de amostras de cada rótulo. Regra 1: definido para os eventos 1 e 7, os únicos com as três fontes; a classe 3 tem real e simulado.
