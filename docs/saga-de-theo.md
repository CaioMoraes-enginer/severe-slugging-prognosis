---
tags: [tcc, saga, overview, ludico]
---

# 🌊 A Saga de Théo, o Vigia do Abismo
### *a jornada do TCC contada como história*

> **O que é isto:** um jeito rápido, criativo e **mastigado** de dar um "overview" do TCC inteiro. Cada fase do projeto vira um **capítulo** de um livro. A parte de história é pra grudar na memória; a linha **🔍 Na vida real** traduz cada capítulo pro que a gente de fato fez. Este arquivo é **incremental**: a cada trabalho nosso, a skill [saga-do-tcc](skills-pt/saga-do-tcc/SKILL.md) escreve o próximo pedaço — nunca apaga o anterior.

> 🗺️ **Fluxograma lúdico da trilha inteira:** [`explicacoes/trajeto-ludico-do-tcc.html`](explicacoes/trajeto-ludico-do-tcc.html)

> 📖 **Onde Théo está agora:** Capítulos **0, 1, 2 e 3 escritos** ✅ · entrando no **Capítulo 4** ✍️ · faltam os Capítulos 5 → 9 (ainda nas brumas do futuro).

---

## 🎭 Quem é quem (a "bíblia" da história)

| Na história | Na vida real |
|---|---|
| **Théo, o Vigia** — herói que tem o dom de **prever** (não de lutar) | O algoritmo de **prognóstico** que estamos construindo |
| **Golfão, o Leviatã** — a Fera que **respira a cada ~85 min** (no Covil); quando desperta em fúria, sacode os canos | O **severe slugging** (golfada severa); período real de ~80 a 89 min no WELL-00014 (os "41 min" antigos eram o eco, corrigido em 30/11/2026) |
| **O Abismo Azul** | O poço de petróleo **offshore** |
| **A Plataforma** — quem Théo protege, precisa do aviso a tempo | A operação real que sofre com a golfada |
| **O Grande Arquivo** — biblioteca de ~700 pergaminhos | O **dataset 3W** da Petrobras |
| **O Covil** 🐉 | **WELL-00014** — onde mora ~97% do slugging real |
| **A Vila-Controle** | **WELL-00001** — viu a Fera 1 vez; serve pro "antes × depois" |
| **Os Simulacros** — ilusões de treino | Os dados **simulados** (OLGA) |
| **Os Sentidos fiéis de Théo** | P-TPT, P-MON-CKP, T-TPT, T-JUS-CKP |
| **O Olho do Fundo** 👁️ — quase sempre cego, só abre perto da Fera (traiçoeiro!) | **P-PDG** — morto (=0) na maioria dos poços normais reais |
| **A Comporta** — lenda que um dia poderia domar a Fera, mas raríssima | **ABER-CKP** — a *choke*, presente em só ~16% dos casos |

---

## 📜 Prólogo — O Abismo e a Fera

Lá no fundo do **Abismo Azul**, vive **Golfão**, um Leviatã que ninguém vê, mas todos sentem. De tempos em tempos — mais ou menos **a cada 85 minutos** (por muito tempo se achou que eram 41: era o eco da respiração) — ele **respira**, e sua respiração vira uma onda que sobe pelos canos e faz a **Plataforma** tremer. Quando ele desperta de vez, é a **fúria**: a golfada severa.

Ninguém consegue matá-lo (ainda). Mas há uma esperança: se alguém aprendesse a **sentir o Leviatã antes do bote**, daria tempo de avisar a Plataforma. Esse alguém é **Théo** — um jovem Vigia cujo dom não é a espada, e sim os **olhos que enxergam o que ainda não veio**.

> 🔍 **Na vida real:** o objetivo do TCC é **prever** a golfada severa com alguns minutos de antecedência (prognóstico), **não** eliminá-la. Domar a Fera (mitigação) fica para outro herói — é *trabalho futuro*.

---

## 📖 Capítulo 0 — O Chamado ✅

Théo arruma a mochila: forja um **diário** (o caderno onde tudo será anotado), recebe o **mapa** e entra no **Grande Arquivo**, um labirinto com ~700 pergaminhos. A maioria não interessa. Ele separa só dois tipos: os de **Calmaria** e os de **Fúria** — e guarda o resto na estante.

> 🔍 **Na vida real:** montamos o projeto (pastas, ambiente Python, Git), baixamos o **3W** e escolhemos trabalhar só com as **classes 0 (Normal) e 3 (Severe Slugging)**. Fase 0 concluída.

---

## 📖 Capítulo 1 — Aprendendo a Ouvir a Fera ✅

Théo passa noites ouvindo o Abismo. Aos poucos, três verdades aparecem:
1. O Leviatã tem **batimento**: respira num compasso que, na época, Théo mediu como **~41 minutos** (mais tarde, no Capítulo 4, descobriu que o relógio dele só contava até 60: o compasso real é de **~85 minutos**).
2. O que denuncia a Fera **não é o tamanho** dela — é o **tremor**. Na Calmaria tudo é liso; na Fúria, tudo **treme**.
3. Um dos instrumentos, o **Olho do Fundo**, é **mentiroso**: quase sempre está cego e só "acorda" quando a Fera aparece. Se Théo confiar nele, vai achar que aprendeu a Fera — quando na verdade só decorou *quando o olho abre*.

> 🔍 **Na vida real:** a exploração (EDA) achou o **período de ~41 min** (FFT com teto de 60 min; corrigido em 30/11/2026 para ~80 a 89 min no WELL-00014, ver o tira-teima), mostrou que a **variabilidade (desvio-padrão)**, e não o nível, separa slugging de normal, e expôs a armadilha do **P-PDG** (vivo no slugging, morto no normal → risco de vazamento). Fase 1 concluída.

---

## 📖 Capítulo 2 — A Purificação dos Sentidos ✅

Antes de prever qualquer coisa, Théo precisa de sentidos **limpos**. Ele varre 199 pergaminhos e cura cada instrumento: joga fora as leituras **congeladas** (agulha travada) e as **mortas** (o Olho do Fundo marcando zero), sem inventar dado onde não havia. Fecha o capítulo com um **retrato honesto** dos seus sentidos: quais dá pra confiar sempre, quais só às vezes, e qual é raro demais.

Num detalhe, na pressa, ele deixou uma **fininha névoa de ~30 segundos** escapar na beira de alguns trechos mortos (coisa de **0,09%** do total). Mas Théo é assim: releu o próprio diário, **voltou e dissipou a névoa** — conferindo pergaminho por pergaminho até não sobrar um só ponto inventado. Vigia honesto conserta até o próprio deslize.

> 🔍 **Na vida real:** limpeza das **199 instâncias** (93 Calmaria de WELL-00001 + 32 Fúria real + 74 Simulacros). Congelados/mortos → ausentes; interpolação só de gaps curtos (≤30 s); **sem normalizar** (fica pra depois, pra não vazar). Sentidos confiáveis: **P-MON-CKP e T-JUS-CKP (100%)**, P-TPT (97%), T-TPT (87%); **P-PDG só 53%** (usar só onde vivo) e **ABER-CKP só 16%** (a Comporta é rara). A "névoa de 30 s" foi **auditada e corrigida em 17/07/2026** (função `interp_short_gaps`, re-rodada e verificada: 199/199 ok, 0 pontos fabricados; disponibilidade intacta) — erro #15 no banco. Fase 2 concluída **e auditada**.

---

## 📖 Capítulo 3 — As Janelas do Tempo ✅

Théo entendeu que não adianta olhar um instante solto: pra **prever**, ele talha **Janelas do Tempo** — recortes dos **últimos 30 minutos** — e treina o olhar para reconhecer, só pela janela, se é Calmaria ou se a Fúria vem chegando. Passou o Grande Arquivo inteiro pela lâmina e encheu um baú com **quase 85 mil recortes**.

Mas, ao contar o baú, teve **duas revelações**. Primeira: há **muito mais retratos da Fúria do que da Calmaria** — o Leviatã deixou marcas por toda parte. *(No caderno antigo, Théo havia anotado o contrário; releu, riscou com honestidade e corrigiu — palpite não é contagem.)* Segunda, mais séria: **quase 9 em cada 10 desses retratos vieram dos Simulacros**, não da Fera de verdade. Théo, fiel ao método, tomou uma decisão de ouro: **guardou os Simulacros só para treinar**, e reservou para a **prova final apenas os retratos REAIS** — do Covil e da Vila-Controle. Assim, quando ele disser "sei reconhecer a Fera", será a Fera *de verdade*, sem truque.

> 🔍 **Na vida real:** Fase 3 — **Janelamento** concluído (`src/janelamento.py`). Look-back **30 min**, stride **60 s**, features **P-MON-CKP + P-TPT + T-JUS-CKP**, rótulo **por instância** (sem 103), seed 42. Deram **79.021** janelas de treino, **2.918** de validação e **2.873** de teste — e o **val/teste são 100% dados REAIS** (WELL-00014 + WELL-00001), quase balanceados, enquanto os **simulados foram todos pro treino** (reforço). Descobertas: o slugging é **maioria** das janelas (~9:1) e **87% dele é simulado** — daí a estratégia "real-no-teste". Arrays salvos **sem escala** (o scaler vem na Fase 4). Ficaram **duas apostas registradas** pra medir depois: normalização (global × por-instância × por-poço) e 2 × 3 sentidos.

## ✍️ Capítulo 4 — Os Dois Aprendizes *(começa a seguir…)*

Com o baú de retratos pronto, Théo procura **dois mestres** para aprender a julgar: um que **guarda a memória do passado** e sente o ritmo do tremor (a LSTM), e outro que **junta pistas soltas como um detetive** (o XGBoost). Amanhã, ele vai colocar os dois lado a lado — e ainda testar suas apostas: normalizar os retratos de um jeito ou de outro, olhar com dois sentidos ou três — pra ver **quem enxerga a Fera primeiro e melhor**…

> 🔍 **Na vida real:** Fase 4 — baseline. Instalar TensorFlow + XGBoost; treinar LSTM (sequência) × XGBoost (features da janela) × baseline burro; rodar as ablações de normalização e 2×3 features; métricas F1 + PR-AUC + precisão/recall com várias sementes.

---

## 🌫️ Nas brumas do futuro *(capítulos ainda por escrever)*

- **Capítulo 5 — O Refino…** → afiar o dom até o limite. *(Fase 5 — otimização)*
- **Capítulo 6 — A Antecipação…** → a pergunta de ouro: **quanto tempo antes** Théo consegue gritar "vem aí!"? *(Fase 6 — avaliação + lead time)*
- **Capítulo 7 — O Raio-X da Verdade…** → uma lente que mostra **por que** Théo sabe (pra não ser sorte nem truque). *(Fase 7 — SHAP/XAI)*
- **Capítulo 8 — O Retrato Falado…** → desenhar o **retrato do poço propenso**: a "cara" de quem abriga a Fera, pra reconhecê-la em outros abismos. *(Fase 8 — persona & generalização)*
- **Capítulo 9 — A Crônica Final…** → Théo escreve a saga inteira e a apresenta ao Conselho. *(Fase 9 — escrita & defesa)*
- **Epílogo — O Próximo Herói…** → alguém pegará **a Comporta** para enfim **domar** o Leviatã. *(Trabalho futuro — mitigação)*

---

## Relacionados
[tcc-progress-log](estado-do-projeto/tcc-progress-log.md) · [00 - Dossie Metodologico (indice)](dossie-metodologico/00-indice.md) · [Fase 2 - Limpeza](dossie-metodologico/fase-2-limpeza.md) · [metodologia_fases](skills-pt/tcc-slugging/references/metodologia_fases.md) · [saga-do-tcc](skills-pt/saga-do-tcc/SKILL.md) · [MOC - Mapa do Conhecimento](mapa-do-conhecimento.md)
