# Prognóstico de Severe Slugging em Poços de Petróleo Offshore

Prognóstico (antecipação) de eventos de **Intermitência Severa (Severe Slugging)** em poços
de petróleo offshore a partir de dados de séries temporais do **3W dataset** da Petrobras.
O trabalho combina modelos **LSTM** e **XGBoost** com uma abordagem de *sliding window* para
transformar a detecção do fenômeno em prognóstico, e utiliza **SHAP** para explicabilidade.

## Escopo

- Dataset: [3W dataset](https://github.com/petrobras/3W) (Petrobras)
- Classes utilizadas: **0 (Operação Normal)** e **3 (Intermitência Severa)**
- Técnica: *sliding window* para prognóstico antecipado
- Modelos: LSTM e XGBoost
- Explicabilidade: SHAP

## Estrutura de pastas

```
tcc-slugging/
├── data/
│   ├── raw/         # Dados brutos (3W dataset clonado; não versionado)
│   ├── interim/     # Dados intermediários do pré-processamento (não versionado)
│   └── processed/   # Dados prontos para modelagem (não versionado)
├── notebooks/       # Notebooks Jupyter (EDA, experimentos)
├── src/             # Código-fonte reutilizável (scripts .py)
├── models/          # Modelos treinados (não versionado)
├── results/         # Figuras, métricas e resultados
└── docs/            # Documentação e material do TCC
```

## Setup

1. Criar/ativar o ambiente virtual (Windows / PowerShell):

   ```powershell
   cd tcc-slugging
   .\venv\Scripts\Activate.ps1
   ```

   > Se o PowerShell bloquear a ativação, rode uma vez:
   > `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

2. Instalar as dependências:

   ```powershell
   pip install -r requirements.txt
   ```

## Estado atual

**Fase 0 - Preparação concluída**
