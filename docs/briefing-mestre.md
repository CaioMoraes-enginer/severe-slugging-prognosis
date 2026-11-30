---

## tags: [tcc, briefing, master] data_criacao: 2026-05-15 ultima_revisao: 2026-05-15 status: ativo etapa_atual: 1 inicio_oficial: 2026-05-18 defesa_prevista: 2027-12

# 🎯 Briefing Mestre — TCC

> [!info] Documento âncora do projeto Atualizado toda **sexta à tarde**. Colado no início de toda sessão com o Claude. Tudo que muda menos fica em cima; tudo que muda mais fica embaixo.

---

## 📌 Identidade do projeto

- **Autor:** Caio Leandro de Moraes
- **Orientador:** Prof. Dr. Daniel Julien Barros da Silva Sampaio
- **Instituição:** UNESP / FEG — Campus de Guaratinguetá
- **Curso:** Engenharia Mecânica
- **Programa de fomento:** PRH-ANP/MCT nº 34
- **Linha de pesquisa:** Exploração e Produção de Recursos Naturais Energéticos
- **Início oficial:** 18/maio/2026
- **Defesa prevista:** dezembro/2027
- **Janela total de trabalho:** ~19 meses

---

## 🎯 Título de trabalho

**Prognóstico de Anomalias em Poços de Petróleo: Uma Abordagem Comparativa entre Deep Learning e Gradient Boosting**

---

## ❓ Pergunta de pesquisa

> Como antecipar a ocorrência de _Severe Slugging_ em poços de petróleo _offshore_ com confiabilidade e generalização entre poços, integrando interpretabilidade ao modelo preditivo?

---

## 🔀 Atualização de direção — 04/07/2026 (LER PRIMEIRO)

> [!important] O projeto pivotou. Vários itens antigos abaixo estão **superados** por esta seção.
> - **De:** raso em vários poços + normalização + teste em muitos poços inéditos.
> - **Para:** **estudo profundo de UM poço rico em slugging (WELL-00014)** + destilar uma **"persona" generalizável do poço propenso** (fingerprint de risco: regime de pressão, gradientes, `ABER-CKP`, variabilidade), com gráficos **antes × depois**. **WELL-00001 = controle** (tem normal + 1 slugging).
> - **Fora de escopo:** simular casos (OLGA) e provar mitigação ("zerar" o slugging) → **trabalho futuro** (bancada).
> - **Look-back** é de **minutos–horas** (não 15–60 s): o slugging tem período de minutos e janela de referência ~5 h.
> - **Passo a passo vivo:** `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (10 fases) e a skill `tcc-slugging/references/metodologia_fases.md`. Achado que motivou o pivô: ~97% do slugging real vem de 1 poço (ver `00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`, Parte 2).

## 🎯 Objetivos

### Geral

Desenvolver e comparar modelos de aprendizado de máquina (LSTM e XGBoost) para o **prognóstico antecipado** de _Severe Slugging_ em poços _offshore_, aplicando XAI (SHAP) para garantir interpretabilidade — avançando da detecção reativa para a predição proativa.

### Específicos

- Selecionar e pré-processar dados de _Severe Slugging_ do repositório 3W
- Aplicar janela deslizante (_sliding window_) para estruturação temporal
- Implementar e treinar modelo LSTM
- Implementar e treinar modelo XGBoost
- Comparar desempenho via Precisão, Revocação e F1-Score
- Destilar e avaliar a **generalização da característica (persona)** do poço propenso *(atualizado 04/07 — antes: "generalização entre diferentes poços")*
- Aplicar SHAP no modelo de melhor desempenho (ponte para a persona)

---

## 🧪 Stack técnica

|Categoria|Decisão|
|---|---|
|Dataset|3W (Vargas et al., 2019)|
|Eventos de interesse|"Operação Normal" + "Severe Slugging"|
|Modelos|LSTM (Keras/TensorFlow) + XGBoost|
|Estruturação temporal|Sliding Window (look-back a definir)|
|XAI|SHAP (TreeSHAP p/ XGBoost, KernelSHAP p/ LSTM)|
|Métricas|Precisão, Revocação, F1-Score|
|Linguagem|Python|
|Libs principais|TensorFlow/Keras, XGBoost, scikit-learn, SHAP, pandas, NumPy, Matplotlib|
|Versionamento|Git|
|Ambiente|_preencher: venv? conda? Docker?_|

---

## 🧭 Decisões fixas

> _Já tomadas — não revisitar a não ser com motivo forte._

- ✅ Foco exclusivo em _Severe Slugging_ (outras anomalias do 3W não entram)
- ✅ Comparação **apenas** entre LSTM e XGBoost (não adicionar outros modelos)
- ✅ SHAP como técnica XAI (não LIME, não Anchor)
- ✅ Métricas: Precisão, Revocação e F1 (acurácia descartada por desbalanceamento)
- ✅ Validação honesta com foco em 1 poço (WELL-00014) + WELL-00001 como controle + simuladas *(atualizado 04/07 — antes: "poços distintos no treino/teste"; inviável com só ~2 poços reais com slugging)*
- ✅ Texto do TCC em LaTeX (template UNESP `abntex2`), referências via BibTeX
- ✅ Segundo cérebro em Obsidian; gestão de referências em Zotero

---

## 🌫️ Decisões em aberto

> _Pendências metodológicas. Cada item tem um prazo-alvo pra ser fechado._

- [ ] **Tamanho do look-back** — escala de **minutos–horas** (o slugging tem período de minutos; janela ref. ~5 h). Testar p.ex. 5/15/30 min ⏳ _fechar na Fase 3_ *(corrigido 04/07 — 15–60 s era curto demais)*
- [ ] **Lead time alvo** — quantos segundos antes do evento queremos prever? ⏳ _fechar até Etapa 3_
- [ ] **Subset de sensores** — usar todos ou selecionar via feature importance? ⏳ _fechar até Etapa 4_
- [ ] **Balanceamento de classes** — SMOTE / class weight / subsampling? ⏳ _fechar até Etapa 4_
- [ ] **Estratégia de validação** — k-fold por poço ou leave-one-well-out? ⏳ _fechar até Etapa 5_
- [ ] **Threshold de decisão** — default 0.5 ou otimizar via curva PR? ⏳ _fechar até Etapa 5_
- [ ] **Quais poços para teste de generalização** — selecionar pelo perfil ou aleatório? ⏳ _fechar até Etapa 6_

---

## 🗺️ Roteiro completo (cronograma realista mai/2026 → dez/2027)

### Ano 1 — 2026 (meses 1-7 do projeto)

- [ ] 🔄 **Etapa 1** — Revisão bibliográfica `[mai–out/2026]` ← **ATUAL**
- [ ] **Etapa 2** — Análise exploratória da base 3W `[jul–dez/2026]`
- [ ] **Etapa 3** — Pré-processamento e janelamento `[out/2026–fev/2027]`
- [ ] **Etapa 4** — Desenvolvimento e treino inicial `[dez/2026–mai/2027]`

### Ano 2 — 2027 (meses 8-19 do projeto)

- [ ] **Etapa 5** — Otimização e validação cruzada `[mar–jul/2027]`
- [ ] **Etapa 6** — Testes de generalização `[jun–set/2027]`
- [ ] **Etapa 7** — Implementação do SHAP `[jul–out/2027]`
- [ ] **Etapa 8** — Avaliação crítica dos resultados `[set–out/2027]`
- [ ] **Etapa 9** — Redação de artigos e relatórios intermediários `[out–nov/2027]`
- [ ] **Etapa 10** — Exame de qualificação `[out/2027]`
- [ ] **Etapa 11** — Escrita da monografia final `[out–dez/2027]`
- [ ] **Etapa 12** — Defesa do TCC `[dez/2027]`
- [ ] **Etapa 13** — Relatório final `[dez/2027]`

> [!note] Sobre o cronograma As etapas se sobrepõem propositalmente. Revisão bibliográfica continua mesmo quando começa a análise exploratória — é assim que TCC técnico funciona. O importante é a etapa **dominante** de cada mês.

---

## 📍 ESTADO ATUAL

> _Bloco vivo — atualiza toda sexta._

> [!important] Etapa em curso: **Etapa 1 — Revisão Bibliográfica** _(mai–out/2026 — Mês 1 de 19)_

### Última atualização

`2026-05-15 (sex)`

### O que avançou esta semana

- Segundo cérebro estruturado em Obsidian (vault TCC)
- Briefing Mestre criado e validado
- Filosofia de trabalho definida (Obsidian + VS Code + Claude como parceiro)

### Travas e dúvidas atuais

- Nenhuma — estamos no marco zero, semana de setup pela frente

### Próximo passo concreto

- **Segunda 18/mai:** instalar Zotero + Better BibTeX e começar a Semana 1 do Plano de Arrancada

### Métricas de progresso (Etapa 1)

- Papers lidos: `0/15` _(meta para fim da Etapa 1)_
- Notas conceituais criadas: `0/12`
- Fichamentos completos: `0`
- Capítulo 2 (escrita): `~10%` _(esqueleto já existe no main.tex)_

---

## 🔮 Marcos próximos — Mês 1 (18/mai – 14/jun)

- [ ] **Semana 1 (18-24/mai):** Setup completo do fluxo de trabalho (Zotero, Obsidian, Git, templates)
- [ ] **Semana 2 (25-31/mai):** Fichamento dos 2 papers-base (Vargas 2019, TCC do Ian)
- [ ] **Semana 3 (01-07/jun):** Fichamento de Tariq 2021 + Fernandes Jr 2022 e primeira inspeção do 3W
- [ ] **Semana 4 (08-14/jun):** Consolidação de 8 notas conceituais + reunião com orientador

> Ver detalhamento em Plano de Arrancada - Mês 1

---

## 📚 Glossário mínimo

> _Para contexto rápido em sessões. Definições curtas, uma linha cada._

- **Severe Slugging** — instabilidade hidráulica em poços _offshore_ com acúmulo de líquido e ejeções de alta pressão
- **3W dataset** — repositório público com séries temporais de sensores de poços (Vargas, 2019)
- **Sliding Window** — técnica que reestrutura série temporal em blocos de histórico recente
- **Look-back** — quantos passos passados o modelo enxerga em cada janela
- **Lead time** — tempo de antecedência entre o alerta gerado e o evento real
- **LSTM** — rede recorrente com células de memória, capta dependências temporais longas
- **XGBoost** — _gradient boosting_ de árvores, eficiente e competitivo em dados tabulares
- **SHAP** — atribui contribuição marginal de cada feature à predição via valores de Shapley
- **F1-Score** — média harmônica entre Precisão e Revocação
- **TreeSHAP** — variante eficiente do SHAP para modelos baseados em árvores
- **KernelSHAP** — variante agnóstica a modelo, mais lenta mas universal

---

## 🔗 Links rápidos

### Dentro do vault

- Plano de Arrancada - Mês 1 — roteiro tático das próximas 4 semanas
- 01 - Referências — fichamentos de papers
- 02 - Conceitos — notas atômicas
- 03 - Diário — daily notes do projeto
- 04 - Experimentos — logs dos modelos
- 06 - Reuniões com orientador

### Externos

- **Repositório 3W:** https://github.com/petrobras/3W
- **Pasta LaTeX:** `C:\Users\caiol\OneDrive\Desktop\PRH bolsa\1_Pesquisa_Oficial\Texto_TCC`
- **Pasta código Python:** _preencher_
- **Zotero biblioteca:** _preencher_

---

## 📝 Log de mudanças do briefing

> _Registro de quando este documento foi alterado de forma relevante._

- **2026-05-15** — Criação do documento e definição do cronograma realista (mai/2026 → dez/2027)
- **2026-07-04** — Pivô de direção: estudo profundo de 1 poço (WELL-00014) + persona generalizável; mitigação/simulação viram trabalho futuro; look-back corrigido p/ minutos–horas. Passo a passo vivo migrado para `00_GUIAS_DO_TCC/1_onde_estamos_progresso.html` (10 fases) + `metodologia_fases.md`.

---

> [!tip] Como usar este briefing
> 
> 1. **Toda sexta**, atualizar `📍 ESTADO ATUAL` e `🔮 Marcos próximos`
> 2. **Ao fechar uma decisão em aberto**, mover de `🌫️ Decisões em aberto` para `🧭 Decisões fixas`
> 3. **Ao concluir uma etapa**, marcar `[x]` no roteiro e atualizar `etapa_atual` no frontmatter
> 4. **Antes de sessão com o Claude**, colar este documento inteiro no início da conversa