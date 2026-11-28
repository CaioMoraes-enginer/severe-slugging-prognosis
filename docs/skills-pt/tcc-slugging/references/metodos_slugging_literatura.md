# Métodos da literatura — o que funciona e o que não (Severe Slugging)

Síntese de 9 estudos recentes sobre identificação/detecção/predição e mitigação de Severe Slugging offshore. Serve de **cérebro de metodologias**: o que a literatura mostra que **dá certo**, o que **não dá**, e o melhor a aproveitar para o nosso problema (prognóstico + persona). Ver citações completas em [bibliografia](bibliografia.md).

## 1. Métodos data-driven que FUNCIONAM (detecção/identificação)

| Estudo | Método | Dado | Resultado | Lição pra nós |
|--------|--------|------|-----------|----------------|
| **Bayazitova et al. (2024)** | RNN **LSTM + GRU** + **Algoritmo Genético** p/ otimizar hiperparâmetros | **3W** (21 poços) | **2 GRU empilhados, F1 = 0,97** (supera Turan&Jaschke 2021, Santos 2021, Gatta 2022) | Valida LSTM; **testar GRU também** (competitivo e mais barato). GA é alternativa forte ao Optuna. |
| **De Maman et al. (2024)** (UFRGS+Petrobras) | Não-supervisionado: **SOM vs GTM** (mapas) p/ **detecção precoce** em malha fechada | FOWM (simulado) + real | **GTM > SOM** (melhor orientação/predição e mais fácil de otimizar) | Não-supervisionado ajuda quando rótulo é escasso (nosso caso). PDG e choke no centro do controle. |
| **Xu et al. (2023)** | **Seleção de sinais** + extração de features + classificador; **usar só a fase de acúmulo de líquido** p/ detecção precoce; **PCA** | Experimental (riser em S) | **90%** de acerto com sinais do **topo do riser** em **37,2 s** de amostragem | Seleção de sinal/local importa muito; detectar cedo pela fase de acúmulo = precursor (nosso prognóstico). |
| **Casolo (2022)** (Cognite/NorwAI) | **Análise Topológica de Dados (TDA)**: Takens embedding + homologia persistente sobre sinais de pressão → features topológicas → ML supervisionado | Real + simulado | Identifica slugging e classifica regimes com acurácia | **Feature engineering avançada** alternativa às estatísticas (mean/std/…). Vale como diferencial. |

**Padrão comum:** os **sinais de pressão** (fundo/PDG, topo do riser, montante da choke) e a **pressão diferencial** são os mais informativos. Feature engineering vai de estatísticas simples → wavelets (tempo-frequência) → TDA (topológica).

## 2. O que NÃO funciona bem / armadilhas (dito pela própria literatura)

- **Modelos físicos (model-based) exigem dados de facility/operação que quase nunca existem offshore** (Pedersen et al., 2017). → **justifica a abordagem data-driven** (a nossa).
- **Controle anti-slug ainda tem problema de robustez** e frequentemente **reduz a produção** ao estabilizar (Pedersen 2017). → por isso deixamos **mitigação como trabalho futuro**; é genuinamente difícil.
- **PDG é apontado como o MELHOR sinal para controle anti-slug** (Diehl 2019, via De Maman 2024) — MAS no **3W os PDG reais estão majoritariamente mortos/congelados em zero** (nosso achado). ⚠️ Tensão importante: fisicamente é o melhor sensor, mas no nosso dado é inutilizável nos poços reais normais → não dá pra depender dele. Ver [armadilhas_comuns](armadilhas_comuns.md).
- **F1 agregado alto (0,97; 0,95) é de DETECÇÃO em todas as classes** → **não é comparável direto** com nosso prognóstico de slugging específico (mesma ressalva do [tcc-bibliografia](../../tcc-bibliografia/SKILL.md)).

## 3. Física para fundamentar a PERSONA (características generalizáveis)

- **Critério de Bøe (1981)** (via Nair/Sarica 2018): há slugging quando a **taxa de aumento de pressão na base do riser** (coluna de líquido/hidrostática) **supera a taxa de aumento de pressão na tubulação** (compressão do gás). Critério < 1 → slugging esperado. → **isso fundamenta fisicamente nossos GRADIENTES** (`P-PDG − P-TPT`, `P-TPT − P-MON-CKP`) como features da persona.
- **Regime propício:** slugging aparece em **vazões baixas/médias** e em **reservatórios em fim de vida** (pouca energia para empurrar o líquido do riser) — Chen 2025, Banjara/Sarica. → a **persona = regime de baixa vazão / pressão declinante**.
- **Geometria** (tubulação descendente + riser vertical, forma J/S) é causa-raiz — mas o 3W **não traz geometria**; usamos as **assinaturas de pressão como proxy**.
- **Subtipos** SS1/SS2/SS3 (comprimento do slug vs comprimento do riser) e **4 estágios** do ciclo: formação → produção → blowout → refluxo (fallback). Útil pra descrever a assinatura.

## 4. Mitigação — para o TRABALHO FUTURO (não implementar agora)

Revisões de mitigação (Chen 2025; Alameedy; Pedersen 2017):
- **Estrangulamento controlado da choke (controlled choking)** — comprovado em campo, é a alavanca principal → conecta direto com nossa `ABER-CKP` da persona.
- **Gas lift** — suprime slugging **e** aumenta produção em poços de baixa vazão.
- **Condicionadores de fluxo / geometria do riser** (fase de projeto).
- **Foam lift** (poços de gás).
- **Futuro:** controle inteligente + integração de sensores + IoT/5G para monitoramento em tempo real → é **exatamente onde o nosso prognóstico se encaixa** (dar lead time para acionar a mitigação conhecida).

## 5. Como isso robustece o NOSSO TCC

1. **Modelos:** LSTM validado pela literatura; **incluir GRU** na comparação (competitivo/mais barato). Otimização: Optuna **ou** Algoritmo Genético.
2. **Features:** priorizar **pressões + gradientes** (fundamentados no critério de Bøe); considerar **TDA/wavelets** como feature engineering avançada (diferencial).
3. **Seleção de sinal:** foco na fase precursora (acúmulo de líquido) = casa com prognóstico; PCA/seleção reduz dimensionalidade.
4. **Persona:** fundamentada fisicamente (Bøe + regime de baixa vazão/pressão declinante) → característica **generalizável**, não específica do poço.
5. **Trabalho futuro:** mitigação por choking/gas lift + controle inteligente — nosso prognóstico habilita a ação.
6. **Honestidade:** F1 alto da literatura é detecção agregada; comparar sempre reportando tarefa/dataset/versão.


## Relacionados

[severe_slugging](severe_slugging.md) · [modelos_ml](modelos_ml.md) · [dataset_3w](dataset_3w.md) · [bibliografia](bibliografia.md) · [armadilhas_comuns](armadilhas_comuns.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
