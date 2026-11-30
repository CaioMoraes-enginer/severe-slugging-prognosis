---
tags: [tcc, metodologia, fase3, janelamento, selecao-variaveis]
---

# Fase 3 — Janelamento e Seleção de Variáveis (decisões de projeto)

> **Data das decisões:** 17/07/2026 · **Status:** ✅ **executado** (arrays gerados; ablações de scaler e 2×3 features rodam na Fase 4). · **Entrega para:** Cap. 3 (Pré-processamento / Janelamento / Seleção de atributos) e Cap. 4 (composição do split).

Esta nota guarda **o raciocínio e o "porquê"** de cada escolha do janelamento, para redação da Metodologia. Verificado **no dado** (não no texto).

---

## 1. Look-back (tamanho da janela de entrada)

**Decisão: 30 minutos** (= 1.800 amostras a 1 Hz).

**Por quê:** o modelo não classifica o poço inteiro de uma vez; ele desliza uma **janela** pela série e, em cada posição, lê só o passado recente e decide Normal(0)/Slugging(1). O tamanho da janela é o "quanto de passado" ele enxarga por decisão.
- O slugging tem **período dominante de ~41 min** (achado da caracterização, via FFT). Uma janela de **30 min cobre ~⅔ do ciclo** → captura a **assinatura oscilatória incipiente** (o "tremor") **sem exigir o ciclo inteiro** — coerente com o objetivo de *prognóstico* (perceber cedo), não só detecção tardia.
- **< 15 min:** reação mais rápida, mas pode não conter oscilação suficiente para separar as classes.
- **60 min:** vê o ciclo completo, porém aproxima-se de "detecção depois do fato" e encarece a LSTM (3.600 passos/janela).
- **Trade-off:** janela maior = mais contexto, reação mais lenta, mais custo; menor = mais reativa, menos sinal. 30 min é o meio-termo. *(Fica em aberto testar 15/30/60 por ablação na Fase 4.)*

**Apoio na literatura (conferido em 28/11/2026):**
- **Vargas et al. (2019)**, seção 2.1, item 3: o severe slugging tem *periodicidade bem definida, em torno de 30, 45 ou 60 min*. O nosso período medido (mediana ≈ 41 min) cai dentro dessa faixa, e a janela de 30 min corresponde ao menor desses períodos. Na seção 2.3 (Tabela 1), a janela usada pelos especialistas da Petrobras para **confirmar** o evento é de 5 h. Como o objetivo aqui é **antecipar**, e não confirmar, usamos uma janela bem menor que a de confirmação.
- **Turan e Jäschke (2021)**: tratam o tamanho da janela como hiperparâmetro e testam 300, 600 e 900 s no 3W. Isso sustenta a ablação 15/30/60 min prevista.
- Referências completas e links: [bibliografia-metodologia-fase-4.md](bibliografia-metodologia-fase-4.md).

**Frase pronta para a monografia:** "O severe slugging apresenta período dominante de aproximadamente 41 min nas instâncias analisadas, compatível com a faixa de 30 a 60 min descrita por Vargas et al. (2019). Adotou-se uma janela de 30 min, que cobre cerca de dois terços do ciclo: suficiente para capturar o início da oscilação sem exigir o ciclo completo, o que é coerente com o objetivo de prognóstico."

## 2. Stride (passo do deslizamento)

**Decisão: 60 s** (executado; consta em `src/janelamento.py` e no `manifesto.json`). *(Correção de 28/11/2026: uma versão anterior desta nota dizia ~10 s, valor que chegou a ser proposto mas não foi o executado.)* As janelas se sobrepõem; janelas consecutivas a 1 Hz seriam quase idênticas → autocorrelação altíssima e risco de overfitting/otimismo. Um passo de 60 s **subamostra a sobreposição**, reduzindo redundância entre exemplos sem perder a dinâmica (o ciclo dura ~41 min). Marins et al. (2021) também usam passo fixo de janela deslizante (50 amostras) no 3W.

## 3. Seleção de variáveis de entrada (X) — o ponto central

**Decisão: usar 3 variáveis — `P-MON-CKP`, `P-TPT`, `T-JUS-CKP`.** `T-TPT` fica reservada para **ablação**; `P-PDG`, `ABER-CKP` e todo o resto **fora**.

### 3.1 O arquivo tem 29 colunas — mas "coluna" ≠ "sensor útil"
Triagem completa (NA% médio agregado nas 199 instâncias do escopo; C0 = Normal, n=93; C3 = Slugging, n=106):

| Coluna | NA% C0 | NA% C3 | Balde | Entra? |
|---|:--:|:--:|---|:--:|
| **P-MON-CKP** | 0,0 | 0,1 | pressão a montante do choke de produção | ✅ |
| **P-TPT** | 0,0 | 0,1 | pressão de fundo (TPT) | ✅ |
| **T-JUS-CKP** | 0,0 | 0,1 | temperatura a jusante do choke | ✅ |
| T-TPT | 0,0 | 0,1 | temp. de fundo — *congela no Normal* (ver §3.3) | ⏸️ ablação |
| P-PDG | 0,0 | 0,1 | pressão PDG — *morta em 0 no Normal* (ver §3.3) | ❌ |
| ABER-CKP | 100,0 | 70,8 | abertura do choke de produção | ❌ |
| ABER-CKGL | 100,0 | 70,8 | abertura do choke de gas-lift | ❌ |
| P-ANULAR | 0,0 | 69,9 | pressão no anular | ❌ |
| P-JUS-CKGL | 0,0 | 69,9 | pressão a jusante do choke de gas-lift | ❌ |
| QGL | 0,0 | 69,9 | vazão de gas-lift | ❌ |
| T-PDG | 0,0 | 69,9 | temperatura no PDG | ❌ |
| ESTADO-DHSV/M1/M2/PXO/W2/XO | 0,0 | 99,1 | flags liga/desliga de equipamento | ❌ |
| ESTADO-SDV-GL/SDV-P/W1 | 0,0 | 69,9 | flags liga/desliga de equipamento | ❌ |
| P-JUS-BS | 100,0 | 100,0 | vazia nos poços estudados | ❌ |
| P-JUS-CKP | 100,0 | 100,0 | vazia | ❌ |
| P-MON-CKGL | 100,0 | 100,0 | vazia | ❌ |
| P-MON-SDV-P | 100,0 | 100,0 | vazia | ❌ |
| PT-P | 100,0 | 100,0 | vazia | ❌ |
| QBS | 100,0 | 100,0 | vazia | ❌ |
| T-MON-CKP | 100,0 | 100,0 | vazia | ❌ |
| class / state | 16,8 | 5,1 | **rótulos** (gabarito), não sensores | rótulo |

### 3.2 Os motivos de exclusão, por balde
- **Rótulos (2):** `class`, `state` — são o alvo, não entrada.
- **Colunas estruturalmente vazias (7):** `P-JUS-BS`, `P-JUS-CKP`, `P-MON-CKGL`, `P-MON-SDV-P`, `PT-P`, `QBS`, `T-MON-CKP` — 100% ausentes nos dois lados. **Não há dado** — exclusão não é escolha, é ausência.
- **Flags de estado de equipamento (9 `ESTADO-*`):** liga/desliga discreto de válvulas (DHSV, SDV, W1/W2, XO) e bombas (M1/M2), não medições contínuas. Além disso, **presença fortemente correlacionada com a classe** (≈0% ausente no Normal × 70–99% ausente no Slugging) → risco de vazamento.
- **Sistema de gas-lift / anular (`ABER-CKGL`, `P-JUS-CKGL`, `QGL`, `P-ANULAR`, `T-PDG`):** não é onde vive a assinatura do slugging na coluna de produção; e também têm presença **class-correlacionada** (0% × ~70%).
- **`ABER-CKP` (choke de produção):** exatamente a alavanca que a "persona"/mitigação gostaria de usar, mas **ausente em 100% do Normal e ~71% do Slugging** → só ~16–29% de disponibilidade. Não dá para sustentar como atributo (ver [Fase 2 - Limpeza](fase-2-limpeza.md) §6).

### 3.3 A parte sutil — "presença/vida" da variável denuncia a classe (vazamento de proveniência)
NA% cru esconde duas armadilhas capturadas na limpeza (ver [Fase 2 - Limpeza](fase-2-limpeza.md) §4 e §8):
- **`P-PDG`** aparece com NA% ~0 nos dois lados, **mas está morta em 0** (sensor de fundo desligado) em ~92% do Normal real; só "vive" no Slugging (WELL-00014 + simuladas). Disponibilidade útil **após limpeza: 53%**, quase toda do lado Slugging. Usá-la ensinaria *"PDG vivo ⇒ Slugging"* — **proveniência (real×simulado), não física**.
- **`T-TPT`** também parece cheia, mas **congela no Normal** → disponibilidade útil **72% no Normal × 100% no Slugging**. Falta class-correlacionada, mais branda → **reservada para ablação**, não no baseline.
- **Consequência de projeto:** o núcleo de entrada precisa ser **vivo e disponível nas DUAS classes em taxas parecidas**. Isso deixa **P-MON-CKP e T-JUS-CKP (100%/100%)** e **P-TPT (~93%/100%)**. Além disso, dropar instâncias que não têm uma variável introduziria **viés de classe** (a perda cairia mais no Normal) → prefere-se o núcleo sempre-disponível a descartar instâncias.

### 3.4 Por que essas 3 fazem sentido físico
As **duas pressões (P-MON-CKP a montante do choke e P-TPT no fundo)** são onde a golfada imprime sua **oscilação característica** (a assinatura é a **variabilidade/tremor**, não o nível — ver [Fase 1 - EDA e Caracterização](fase-1-eda-e-caracterizacao.md)). `T-JUS-CKP` entra como apoio térmico, 100% presente. Alinha-se ao conjunto de ~8 variáveis de processo de **Vargas (2019)**, aqui reduzido pelo filtro anti-vazamento.

### 3.5 Descoberta na execução — desbalanceamento invertido e domínio do simulado (17/07/2026)
Ao contar as janelas válidas (30 min, sem NaN) no escopo, dois fatos surgiram (verificados no dado, stride 60 s):
- **O slugging é MAIORIA das janelas, não minoria.** Razão Normal:Slugging ≈ **0,11:1** (≈9× mais janelas de Slugging). Contraria a estimativa preliminar da Parte 2 do relatório (~2,4:1 a favor do Normal) — que assumia outro escopo. Causa: as instâncias simuladas são longas (~16 h) e as normais (WELL-00001) perdem muitas janelas por NaN (P-TPT congelado).
- **87% das janelas de Slugging são SIMULADAS** (só ~13% reais, do WELL-00014). → treinar/testar "no saco" avaliaria majoritariamente em simulado. **Decisão:** split honesto (ver §5) — real no val/teste, simulado no treino.
- **Efeito do P-TPT no Normal:** exigir P-TPT derruba as janelas normais de **27.726 → 8.128** (−70%), porque o P-TPT congela no WELL-00001. Isto torna a escolha 2-features × 3-features um **trade-off medível** → **ablação registrada**: `{P-MON-CKP, T-JUS-CKP}` (recupera o Normal, melhora o balanço) × `{+P-TPT}` (mais física, pior balanço). Roda na Fase 4.

## 4. Rótulo (y)

**Decisão: rótulo por instância** — janela de instância de Slugging → 1; de Normal → 0. **Motivo:** nenhuma das 700 instâncias tem o rótulo de transição **103** → não existe onset Normal→Slugging *dentro* do arquivo; o prognóstico é **entre instâncias inteiras** (ver [feedback-erros-a-evitar](../estado-do-projeto/feedback-erros-a-evitar.md) #6). O *lead time* será medido depois (Fase 6), no crescendo das simuladas.

## 5. Anti-vazamento (regras de ouro) e o split honesto
- **Split por instância** (nunca por janela): todas as janelas de uma instância no mesmo conjunto — senão janelas vizinhas quase-idênticas vazam entre treino/teste.
- **Split "real-no-teste" (decisão 17/07/2026):** dado o domínio do simulado (§3.5), **validação e teste contêm SÓ dado REAL** — instâncias separadas do **WELL-00014** (Slugging) e do **WELL-00001** (Normal), 70/15/15 por instância (seed 42). **Todos os simulados + a 1 instância de slug do WELL-00001 vão para o TREINO** (reforço/pré-treino). Assim o número-título mede *"detecta slugging REAL?"*.
- **Scaler ajustado só no treino** e aplicado a val/teste — mas **os arrays são salvos SEM escala**; o scaler é um passo trocável do pipeline (Fase 4).
- **Ablação de normalização pré-registrada (3 braços), roda na Fase 4:**
  1. **Global** (fit no treino) — preserva amplitude relativa (o discriminador). *Hipótese: melhor.*
  2. **Per-instância** — normaliza cada instância pelo próprio baseline; testa "forma × amplitude" (padronizar por std pode apagar o discriminador de amplitude). *Hipótese: generaliza mas pode perder sinal.*
  3. **Per-poço** — mal-posto pelos dados (Normal = 1 poço; simuladas empilhadas como "SIMULATED"). *Hipótese pré-registrada: degrada — confirma a limitação estrutural.* Rodar mesmo assim: **um negativo bem-desenhado é resultado** e vira argumento de defesa.
- **Desbalanceamento:** tratado no modelo (peso de classe / threshold), com **PR-AUC** além de F1. Nunca descartar janelas de Slugging.

## 6. Saídas (executado em 17/07/2026)
`src/janelamento.py` → `data/processed/janelas_L1800_s60_3feat/` (X/y `.npy` + `meta_*.csv` + `manifesto.json`). Arrays **sem escala**, float32, **0 NaN**. Números do split:

| Split | Janelas | % positiva (Slug) | Composição |
|---|--:|--:|---|
| Treino | 79.021 | 93,6% | Simulado 66.684 + WELL-00014 6.938 + WELL-00001 5.399 |
| Validação | 2.918 | 53,8% | **100% REAL** (WELL-00014 + WELL-00001) |
| Teste | 2.873 | 43,4% | **100% REAL** (WELL-00014 + WELL-00001) |

Val/teste balanceados e 100% reais → avaliação honesta. Tamanho em disco ~1,8 GB (X_train 1,7 GB) — `data/processed` é gitignored. **Ablações a gerar quando rodarem:** `janelas_..._2feat` (sem P-TPT) para o teste 2×3 features.

## Relacionados
[Fase 2 - Limpeza](fase-2-limpeza.md) · [Fase 1 - EDA e Caracterização](fase-1-eda-e-caracterizacao.md) · [dataset_3w](../skills-pt/tcc-slugging/references/dataset_3w.md) · [armadilhas_comuns](../skills-pt/tcc-slugging/references/armadilhas_comuns.md) · [metodos_slugging_literatura](../skills-pt/tcc-slugging/references/metodos_slugging_literatura.md) · [bibliografia](../skills-pt/tcc-slugging/references/bibliografia.md) · [00 - Dossie Metodologico (indice)](00-indice.md)

> ⚠️ **CORREÇÃO (30/11/2026):** o período de cerca de 41 min citado nesta nota era a **harmônica** do ciclo real. A FFT usada tinha teto de 60 min e não enxergava o ciclo de cerca de 85 min do WELL-00014. Pela autocorrelação e pelos picos no tempo, o período real do WELL-00014 é de cerca de 80 a 89 min, e o do simulado, de cerca de 48 a 53 min. Por isso, a justificativa "30 min cobrem cerca de 2/3 do ciclo" não vale mais: a janela vira fator do DOE. Ver `fase-4-marco-mudanca-de-rota.md`, seção 8.1.
