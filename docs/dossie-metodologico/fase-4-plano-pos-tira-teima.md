# Plano da Fase 4 depois do tira-teima (30/11/2026)

> Planejamento pedido pelo Caio: janela com método, camada B (prognóstico do próximo pico) e poços normais extras no pipeline oficial. **Nada aqui é decisão: as decisões são do Caio** (seção 5). Sem pressa: a publicação é por volta de maio de 2027.

---

## 1. Tamanho da janela: recomendação com método

### O que mudou
O período real do slugging no WELL-00014 é de **cerca de 85 min** (tira-teima, dossiê do marco, seção 8.1). A janela de 30 min cobre só cerca de 1/3 do ciclo, e a justificativa antiga ("cobre 2/3 do ciclo de 41 min") caiu.

### O que a bibliografia diz

| Fonte | O que diz | Página |
|---|---|---|
| Xu et al. (2023), *Ocean Eng.* | Duração da amostra definida em **múltiplos do período característico** do escoamento; com duração igual ao menor período, o reconhecimento fica abaixo de 90%, e melhora com durações maiores | p. 8 e 15 |
| Casolo (2022), *Digital Chem. Eng.* | Janela deslizante "um pouco maior que o evento de slugging esperado" | p. 6 |
| Turan e Jäschke (2021) | Janela tratada como hiperparâmetro: 5, 10 e 15 min; com desempenho igual, prefere-se a menor | p. 4 |
| Marins et al. (2021) | Janelas de 100 a 1.000 s; o tamanho não teve impacto forte | p. 6 e 7 |
| Rolim (2024); Fernandes Jr. et al. (2024) | Janelas de 180 observações (3 min) | p. 43; p. 16 |
| Vargas et al. (2019) | Os especialistas confirmam o severe slugging com 5 h | p. 4 |
| Montgomery e Runger (2021); Lujan-Moreno et al. (2018) | Níveis de fator definidos de antemão e testados juntos (DOE) | p. 284 e 287; seção 2.1 |

### O método proposto
Definir os níveis da janela como **frações e múltiplos do período medido P** (cerca de 85 min no WELL-00014), seguindo Xu et al. (2023, p. 8), e cobrir também a faixa curta usada na literatura do 3W.

| Nível | Fração do ciclo | Por quê |
|---|---|---|
| **10 min** | cerca de 0,12 P | Faixa da literatura do 3W (3 a 17 min: Turan, Marins, Rolim). Testa a detecção bem cedo (camada A) |
| **30 min** | cerca de 0,35 P | A configuração atual; mantém a comparação com tudo o que já foi feito |
| **45 min** | cerca de 0,5 P | Meio ciclo: vê a subida inteira da pressão (as etapas lentas do ciclo, Banjara et al., 2025, p. 2) |
| **90 min** | cerca de 1 P | Um ciclo inteiro (Casolo, 2022, p. 6; Xu et al., 2023, p. 15) |

**Restrição prática:** cada arquivo real tem cerca de 6 h, e 1 h é Desconhecida, o que deixa cerca de 5 h úteis. Com janela de 90 min e passo de 1 min, sobram cerca de 210 janelas por arquivo. Com 180 min (2 P), sobram cerca de 120. O nível de 180 min é possível, mas opcional.

**O que se espera medir:** em quanto tempo o modelo reconhece o slugging (camada A, contra as 5 h dos especialistas). Se 10 ou 30 min empatarem com 90, fica a menor, pelo argumento da antecipação (Turan e Jäschke, 2021, p. 4).

**Ressalva:** o simulado tem período de cerca de 53 min, então 90 min equivalem a cerca de 1,7 dos ciclos dele. Isso fica declarado.

**Minha recomendação: os níveis 10, 30, 45 e 90 min,** com 180 min opcional.

---

## 2. Camada B: prever os minutos até o próximo pico

### 2.1 Base física (passo 0b, fichado)
- O ciclo tem 4 etapas: formação da golfada, produção, expulsão (blowout) e surto de gás ou retorno do líquido (Pedersen et al., 2017, p. 271 e 272; Banjara et al., 2025, p. 1 e 2).
- As duas primeiras etapas são **lentas** e as duas últimas **rápidas** (Banjara et al., 2025, p. 2). Isso dá o dente de serra da P-TPT e a harmônica que enganou a FFT.
- A pressão na base sobe durante o acúmulo e cai no blowout (Alameedy et al., 2025, p. 82): **o pico é um marco físico do ciclo**.
- O período é uma grandeza física do sistema, com modelos próprios (Pedersen et al., 2017, p. 274).
- Uso prático: atuar no choke antes da golfada (Alameedy et al., 2025, p. 87 e 88; De Maman et al., 2024, p. 1).

### 2.2 O desenho

| Item | Proposta | Base |
|---|---|---|
| **Sinal** | P-TPT suavizada em 1 min; picos com distância mínima de meio período do arquivo e proeminência de 30% da amplitude | detecção validada pela autocorrelação (tira-teima) |
| **Alvo** | Para cada janela, os **minutos entre o fim da janela e o próximo pico** | marco |
| **Dados** | Arquivos de slugging reais e simulados, **sem a primeira hora Desconhecida**; só janelas com um pico depois delas no mesmo arquivo | Vargas et al. (2026), p. 5 |
| **Divisão** | Por arquivo, a mesma do split oficial; o arquivo do WELL-00001 como teste de poço novo | Kapoor e Narayanan (2023), L3.2; Saeb et al. (2017), p. 2 |
| **Referência (piso)** | **Regra periódica simples:** próximo pico = último pico + último período observado (ingênuo sazonal) | Hyndman e Koehler (2006), p. 684 |
| **Modelo** | XGBoost em regressão | Chen e Guestrin (2016) |
| **Medidas** | **MAE em minutos** e **MAE relativo à regra simples** (abaixo de 1, o modelo é melhor); por arquivo e no total; real e simulado separados | Hyndman e Koehler (2006), p. 684 e 687 |

### 2.3 Duas variantes de entrada (para ser justo com a regra simples)
- **B1:** só as features da janela (oscilação e forma, 12). O modelo não sabe onde estava o último pico.
- **B2:** B1 mais "minutos desde o último pico" e "último período observado". Recebe a mesma informação que a regra simples e pode superá-la usando a forma da oscilação.

### 2.4 O que ainda precisa de referência
- **Hiperparâmetros do XGBoost em regressão:** os padrões do Probst et al. (2019) foram calculados para classificação (AUC). Para regressão, ou se usam os valores de fábrica, declarando a limitação, ou se busca uma referência. É decisão do Caio, e posso procurar.

### 2.5 Riscos já conhecidos
- **A regra simples pode ganhar,** porque os ciclos do WELL-00014 variam só 4%. Isso também é resultado: a física periódica basta, e o aprendizado de máquina ajuda só nos casos irregulares (o WELL-00001 varia 16%).
- **Poucos ciclos reais:** são cerca de 3 a 4 picos por arquivo de 5 h, ou seja, cerca de 100 ciclos reais ao todo.

---

## 3. Poços normais extras no pipeline oficial (decidido pelo Caio)

### 3.1 O que entra
Os poços com os 3 sensores: **WELL-00004, 00005, 00006 e 00007**, com 16.782 janelas depois de tirar a primeira hora. O WELL-00003 e o WELL-00019 só têm as pressões e ficam fora enquanto o modelo usar a T-JUS-CKP.

### 3.2 A pergunta em aberto: como dividir esses poços entre treino, validação e teste

| Opção | Como | Prós | Contras |
|---|---|---|---|
| **(a) Por poço inteiro** *(recomendação)* | Ex.: WELL-00005 e WELL-00006 no treino, WELL-00004 na validação, WELL-00007 no teste | Validação e teste com poço normal nunca visto; mede o uso em poço novo (Saeb et al., 2017, p. 2; Roberts et al., 2017, p. 916) | Poucos poços: cada conjunto fica com 1 ou 2 |
| (b) Por arquivo, dentro de cada poço | 70/15/15 dos arquivos de cada poço | Mais equilibrado | O mesmo poço fica nos dois lados: classe = poço de novo, só que agora no normal |

**Consequência:** o split oficial muda, e a validação deixa de ser só WELL-00001 × WELL-00014. **Isso deve resolver o teto da validação** (F1 = 1,000), que motivou o marco.

### 3.3 Passos
1. Reaproveitar a limpeza já feita no teste 4 (mesmas regras da Fase 2).
2. Janelar e extrair as features (mesmas da Fase 3 e da Fase 4).
3. Montar o novo split conforme a decisão (a) ou (b).
4. Refazer o dummy, o XGBoost de 30 e de 12 e a regra de desempate.

---

## 4. Outras pendências
- **Calibração do limiar:** ainda não foi feita. É opcional, depois.
- **Onde o bootstrap de 1.000 rodadas faz sentido:** depois do novo split.
- **Métricas por arquivo** (evento detectado ou não).
- **LSTM:** TensorFlow com GPU no Windows exige WSL2 (Fase 5).
- **Descartados pelo Caio (30/11):** a versão com 6 features; o CIC; comunicar ao Prof. Daniel.

---

## 5. Decisões que dependem do Caio

1. **Níveis da janela no DOE:** recomendação 10, 30, 45 e 90 min (180 opcional).
2. **Divisão dos poços normais extras:** recomendação por poço inteiro (opção a), e qual poço vai para cada conjunto.
3. **Camada B, hiperparâmetros da regressão:** valores de fábrica declarados, ou buscar uma referência.
4. **Camada B, variantes:** rodar B1 e B2 (recomendação) ou só uma.

---

## 6. Decisões do Caio (01/12/2026) e primeiro resultado

| Decisão | Escolha |
|---|---|
| 1. Níveis da janela | **10, 30, 45 e 90 min** |
| 2. Poços extras | **Por poço inteiro**: treino WELL-00005 e 00006, validação WELL-00004, teste WELL-00007 |
| 3. Hiperparâmetros da regressão | **Buscar referência**: suplementar do Grinsztajn et al. (2022), baixado da NeurIPS |
| 4. Variantes da camada B | **B1 e B2** |

**Novo split** (`src/split_v2_pocos_extras.py`, composição em `results/split_v2_composicao.csv`):

| Conjunto | Normais | Slugging |
|---|---|---|
| Treino | WELL-00001 4.089 + WELL-00005 9.087 + WELL-00006 6.444 | 66.684 simuladas + 5.660 do WELL-00014 + 270 do WELL-00001 |
| Validação | WELL-00001 1.114 + **WELL-00004 1.071** | 1.291 do WELL-00014 |
| Teste (reservado) | WELL-00001 1.354 + WELL-00007 180 | 1.045 do WELL-00014 |

**Resultado na nova validação** (`results/xgboost_passo2_split_v2.csv`, `results/baseline_dummy_split_v2.csv`):
- O dummy tira F1 de slugging 0,542, e o piso da PR-AUC é 0,371.
- O XGBoost de 30 features tira F1 **1,000**, e o de 12 tira **0,999** (2 alarmes falsos).
- **O teto continua**, ao contrário do que o plano esperava. O lado de slugging da validação ainda é o WELL-00014, o mesmo poço do treino. O WELL-00004 é um normal fácil (no teste 4, nenhum modelo deu alarme falso nele).
- Conclusão: o teto vem do slugging de um poço só. O único slugging real de outro poço é o arquivo do WELL-00001, e é o teste 1 que mede esse caso.

## 7. Resultado do desempate 30 × 12 (bootstrap de 1.000 rodadas, 02/12/2026)

**Como foi feito** (`src/bootstrap_desempate.py`):
- 1.000 rodadas (Efron e Tibshirani, 1986, p. 72).
- Em cada rodada, os arquivos do treino do split v2 são sorteados com reposição DENTRO de cada grupo (poço × classe), mantendo o tamanho do grupo (p. 62 e 63).
- Treinam-se o XGBoost de 30 e o de 12 (padrões de Probst et al., 2019) e mede-se o F1 de slugging na validação.
- Erro-padrão = desvio dos 1.000 F1, sem dividir por raiz de 1.000 (eq. 2.4, p. 56).

**Resultado** (`results/bootstrap_desempate_resumo.csv`):

| | 30 features | 12 features |
|---|---|---|
| F1 com o treino completo | 1,000 | 0,999 |
| Erro-padrão | 0,0001 | 0,0165 |
| Pior rodada | 0,998 | 0,775 |

- **Limite da regra:** 0,9999. O 12 ficou 0,0009 abaixo, então **a regra deu NÃO e o 30 continua o principal na validação.**
- **Diferença F1(30) − F1(12):** IC 95% de 0,000 a 0,047 e mediana de 0,002. O 12 nunca superou o 30.
- **Achado:** PR-AUC = 1,000 em todas as rodadas, nas duas versões. Os erros do 12 vêm do limiar 0,5, não do reconhecimento. Na pior rodada, um limiar de 0,98 acertaria tudo.

**Leitura aceita pelo Caio (02/12): entra no texto como resultado e limitação.**
- A regra foi aplicada como pré-registrada.
- A validação do 3W não discrimina as versões, porque o slugging dela é do mesmo poço do treino.
- A diferença aparece nos testes de poço novo (testes 1, 4 e 6).

**Figuras** (`src/figura_desempate.py`):
- `metodo_bootstrap_por_grupo.png`;
- `desempate_regra_um_erro_padrao.png`;
- `desempate_separacao_perfeita_limiar.png`.

**Próximo:** camada B, passo 1 (o alvo: minutos até o próximo pico).

## 8. Camada B, passo 1: o alvo (02/12/2026)

**Como foi feito** (`src/camada_b_alvo.py`; figuras por `src/figura_camada_b_alvo.py`):
1. P-TPT a 1 Hz dos 106 arquivos de slugging limpos, com os buracos curtos interpolados.
2. Período de cada arquivo pela autocorrelação calculada pela FFT. Nos 6 simulados sem pico na autocorrelação, entra o período do AMPD.
3. **D1** (`find_peaks`, Virtanen et al., 2020): média móvel de 60 s, distância mínima de 50% do período e proeminência de 30% da amplitude (percentis 5 a 95).
4. **D2** (AMPD, Scholkmann et al., 2012): sem parâmetros, rodando num sinal resumido a 1 ponto a cada 30 s.
5. **Conferência:**
   - período pelos picos × autocorrelação (± 15%);
   - concordância D1 × D2 (picos a menos de 15% do período um do outro);
   - grade de 45 combinações: suavização de 30, 60 e 120 s; distância de 30%, 50% e 70%; proeminência de 10% a 50%.
6. **Alvo:** minutos do fim da janela até o próximo pico do D1 (tabelas sem a 1ª hora).
7. **Confirmação sem futuro:** um pico só vale depois que a pressão cai 30% da amplitude abaixo dele. A regra simples e a variante B2 só usam picos confirmados.

**Resultados:**

| Grupo (mediana por arquivo) | Autocorrelação | Picos D1 | Concordância D1 × D2 | CV do período | Atraso até confirmar |
|---|---|---|---|---|---|
| WELL-00014 (31) | 79,7 min | 80,6 min | 1,00 | 4% | 13 min |
| WELL-00001 (1) | 55,6 min | 49,7 min | 0,91 | 16% | 10 min |
| Simulado (74) | 54,4 min | 54,2 min | 0,99 | 1% | 10 min |

- **Parâmetros:** a fração de arquivos com concordância ≥ 0,9 fica entre 68% e 73% em quase toda a grade. Os parâmetros quase não importam.
- **Alvo:** 67.580 janelas com alvo. No real, mediana de 32 min (máximo de 99); no simulado, mediana de 19 min, com cauda até 526.
- **Regra simples:** erra cerca de 14 min quando o período muda de um ciclo para o outro.
- **Detecção duvidosa:** 15 arquivos.
  - 12 simulados com "corcova": quebram o limite do AMPD de a maior frequência não passar de 4 vezes a menor (Scholkmann et al., 2012, p. 590).
  - 3 do WELL-00014, com poucos picos.
  - Nenhum está no teste.

**Decisões em aberto** (guia 4, itens 14 e 15):
- Parâmetros do D1. Recomendação: manter.
- Arquivos duvidosos. Recomendação: consenso por pico (d), com todos os arquivos (a) rodado à parte como checagem.
- Base: Frénay e Verleysen (2014), p. 849 a 856 e 862, usados por analogia, porque o artigo é de classificação.

**Figuras:**
- `camada_b_picos_sobre_sinal.png`;
- `camada_b_alvo_dente_de_serra.png`;
- `camada_b_conferencia_detectores.png`;
- `camada_b_distribuicao_alvo.png`.

**Decisões do Caio (02/12/2026):**
- **14: parâmetros do D1 mantidos** (60 s, 50% e 30%).
- **15: consenso por pico (opção d)** na análise principal, com todas as janelas (opção a) à parte como checagem.
- Aplicação: coluna `proximo_pico_consenso` em `data/processed/camada_b_alvo_sem1h.parquet`.
- Ficam no treino 58.897 janelas simuladas e 4.359 reais; na validação, 899; no teste, 728.
