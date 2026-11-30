# Severe Slugging Prognosis

<div align="center">

**Machine learning aplicado a series temporais de pocos offshore**

LSTM + XGBoost + SHAP sobre o dataset publico 3W da Petrobras

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Dataset](https://img.shields.io/badge/Dataset-3W-0B7285)](https://github.com/petrobras/3W)
[![Status](https://img.shields.io/badge/status-fase_4_em_andamento-E9C46A)](#estado-do-projeto)
[![License](https://img.shields.io/badge/code-MIT-176B4D)](LICENSE)

</div>

> **📌 Guias do TCC (comece por aqui):** [`00_GUIAS_DO_TCC/`](00_GUIAS_DO_TCC/): progresso, discussões e resultados, roteiro do texto, decisões e justificativas.
>
> **Por que cada decisão do TCC:** [`00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md`](00_GUIAS_DO_TCC/4_decisoes_e_justificativas.md) · **Documentação completa:** [`docs/README.md`](docs/README.md) · **Bibliografia com página:** [`bibliografia/`](bibliografia/) · **Onde estamos:** [`00_GUIAS_DO_TCC/1_onde_estamos_progresso.html`](00_GUIAS_DO_TCC/1_onde_estamos_progresso.html)

## Visao geral

Este repositorio acompanha meu Trabalho de Conclusao de Curso em Engenharia Mecanica na UNESP/FEG,
desenvolvido no PRH-ANP/MCT nº 34 sob orientacao do Prof. Dr. Daniel Julien Barros da Silva Sampaio.

O objetivo e estudar a assinatura temporal da **intermitencia severa (Severe Slugging)** e comparar
LSTM e XGBoost em um pipeline reprodutivel, com explicabilidade por SHAP e validacao que separa dados
reais e simulados.

> **Nota de rigor:** a versao atual do 3W nao possui o rotulo transiente `103` nas 700 instancias
> inspecionadas. Portanto, o pipeline executado ate aqui classifica janelas de instancias normais versus
> instancias de slugging. A medicao de onset e lead time real permanece uma etapa futura e nao e
> apresentada como resultado concluido.

## Resultados ja obtidos

| Achado | Resultado |
|---|---:|
| Periodo dominante do slugging | WELL-00014: cerca de **80 a 89 min** (corrigido em 30/11/2026; os 41 min da Fase 1 eram harmônica) |
| Instancias apos limpeza | **199** |
| Slugging real concentrado no WELL-00014 | aproximadamente **97%** |
| Look-back executado | **30 min** |
| Stride executado | **60 s** |
| Features do baseline | `P-MON-CKP`, `P-TPT`, `T-JUS-CKP` |
| Janelas de treino | **79.021** |
| Janelas de validacao | **2.918**, 100% reais |
| Janelas de teste | **2.873**, 100% reais |

### Assinatura fisica

![Comparacao entre operacao normal e severe slugging](results/eda/figuras/04_normal_vs_slugging.png)

A analise exploratoria mostrou que a **variabilidade e a amplitude das pressoes**, e nao apenas seus
niveis absolutos, sao os principais sinais de separacao. A analise espectral encontrou periodicidade
coerente com o fenomeno fisico.

![Espectro do sinal de slugging](results/reports/figs/ritmo_espectro_frequencia.png)

O relatorio exploratorio completo esta em
[`00_GUIAS_DO_TCC/2_discussoes_e_resultados.html`](00_GUIAS_DO_TCC/2_discussoes_e_resultados.html).

## Decisoes metodologicas

- Classes analisadas: `0` (operacao normal) e `3` (intermitencia severa).
- Poco de estudo: `WELL-00014`; `WELL-00001` funciona como controle.
- Split realizado por instancia. Janelas vizinhas nunca atravessam treino, validacao e teste.
- Validacao e teste usam somente dados reais; simulacoes OLGA entram apenas no treino.
- Arrays sao salvos sem escala. O scaler sera ajustado exclusivamente no treino na Fase 4.
- `P-PDG` e `ABER-CKP` nao entram como features cruas porque sua disponibilidade denuncia a classe.
- Acuracia isolada nao sera usada; as metricas centrais sao F1, precision, recall e PR-AUC.

Mais detalhes: [`docs/METODOLOGIA.md`](docs/METODOLOGIA.md).

## Pipeline

```mermaid
flowchart LR
    A[3W: classes 0 e 3] --> B[EDA e auditoria]
    B --> C[Limpeza por instancia]
    C --> D[Janelas de 30 min]
    D --> E[Split real no teste]
    E --> F[LSTM e XGBoost]
    F --> G[Avaliacao e SHAP]
```

## Estrutura

```text
.
|-- data/                 # dados locais ignorados pelo Git
|-- docs/                 # metodologia publica
|-- notebooks/            # exploracao e limpeza
|-- results/              # figuras, tabelas e relatorio HTML
|-- src/
|   |-- eda_utils.py
|   |-- gerar_eda.py
|   |-- gerar_relatorio.py
|   |-- limpeza.py
|   `-- janelamento.py
|-- requirements.txt
`-- README.md
```

## Reproducao

Requisitos: Git e Python 3.13.

```powershell
git clone https://github.com/CaioMoraes-enginer/severe-slugging-prognosis.git
cd severe-slugging-prognosis
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
git clone --depth 1 https://github.com/petrobras/3W.git data/raw/3W
python src/gerar_eda.py
python src/limpeza.py
python src/janelamento.py
```

Os dados brutos, intermediarios, arrays processados e modelos nao sao versionados devido ao tamanho.

## Estado do projeto

- [x] Fase 0: ambiente e reproducibilidade
- [x] Fase 1: EDA e caracterizacao
- [x] Fase 2: limpeza auditada
- [x] Fase 3: janelamento e split
- [ ] Fase 4: baselines LSTM, XGBoost e dummy
- [ ] Fase 5: otimizacao e ablacoes
- [ ] Fase 6: avaliacao e estudo de lead time
- [ ] Fase 7: explicabilidade com SHAP
- [ ] Fase 8: persona do poco propenso e discussao de generalizacao

## Limitacoes conhecidas

- Cerca de 97% do slugging real vem de um unico poco, limitando validade externa.
- O conjunto nao contem a transicao `103`; classificacao de janelas nao deve ser confundida com prova
  de prognostico de onset.
- Aproximadamente 87% das janelas de slugging disponiveis para treino sao simuladas.
- Disponibilidade de sensores e correlacionada com a classe, criando risco de vazamento de proveniencia.

Essas limitacoes fazem parte do desenho experimental e serao reportadas junto com os resultados.

## Dados, autoria e licenca

O codigo deste repositorio esta sob a [licenca MIT](LICENSE). Figuras e texto cientifico devem ser citados
com atribuicao ao autor. O dataset 3W pertence aos respectivos autores e deve ser obtido diretamente no
[repositorio oficial da Petrobras](https://github.com/petrobras/3W); ele nao e redistribuido aqui.

## Autor

**Caio Leandro de Moraes**

Engenharia Mecanica, UNESP/FEG

[LinkedIn](https://www.linkedin.com/in/caio-moraes-5687-/)
