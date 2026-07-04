# Prognóstico de Severe Slugging em Poços de Petróleo Offshore

> **Prognóstico** (antecipação) de **Severe Slugging** (intermitência severa) em poços de petróleo
> offshore por elevação natural, via aprendizado de máquina, usando **LSTM** e **XGBoost** sobre o
> **3W dataset** da Petrobras, com **SHAP** para explicabilidade.

Trabalho de Conclusão de Curso (TCC) de **Caio Leandro de Moraes** — Graduação em Engenharia Mecânica,
UNESP/FEG Guaratinguetá · Programa **PRH-ANP/MCT nº 34** · Orientador: Prof. Dr. Daniel Julien Barros da
Silva Sampaio.

**Título do trabalho:** *Prognóstico de Anomalias em Poços de Petróleo: Uma Abordagem Comparativa entre
Deep Learning e Gradient Boosting.*

---

## Sumário

- [Motivação](#motivação)
- [O diferencial deste trabalho](#o-diferencial-deste-trabalho)
- [O problema em uma imagem](#o-problema-em-uma-imagem)
- [Base de dados (3W)](#base-de-dados-3w)
- [Metodologia — as 8 fases](#metodologia--as-8-fases)
- [Modelos](#modelos)
- [Avaliação](#avaliação)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Setup](#setup)
- [Reprodutibilidade](#reprodutibilidade)
- [Estado atual](#estado-atual)
- [Referências](#referências)
- [Licença e dados](#licença-e-dados)
- [Agradecimentos](#agradecimentos)

---

## Motivação

O Severe Slugging é uma instabilidade hidráulica do escoamento multifásico que alterna longos períodos
de produção de líquido com ejeções violentas de gás/líquido em alta pressão. Ele danifica equipamentos
de topside, prejudica a separação de fases, reduz a produção média e representa risco de segurança. A
Petrobras o classifica como uma anomalia de alto impacto no 3W dataset (Vargas, 2019).

Detectar o slugging *depois* que ele começa é reativo — nesse momento ele já está causando dano. Este
projeto busca **prever** o evento alguns minutos antes, dando ao operador **tempo de antecedência**
(*lead time*) suficiente para agir (ex.: ajuste da choke ou gas lift auxiliar).

## O diferencial deste trabalho

A maior parte da literatura do 3W (Vargas, 2019; Fernandes Junior, 2022) trata cada anomalia como uma
**foto estática** — classificando o estado atual. Este projeto aplica uma **janela deslizante**
(*sliding window*) para transformar detecção em **prognóstico**: dado o histórico recente dos sensores
`[t-L, t]`, prevê-se se haverá slugging em um intervalo futuro `[t, t+H]` com `H > 0`, medindo-se o
*lead time* alcançado.

## O problema em uma imagem

```
        janela passada (look-back L)        horizonte futuro (H)
   |---------------------------------|-----------------------|
  t-L                                t                      t+H
   \_________ entrada do modelo _____/   \___ rótulo: slugging? ___/
```

O rótulo da janela `[t-L, t]` é: *"haverá Severe Slugging em `[t, t+H]`?"* — alvo binário. Isso é
prognóstico (`H > 0`), não detecção (`H = 0`).

## Base de dados (3W)

- Fonte: [petrobras/3W](https://github.com/petrobras/3W) — base pública de eventos indesejáveis em poços.
- Clonada em `data/raw/3W/` (não versionada aqui — ver `.gitignore`).
- Cada instância é uma **série temporal multivariada** amostrada a **1 Hz**, com sensores de
  pressão/temperatura/vazão (`P-PDG`, `P-TPT`, `T-TPT`, `P-MON-CKP`, `T-JUS-CKP`, `P-JUS-CKGL`, `QGL`).
- **Escopo deste TCC:** apenas a classe **0 (Operação Normal)** e a classe **3 (Intermitência Severa)**.

| Pasta da classe | Significado | Usada aqui |
|:---:|---|:---:|
| `0/` | Operação Normal | ✅ |
| `3/` | Intermitência Severa (Severe Slugging) | ✅ |
| `1,2,4–8/` | Outras anomalias | ❌ |

> **Observação metodológica:** na versão atual do 3W, os arquivos da classe 3 vêm rotulados apenas como
> estado estável (`3`), sem o transiente `103`. Ou seja, não há a transição normal→slugging dentro do
> mesmo arquivo, e o prognóstico é formulado **entre instâncias** (normais × slugging). Ver
> [`docs/METODOLOGIA.md`](docs/METODOLOGIA.md) para a tabela completa de variáveis e a semântica dos rótulos.

## Metodologia — as 8 fases

| Fase | Foco | Entregável principal |
|:---:|---|---|
| **0** | Preparação do ambiente | Projeto reprodutível + dataset baixado |
| **1** | Análise Exploratória (EDA) / Caracterização | Gráficos, inventário de qualidade, contagens |
| **2** | Limpeza | Tratamento de NaN/congelados, normalização por poço |
| **3** | Janelamento temporal (*sliding window*) | Arrays `X/y` de treino/teste divididos **por poço** |
| **4** | Modelos baseline | Primeiro F1 para LSTM e XGBoost |
| **5** | Otimização de hiperparâmetros | Melhores configs via Optuna + `GroupKFold` |
| **6** | Avaliação e generalização | Métricas + análise de **lead time** em poços inéditos |
| **7** | Explicabilidade (SHAP) | Checagem de coerência físico-operacional |

Detalhes em [`docs/METODOLOGIA.md`](docs/METODOLOGIA.md).

## Modelos

- **LSTM** (Rede Neural Recorrente) — captura dependências temporais de longo prazo diretamente da
  janela bruta `(look_back, n_features)`.
- **XGBoost** (Gradient Boosting) — opera sobre *features* estatísticas que resumem cada janela
  (média, desvio, mín, máx, inclinação etc.).

A pergunta científica: *para o prognóstico de slugging, a memória de longo prazo do LSTM compensa seu
custo computacional frente a um XGBoost tabular bem construído?*

## Avaliação

Problema binário **desbalanceado**, portanto **acurácia isolada nunca é reportada**. O conjunto
obrigatório é:

- **Precisão, Recall, F1** (macro e por classe) + **matriz de confusão**
- **Curva Precision-Recall** (preferida ao ROC em desbalanceamento)
- **Lead time** — para cada verdadeiro positivo, quantos segundos antes o alarme disparou (mediana, IQR, boxplot)
- **Generalização** — medida em poços nunca vistos no treino/validação (`GroupKFold`)

## Estrutura do projeto

```
algoritmo/
├── data/
│   ├── raw/         # 3W dataset (clonado; fora do versionamento)
│   ├── interim/     # dados intermediários da limpeza (fora do versionamento)
│   └── processed/   # arrays X/y prontos para modelagem (fora do versionamento)
├── notebooks/       # 01_exploracao → 05_xgboost
├── src/             # módulos Python reutilizáveis
├── models/          # modelos treinados + scaler.pkl (fora do versionamento)
├── results/         # métricas, figuras, relatórios, cronograma, saídas SHAP
├── docs/            # metodologia e material de referência
├── requirements.txt # dependências travadas
└── README.md
```

> **Nota:** dados (raw/interim/processed) e modelos treinados **não** são versionados (são grandes e
> reproduzíveis). O 3W em `data/raw/3W/` é obtido clonando o repositório oficial da Petrobras — ver setup.

## Setup

**Requisitos:** Python 3.13, Git.

```powershell
# 1. Clonar este repositório
git clone <url-do-repo>
cd algoritmo

# 2. Criar e ativar o ambiente virtual (Windows / PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
#   Se o PowerShell bloquear a ativação, rode uma vez:
#   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Baixar o 3W dataset em data/raw/ (shallow clone é suficiente)
git clone --depth 1 https://github.com/petrobras/3W.git data/raw/3W
```

No Linux/macOS, ative com `source venv/bin/activate` no lugar do comando do PowerShell.

## Reprodutibilidade

- Dependências **travadas** em `requirements.txt` (atualizações do scikit-learn mudam resultados).
- Todos os geradores aleatórios são **semeados** (`random`, `numpy`, `tensorflow` e `random_state` no XGBoost).
- A divisão treino/teste é feita **por poço** (*leave-some-wells-out*) para evitar vazamento de dados.
- Cada experimento é registrado com sua configuração em `results/`.

## Estado atual

**Fase 0 — Preparação: concluída.** Estrutura reprodutível do projeto, ambiente travado e 3W dataset
clonado localmente.

**Fase 1 — EDA / Caracterização: em andamento.** Inventário das classes 0 e 3, resumo de qualidade e
gráficos exploratórios gerados (`src/eda_utils.py`, `src/gerar_eda.py`). Relatório aprofundado de
**caracterização de amostra** em [`results/reports/relatorio_caracterizacao.html`](results/reports/relatorio_caracterizacao.html)
(estatística descritiva, análise espectral/FFT, propagação entre sensores, real × simulado, seleção de
variáveis). Painel de acompanhamento em [`results/cronograma.html`](results/cronograma.html). Falta a
análise crítica no `notebooks/01_exploracao.ipynb` e a decisão do desenho do prognóstico.

## Referências

Fontes principais (entradas ABNT completas no texto do TCC):

- **Vargas et al. (2019)** — *A realistic and public dataset with rare undesirable real events in oil wells.* J. Petroleum Science and Engineering, v. 181.
- **Tariq et al. (2021)** — *A systematic review of data science and ML applications to the oil and gas industry.*
- **Fernandes Junior (2022)** — classificação retroativa no 3W.
- **Theyab (2018)** — mecanismos e mitigação do slugging.
- **Chen & Guestrin (2016)** — XGBoost. · **Goodfellow, Bengio & Courville (2016)** — Deep Learning. · **Lundberg & Lee (2017)** — SHAP.

## Licença e dados

- **Código:** para uso acadêmico no âmbito de um TCC. Uma licença open-source formal poderá ser
  adicionada após a defesa.
- **3W dataset:** © Petrobras, distribuído sob licença própria em
  [petrobras/3W](https://github.com/petrobras/3W). **Não** é redistribuído neste repositório; deve ser
  obtido na fonte oficial.

## Agradecimentos

Desenvolvido com apoio do programa de bolsas **PRH-ANP/MCT nº 34**, na UNESP.
