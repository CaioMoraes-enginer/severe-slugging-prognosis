# Severe Slugging — Referência Físico-Operacional

## Definição

**Severe Slugging** (em português: **Intermitência Severa**) é uma instabilidade hidráulica no escoamento multifásico em poços de petróleo offshore, caracterizada pela alternância periódica entre longos períodos de produção de líquido e ejeções violentas de gás com líquido.

Fontes de referência: Vargas (2019), Theyab (2018), Meglio et al. (2012).

## Causa física

O fenômeno surge de uma **distribuição não homogênea das fases gás e líquido** dentro das tubulações. Dois fatores dominam a dinâmica:

1. **Acúmulo de líquido na base da tubulação (riser).** Durante fase de baixa velocidade, o líquido escorre e se acumula na parte mais baixa do circuito submarino, bloqueando o fluxo de gás.

2. **Compressão do gás retido.** O gás continua chegando pela linha de produção e se comprime atrás do bloqueio líquido. Quando a pressão do gás vence a coluna hidrostática do líquido acumulado, ocorre a ejeção em alta velocidade e alta pressão.

Este ciclo é **periódico** e **auto-sustentado** enquanto as condições operacionais o permitem.

## Efeitos nas variáveis dos sensores

O padrão característico é **oscilação periódica em todas as variáveis de pressão**, com defasagem entre sensores.

- **P-PDG** (fundo do poço): oscila com amplitude proporcional à coluna hidrostática deslocada. Sensor mais próximo à origem física do fenômeno.
- **P-TPT** (leito marinho): oscila com defasagem em relação ao P-PDG. A diferença de fase pode indicar a velocidade de propagação da onda de pressão.
- **P-MON-CKP** (montante à choke, superfície): oscila com maior amplitude visual (menor pressão média, mesmo delta absoluto). É onde o operador humano tipicamente identifica o slugging.
- **Temperaturas**: variam menos, mas podem apresentar dente-de-serra suave em correlação com as compressões/expansões do gás.
- **QGL, P-JUS-CKGL, T-JUS-CKGL**: pouco relevantes em poços surgentes (elevação natural, sem gas lift ativo).

O período típico de oscilação varia de minutos a dezenas de minutos, dependendo do arranjo geométrico do poço.

## Consequências operacionais

- **Danos à instalação:** as ejeções em alta velocidade e pressão causam fadiga em tubulações, válvulas e equipamentos de topside.
- **Prejuízo à separação:** o gerenciamento das fases (óleo, gás, água) na plataforma pressupõe fluxo relativamente estável. A alternância brusca compromete os separadores.
- **Queda geral de produção:** o fluxo médio efetivo cai porque parte do tempo o líquido está parado ou escorrendo de volta.
- **Risco de segurança:** picos de pressão podem exceder limites de projeto.

Por isso a Petrobras considera slugging uma anomalia de alto potencial de impacto na produção (Vargas, 2019).

## Por que prognóstico e não detecção?

**Detecção reativa:** quando o operador percebe o slugging, ele já está causando danos.

**Prognóstico:** com **sliding window** sobre o histórico recente de sensores, um modelo pode capturar sinais precursores — variações sutis de pressão que precedem o ciclo instável — e emitir alerta com **lead time** suficiente para uma ação corretiva (ex: ajuste de choke, aumento de gas lift auxiliar, mudança de setpoint).

Este é o **diferencial** do TCC em relação a Vargas (2019) e Fernandes Junior (2022), que tratam anomalias como "foto estática" (Projeto PRH, 2024).

## Distinguir de fenômenos correlatos

- **Instabilidade no Fluxo (classe 4 do 3W):** similar ao slugging mas **sem periodicidade definida**. Pode evoluir para intermitência severa. Não deve ser confundida — em caso de dúvida, examinar a autocorrelação da série de pressão. Slugging tem pico claro em uma frequência; instabilidade tem espectro difuso.

- **Ruído normal do escoamento multifásico:** flutuações estocásticas de baixa amplitude, sem estrutura periódica. Não é anomalia.

## Ações operacionais para reverter

Contexto útil para a discussão de "utilidade prática" na monografia:

- **Estrangulamento da choke:** aumenta a contrapressão e pode desestabilizar o ciclo de acúmulo.
- **Gas lift auxiliar:** injeção de gás na base para reduzir a coluna hidrostática efetiva.
- **Aumento da rotação do bombeamento** (quando aplicável).
- **Reprojeto da geometria de riser** (solução permanente, envolve tempo e investimento).

Um prognóstico com lead time de 5-10 minutos é suficiente para iniciar as duas primeiras ações. Justificar isto na monografia (Capítulo 4, discussão) reforça o valor prático do trabalho.

## Coerência esperada no SHAP

Ao rodar SHAP no melhor modelo (Fase 7), a hierarquia esperada de importância é aproximadamente:

1. **P-PDG e P-TPT** — o slugging nasce no fundo/leito.
2. **P-MON-CKP** — onde a oscilação chega amplificada.
3. **T-TPT, T-JUS-CKP** — como validação secundária (variam pouco mas correlacionam).
4. **QGL, P-JUS-CKGL, T-JUS-CKGL** — próximo de zero em poços surgentes.

Se o SHAP violar drasticamente esta hierarquia (ex: temperatura dominando pressão), há três hipóteses a investigar:
- Vazamento de dado (rótulo escapou como feature).
- Sensor de pressão descalibrado num subconjunto majoritário do treino.
- Padrão espúrio aprendido (ex: alguma constante que correlaciona com poços específicos).

## Fontes bibliográficas

- **Meglio et al. (2012)** — trabalho de referência sobre a origem física da intermitência severa.
- **Theyab (2018)** — revisão dos mecanismos e estratégias de mitigação.
- **Vargas (2019)** — descrição do fenômeno no contexto do 3W dataset (Cap. 2.1.2.3 do TCC do Prof. Daniel resume bem).
- **Fernandes Junior (2022)** — abordagem de classificação retroativa.


## Relacionados

[dataset_3w](dataset_3w.md) · [metodos_slugging_literatura](metodos_slugging_literatura.md) · [modelos_ml](modelos_ml.md) · [bibliografia](bibliografia.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
