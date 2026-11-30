# MARCO DA FASE 4: a mudança de rota (30/11/2026)

> **Por que este documento existe.** Esta é a decisão mais importante do TCC até aqui. Ela tem que aparecer no texto como um **marco**, com evidência, método, figura e análise. Aqui fica o registro completo: o que aconteceu, em que ordem, o que foi medido, o que a bibliografia diz, o que o Caio decidiu e o que ainda falta.

---

## 1. Resumo em uma frase

Os dados do 3W só permitem **reconhecer** o severe slugging **em andamento**, porque nenhuma instância da classe 3 tem período normal nem transitório antes do evento. Por isso, o TCC passa a ter **duas camadas**:

- **A. Detecção precoce:** reconhecer o slugging com 30 min de sinal, contra a janela de 5 h que os especialistas usam para confirmar.
- **B. Prognóstico:** durante o slugging, prever **quantos minutos faltam para o próximo pico de pressão**.

**Decisão do Caio, 30/11/2026:** A + B, com a camada B feita agora, com o XGBoost.

---

## 2. A linha do tempo (como chegamos aqui)

| Passo | O que foi feito | O que mostrou | Onde está |
|---|---|---|---|
| 1 | Baseline dummy na validação | Piso: F1 de slugging 0,70; PR-AUC 0,538 | `src/baseline_dummy.py`, `results/baseline_dummy.csv` |
| 2 | XGBoost (padrões de Probst et al., 2019) com 30 e 12 features | **F1 = 1,000 nas duas versões**: a validação satura, porque nela classe = poço | `src/xgboost_passo2.py`, `results/xgboost_passo2.csv` |
| 3 | Bibliografia sobre testes que diferenciam modelos | Separar por grupo, por fonte e por tempo (Roberts, 2017; Leinonen, 2024; Saeb, 2017); benchmark do 3W (Vargas, 2019) | `bibliografia/fichamentos/` |
| 4 | Caso de uso definido pelo Caio | O alerta deve servir em **poços novos** e no **monitoramento dos mesmos poços** | `testes/README.md` |
| 5 | **Seis testes de generalização** | O modelo de 12 features generaliza; o de 30 depende do atalho de nível; o simulado não substitui o real; faltam poços normais | `testes/`, `testes/RESULTADOS_COMPILADOS.md` |
| 6 | Levantamento das preocupações | A mais séria: **"cadê o prognóstico?"** | conversa de 30/11/2026 |
| 7 | **Conferência dos rótulos no 3W bruto** | Classe 3: slugging do primeiro ao último segundo rotulado; nenhuma instância tem o "antes" | `src/figura_marco_rota.py`, `results/marco_rotulos_por_classe.csv` |
| 8 | Ciclos dentro do slugging | Picos de pressão regulares (variação do período de 4% no WELL-00014) | idem, painel (b) da figura |
| 9 | **Decisão do Caio** | A + B, com B agora | guias 1 a 4 |

---

## 3. As evidências

### 3.1 Os rótulos do 3W (instâncias reais)

O 3W rotula cada instante como normal (0), transitório (100 + classe) ou regime permanente do evento (classe). Segundo Vargas et al. (2019, p. 5), **o transitório foi pensado como período pré-evento, para a classificação antecipada**.

| Classe | Evento | Instâncias reais | Com período normal | Com período transitório (pré-evento) |
|---|---|---|---|---|
| 1 | aumento abrupto de BSW | 4 | 4 | 4 |
| 2 | fechamento espúrio da DHSV | 22 | 22 | 22 |
| **3** | **severe slugging** | **32** | **0** | **0** |
| 4 | instabilidade de fluxo | 343 | 0 | 0 |
| 5 | perda rápida de produtividade | 11 | 11 | 11 |
| 6 | restrição rápida no PCK | 6 | 6 | 6 |
| 7 | incrustação no PCK | 36 | 36 | 36 |
| 8 | hidrato na linha de produção | 14 | 14 | 14 |
| 9 | hidrato na linha de serviço | 57 | 57 | 14 |

Fonte: `results/marco_rotulos_por_classe.csv`, gerado por `src/figura_marco_rota.py`.

**Leitura:** a classe 3 (e a 4) é a única sem o "antes". Com ela não dá para aprender "estava normal e vai virar slugging", **qualquer que seja o modelo** (XGBoost ou LSTM). A LSTM lê a sequência, mas também não teria exemplos do "antes".

### 3.2 A primeira hora sem rótulo (achado de 30/11/2026)

- Em **todos os 32 arquivos reais** de slugging, a **primeira hora (60 min) não tem rótulo**. Os simulados não têm esse trecho.
- O pipeline (Fase 3) rotulou as janelas por arquivo, então janelas dessa hora entraram como slugging.
- No teste 1, **todos os erros do modelo de 12 features ficaram nos primeiros 40 min**, ou seja, dentro dessa hora.
- Vargas et al. (2019, p. 6) mandam manter os instantes sem rótulo como estão.
- **Pendência:** decidir como tratar essas janelas (ver a seção 7).

### 3.3 Os ciclos dentro do slugging (base da camada B)

| Grupo | Arquivos | Horas | Picos | Período mediano | Variação do período |
|---|---|---|---|---|---|
| WELL-00014 (real) | 31 | 184 | 129 | 80 min | 4% |
| WELL-00001 (real) | 1 | 6 | 6 | 50 min | 16% |
| Simulado | 74 | 1.185 | 1.725 | 53 min | 2% |

- Detecção: P-TPT suavizada em 1 min, picos com pelo menos 10 a 15 min de distância e proeminência de 30% da amplitude.
- **Pendência:** a Fase 1 mediu um período de cerca de 41 min (45 min no real), e o detector aqui dá de 80 a 86 min no WELL-00014. Pode estar pulando picos, ou a medida da Fase 1 pode ter usado outra coisa. Isso precisa ser resolvido no primeiro passo da camada B.

### 3.4 O teto da validação e os testes

Validação original: F1 = 1,000 com 30 e com 12 features. Os testes (`testes/RESULTADOS_COMPILADOS.md`) mostram:

| Teste | 30 features | 12 features |
|---|---|---|
| Slugging em poço novo (recall) | 0,43 | 0,89 |
| Poço novo, treino só com real (F1) | 0,00 | 0,93 |
| Alarme falso em normal novo (com outros poços no treino) | 0,36 | 0,12 |
| Futuro do mesmo poço (F1) | 0,998 | 0,972 |

**Figura do marco:** `results/reports/figs/marco_mudanca_de_rota.png`
- (a1) uma instância da classe 8, que tem o "antes" (normal e transitório);
- (a2) uma da classe 3, só o "durante" (a primeira hora fica sem rótulo);
- (b) os ciclos de pressão dentro do slugging;
- (c) a validação satura, e os testes de poço novo separam os modelos.

---

## 4. As opções discutidas (e por que A + B)

| Opção | O que é | Prós | Contras | Decisão |
|---|---|---|---|---|
| **A** | Detecção precoce: reconhecer com 30 min, contra a janela de 5 h dos especialistas (Vargas et al., 2019, seção 2.3, Tabela 1, p. 4) | Honesta, tem referência e usa o fator janela que já estava no DOE | Não é "prever antes do início" | **sim** |
| **B** | Prever o próximo pico de pressão durante o slugging | É prognóstico de verdade, combina com o título e é útil ao operador (agir no choke antes da golfada) | Problema novo (regressão); precisa de bibliografia de previsão; a regra periódica simples pode ganhar | **sim, agora** |
| C | Procurar a transição em outros eventos (hidrato → slugging; instabilidade → slugging, Vargas et al., 2019, p. 4) | Prognóstico do início | O 3W não rotula essa passagem; especulativo | não (trabalho futuro) |
| D | Trocar "prognóstico" por "detecção" no título | Simples | Mexe no título aprovado; com a B, deixa de ser necessário | não, mas o refinamento será **comunicado ao Prof. Daniel** |

**Na camada B, o que prever (proposto e aceito):** **minutos até o próximo pico**. Comparar sempre com a regra simples "o próximo pico vem um período depois do último", porque os ciclos são muito regulares. É a mesma lógica do dummy.

**A nova ordem do TCC:**
1. Camada B com o XGBoost.
2. DOE, já incluindo a janela (5, 10, 15 e 30 min) para a camada A.
3. LSTM (Fase 5) nas duas camadas.
4. SHAP (Fase 7) nas duas camadas.
5. Teste oficial, uma vez só, e escrita.

---

## 5. Bibliografia do marco

| Referência | O que sustenta | Status |
|---|---|---|
| Vargas et al. (2019), p. 3 | Periodicidade de 30, 45 ou 60 min; detectar com antecedência permite agir no poço | conferido (Docling) |
| Vargas et al. (2019), p. 4, seção 2.3, Tabela 1 | Janela de 5 h usada pelos especialistas para confirmar o severe slugging | conferido (Docling) |
| Vargas et al. (2019), p. 4 | A instabilidade de fluxo pode evoluir para severe slugging (base do trabalho futuro C) | conferido (Docling) |
| Vargas et al. (2019), p. 5 | Rótulos por instante; o transitório como período pré-evento, para a classificação antecipada | conferido (Docling) |
| Vargas et al. (2019), p. 6 | Instantes sem rótulo ficam como estão | conferido (Docling) |
| Marins et al. (2021), p. 8 e 9 | Classes 0, 3 e 4 sem transitório no 3W; confusão entre hidrato (8) e slugging (3) | conferido |
| Saeb et al. (2017), p. 2; Roberts et al. (2017), p. 916 e 924; Leinonen et al. (2024), p. 1 | Base dos testes que revelaram o teto | conferido (Docling) |
| Geirhos et al. (2020), p. 667 a 670 | Atalho e testes fora da distribuição | conferido |
| Pedersen et al. (2017), *Int. J. Multiphase Flow*, p. 2 e 3 | As 4 etapas do ciclo do severe slugging | **a fichar** (Docling feito; ler inteiro na camada B) |
| "Improved severe slugging modeling and mapping" (2024, *Geoenergy Sci. Eng.*), p. 1 e 2 | O ciclo em 4 estágios; modelos de período | **a fichar** |
| "Comprehensive review of severe slugging..." (2024, *Chem. Eng. Res. Des.*, DOI 10.1016/j.cherd.2024.11.034), p. 1, 5 e 6 | Regime cíclico; tipos SS1, SS2, SS3 e oscilação | **a fichar** |
| "Early detection of closed-loop slugging patterns..." (*Comput. Chem. Eng.*) | Detecção precoce de slugging com aprendizado não supervisionado (diálogo com a camada A) | **a fichar** |
| Medida de erro de previsão (Hyndman e Koehler, 2006, *Int. J. Forecasting*, DOI a conferir: 10.1016/j.ijforecast.2006.03.001) | MAE e erro relativo à regra simples (naive) para avaliar a camada B | **pedir ao Caio** (Elsevier) |

---

## 6. Como escrever no TCC (onde e o quê)

Ver o guia 3, a seção "Marco: da detecção ao prognóstico". Em resumo:

- **Metodologia, uma seção própria, "Reformulação do problema a partir dos dados":**
  - a sequência dummy → XGBoost → teto → testes → rótulos do 3W → decisão;
  - figura `marco_mudanca_de_rota.png` e tabela de rótulos por classe.
  - Citar: Vargas et al. (2019, p. 4, 5 e 6), Marins et al. (2021), Saeb et al. (2017), Geirhos et al. (2020).
- **Resultados:** dois blocos, camada A (detecção) e camada B (prognóstico do próximo pico).
- **Discussão:** o 3W não permite prever o início do slugging; o que é possível e o que fica para trabalho futuro (opção C).
- **Limitações:** a primeira hora sem rótulo; o slugging real de praticamente um poço; a validação com classe = poço.

---

## 7. Lembretes (o que ainda falta para o marco ficar completo)

1. ⏳ **Primeira hora sem rótulo:** decidir com o Caio se as janelas que tocam essa hora saem do treino e da avaliação (Vargas et al., 2019, p. 6), e refazer os testes 1 e 2 para ver se os "erros" somem.
2. ⏳ **Período dos ciclos:** conciliar os 41 min da Fase 1 com os 80 a 86 min de agora (camada B, passo 1).
3. ⏳ **Fichar com o Docling** os artigos de física do slugging da pasta (camada B, passo 0).
4. ⏳ **Pedir ao Caio** a referência de medida de erro de previsão (Hyndman e Koehler, 2006).
5. ⏳ **Figura da camada B:** previsão do próximo pico, XGBoost contra a regra simples, por arquivo.
6. ⏳ **Figura da camada A (DOE):** acerto em função da janela (5, 10, 15 e 30 min).
7. ⏳ **LSTM (Fase 5):** repetir as duas camadas e montar a figura comparando XGBoost e LSTM nelas.
8. ⏳ **SHAP (Fase 7):** o que explica a detecção e o que explica a previsão do pico.
9. ⏳ **Comunicar ao Prof. Daniel** o refinamento (A + B), com esta nota e a figura.
10. ⏳ **Métricas por arquivo** (evento detectado ou não), além de por janela (Marins et al., 2021, p. 8).
11. ⏳ **Pendências dos testes**, ainda abertas: poços normais extras no pipeline oficial, a versão com 6 features, a calibração do limiar e onde o bootstrap faz sentido.
