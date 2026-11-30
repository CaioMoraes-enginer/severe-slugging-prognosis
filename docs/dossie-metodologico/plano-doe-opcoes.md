---
tags: [tcc, metodologia, doe, experimentos]
---

# Planejamento de experimentos (DOE): opções para o Caio decidir

> **Criado em 28/11/2026 · Status: em aberto.** Nada aqui está decidido. O documento reúne a bibliografia e as opções para justificar os **parâmetros que são nossos** (os ⚠️ do [`00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md`](../../00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md)) por meio de um experimento planejado, e não por escolha solta.

## 1. A ideia
Um parâmetro nosso (janela, passo, limiares, split) vira um **fator** do experimento, com alguns **níveis** testados. A **resposta** é o desempenho do modelo (F1 nas três formas e PR-AUC). As **sementes** são as **réplicas**. O resultado diz quais fatores pesam, qual faixa é boa e qual é ruim, e esse resultado passa a ser o "porquê" do parâmetro.

## 2. As duas escolas, e onde elas se encontram

| | DOE clássico (estatística) | Ajuste de parâmetros em ML |
|---|---|---|
| **Pergunta central** | Quais fatores têm efeito significativo e qual é a superfície de resposta? | Que configuração dá o melhor modelo com o orçamento de computação disponível? |
| **Ferramentas** | Fatorial completo e fracionado, ANOVA, superfície de resposta (CCD, Box-Behnken); princípios de aleatorização, replicação e blocagem | Busca aleatória, importância (peso) de cada hiperparâmetro, análise de sensibilidade, testes não paramétricos para comparar modelos |
| **Referências** | Montgomery e Runger, *Estatística Aplicada e Probabilidade para Engenheiros*, 7. ed. (Rio de Janeiro: LTC, 2021), cap. 13 (p. 264) e cap. 14 (p. 283 a 329), na Minha Biblioteca; Lujan-Moreno et al. (2018), seções 2.1 e 2.2 | Bergstra e Bengio (2012), p. 1; Probst et al. (2019), p. 2; Bartz et al. (2023), p. 31 e 92; Demšar (2006), p. 1 e 8 |
| **Ponto forte** | Mede efeito e interação de cada fator com significância estatística | Barato quando há muitos parâmetros; mostra que poucos importam |

**A ponte entre as duas:** Lujan-Moreno, Howard, Rojas e Montgomery (2018) aplicam DOE clássico a hiperparâmetros de random forest: triagem com fatorial fracionado e ANOVA, fatorial completo para confirmar, e superfície de resposta para achar a melhor região (seções 1, 4.1 a 4.3).

## 3. Fatores candidatos (os nossos parâmetros)

| Fator | Valor atual | Níveis possíveis | Já há base para a faixa? |
|---|---|---|---|
| A. Janela (look-back) | 30 min | 15 / 30 / 60 min | 📚 Turan e Jäschke (2021), p. 2 e 4 (janela como hiperparâmetro); 📚 Vargas et al. (2019), seção 2.1 (ciclo de 30 a 60 min) |
| B. Passo (stride) | 60 s | 30 / 60 / 120 s | ⚠️ |
| C. Limiar de congelamento | 60 s | 30 / 60 / 120 s | ⚠️ |
| D. Limiar de interpolação | 30 s | 10 / 30 / 60 s | ⚠️ |
| E. Sensores | 3 | 2 (sem P-TPT) / 3 | 📊 Fase 3 (ablação registrada) |
| F. Conjunto de features (XGBoost) | 30 | 12 (oscilação e forma) / 30 | 📊 Fase 4 (atalho de nível) |
| G. Normalização (LSTM) | global | global / por instância / por poço | 📊 Fase 3 (ablação registrada) |

Réplicas: sementes (📚 Vargas et al., 2019, seção 4.1, Regra 4: média e desvio-padrão entre rodadas). Resposta: F1 (classe slugging, macro, micro) e PR-AUC na validação real.

**Custo:** os fatores C e D exigem refazer a limpeza; A, B e E exigem refazer o janelamento; F e G só mudam o modelo. O XGBoost treina rápido; a LSTM é cara.

## 4. Opções de desenho

**Opção 1. DOE clássico em duas fases** (Montgomery; Lujan-Moreno et al., 2018)
Triagem com fatorial fracionado em dois níveis por fator + ANOVA para ver quais pesam; fatorial completo nos que pesam; superfície de resposta se valer a pena. Mais rigor estatístico; mais rodadas.

**Opção 2. Lado ML** (Bergstra e Bengio, 2012; Probst et al., 2019)
Sortear configurações dentro das faixas, treinar, e medir o peso de cada fator na resposta. Mais barato com muitos fatores; menos clássico para defender significância.

**Opção 3. Meio-termo** (o que o Caio descreveu)
- Fatores de **qualidade do dado** (C, D) e de **janelamento** (A, B, E): triagem fatorial com o **XGBoost**, que é barato, e ANOVA para medir o peso de cada um.
- Fatores de **modelo** (F, G): ablação direta.
- Configuração escolhida aplicada à **LSTM**.
- Comparação final XGBoost × LSTM com réplicas (sementes) e teste não paramétrico (Demšar, 2006), com a ressalva de que o artigo trata de vários conjuntos de dados.

## 6. Achado no livro: ablação "um fator de cada vez" pode enganar
Montgomery e Runger (2021, p. 287): experimentos fatoriais são a **única** maneira de descobrir **interações** entre fatores; mudar um fator de cada vez pode apontar uma condição ótima errada. As ablações registradas até agora (janela 15/30/60, 2 × 3 sensores, normalização) são exatamente "um fator de cada vez". Se dois fatores interagem (por exemplo, janela e passo), a ablação isolada não enxerga. Isso pesa a favor das opções 1 ou 3 (com fatorial) para os fatores de dado e de janela.

O mesmo capítulo abre com um caso parecido com o nosso (p. 283): **7 fatores** dariam 2^7 = 128 testes, e um **fatorial fracionário** resolveu com 16 corridas (1/8). A p. 284 separa a fase **exploratória (screening)** da fase de **otimização**, as mesmas duas fases de Lujan-Moreno et al. (2018).

## 7. Chutes iniciais (28/11/2026, ainda não decididos)
- **Desenho:** opção 3 (meio-termo).
- **Triagem:** fatorial fracionário em dois níveis com o **XGBoost** (barato) nos fatores de **dado e janela**: A janela, B passo, C limiar de congelamento, D limiar de interpolação, E sensores. Base: Montgomery e Runger (2021, p. 283, 284 e 287); Lujan-Moreno et al. (2018), seções 1 e 4.1.
- **Fatores de modelo** (F conjunto de features, G normalização): ablação direta.
- **Réplicas:** sementes, com média e desvio-padrão (Vargas et al., 2019, seção 4.1, Regra 4).
- **Análise:** ANOVA dos efeitos principais e interações; os fatores que pesam vão para a fase de otimização (superfície de resposta), se valer o custo.
- A configuração escolhida vai para a LSTM; a comparação final XGBoost × LSTM usa réplicas e teste não paramétrico (Demšar, 2006).

## 5. O que falta antes de decidir
1. ~~Livro de DOE clássico~~ **resolvido:** Montgomery e Runger, *Estatística Aplicada e Probabilidade para Engenheiros*, 7. ed. (LTC), na Minha Biblioteca. Pelo sumário, o cap. 14 cobre fatorial, 2^k, blocagem, fatorial fracionário 2^(k-p) e superfície de resposta. Sumário e ficha conferidos (Rio de Janeiro: LTC, 2021; cap. 14 nas p. 283 a 329). **Falta ler o conteúdo** das seções que forem usadas.
2. Baixar o PDF do Lujan-Moreno et al. (2018), que é Elsevier.
3. Escolher a opção (1, 2 ou 3), os fatores que entram e os níveis.
