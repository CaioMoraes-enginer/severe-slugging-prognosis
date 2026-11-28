# 3W Dataset — Referência Técnica

Base pública criada por Vargas (2019) e mantida pela Petrobras no GitHub (`petrobras/3W`). Cobre 8 tipos de anomalias em poços offshore por elevação natural, com dados reais, simulados e desenhados à mão.

## Estrutura de pastas

O repositório organiza os arquivos `.parquet` em pastas numeradas por tipo de evento:

```
3W/dataset/
├── 0/  # Operação Normal        ← USAR
├── 1/  # Aumento Abrupto de BSW
├── 2/  # Fechamento Espúrio de DHSV
├── 3/  # Intermitência Severa   ← USAR (Severe Slugging)
├── 4/  # Instabilidade no Fluxo
├── 5/  # Perda Rápida de Produtividade
├── 6/  # Restrição Rápida em CKP
├── 7/  # Incrustação em CKP
└── 8/  # Hidrato em Linha de Produção
```

**Este TCC utiliza apenas as pastas 0/ e 3/.** As demais são ignoradas.

## Origem das instâncias

Cada arquivo `.parquet` é uma **Série Temporal Multivariada (STM)** — 10 séries univariadas compartilhando o mesmo índice de tempo, amostradas a **1 Hz** (uma amostra por segundo).

Três origens (identificáveis pelo prefixo do nome do arquivo):

- **Reais** — capturados nos poços produtores da Petrobras, sem pré-processamento. Contêm dados faltantes (NaN) e valores congelados (sensor travado).
- **Simuladas** — geradas pelo simulador dinâmico monofásico OLGA (Schlumberger).
- **Desenhadas à mão** — construídas por especialistas via ferramenta gráfica, priorizando anomalias raras.

O uso de simuladas e desenhadas à mão reduz o desbalanceamento causado quando só há reais.

## Variáveis (colunas dos parquets)

| Variável | Descrição | Unidade | Relevância para slugging |
|----------|-----------|---------|--------------------------|
| `timestamp` | Carimbo de data/tempo | — | índice temporal |
| `P-PDG` | Pressão do fluido no Permanent Downhole Gauge | Pa | **ALTA** — sente oscilação de fundo |
| `P-TPT` | Pressão do fluido no Temperature/Pressure Transducer | Pa | **ALTA** — sente oscilação no leito marinho |
| `T-TPT` | Temperatura do fluido no TPT | °C | média |
| `P-MON-CKP` | Pressão a montante da choke de produção | Pa | **ALTA** — oscilação de superfície |
| `T-JUS-CKP` | Temperatura a jusante da choke de produção | °C | média |
| `P-JUS-CKGL` | Pressão a jusante da choke de gas lift | Pa | baixa (poço surgente não usa gas lift ativo) |
| `T-JUS-CKGL` | Temperatura a jusante da choke de gas lift | °C | baixa |
| `QGL` | Vazão de Gas Lift | m³/s | baixa (poço surgente) |
| `class` | Rótulo do estado da observação | — | rótulo-alvo |

Como poços surgentes operam por elevação natural, as variáveis de gas lift (`P-JUS-CKGL`, `T-JUS-CKGL`, `QGL`) tendem a ter menor relevância para o slugging — o que o SHAP deve confirmar.

## Rótulos da coluna `class`

Cada observação (linha) tem um rótulo que codifica o estado do poço:

- **0** — Operação Normal
- **101 a 108** — Período **Transiente** da anomalia (estado transitório entre normal e estável)
- **1 a 8** — Período **Estável** da anomalia

Para este TCC (foco em slugging), os rótulos relevantes são:

| Rótulo | Significado |
|--------|-------------|
| `0` | Normal |
| `103` | Transiente de Intermitência Severa |
| `3` | Estado estável de Intermitência Severa |

**Observação importante para janelamento:** o rótulo `103` é onde o modelo tem chance de aprender a **prever** o slugging. Se a janela cobre apenas 0's e sua predição é para o momento de aparecimento de `103`, isso é prognóstico verdadeiro.

## Posição física dos sensores

Do fundo do poço até a plataforma:

1. **P-PDG** — Permanent Downhole Gauge, no fundo do poço (próximo ao reservatório).
2. **P-TPT, T-TPT** — Temperature/Pressure Transducer, no leito marinho (na cabeça do poço submarina).
3. **P-MON-CKP, T-JUS-CKP** — Antes/depois da choke de produção, já na plataforma.
4. **P-JUS-CKGL, T-JUS-CKGL, QGL** — Linha de gas lift (não utilizado em elevação natural).

Essa disposição espacial importa: uma oscilação de slugging viaja da linha para os sensores e a defasagem entre P-TPT e P-MON-CKP pode ser usada como feature engineering.

## Quantitativo geral (versão utilizada por Vargas, 2019)

- Total: 1.978 instâncias
- Operação normal: 594
- Anomalias (todas as classes): 1.384
- Divisão por origem: 1.019 reais, 939 simuladas, 20 desenhadas à mão (aproximadamente)

**Atenção:** o dataset foi atualizado após o benchmark original de Vargas (2019). A versão atual do repositório tem quantitativos diferentes. **Sempre rode o inventário na versão baixada** antes de comparar com a literatura — o TCC do Prof. Daniel documentou essas diferenças.

## Janelas temporais estimadas por Vargas (2019)

Para confirmação especializada de que a anomalia ocorreu, profissionais da Petrobras usam janelas de referência:

| Anomalia | Janela típica |
|----------|---------------|
| 1 — Aumento Abrupto de BSW | 12 h |
| 2 — Fechamento Espúrio de DHSV | 5–20 min |
| **3 — Intermitência Severa** | **5 h** |
| 4 — Instabilidade no Fluxo | 15 min |
| 5 — Perda Rápida de Produtividade | 12 h |
| 6 — Restrição Rápida em CKP | 15 min |
| 7 — Incrustação em CKP | 72 h |
| 8 — Hidrato em Linha de Produção | 30 min – 5 h |

A janela de referência para slugging é **5 horas**. O tamanho do look-back da sliding window deve ser escolhido considerando este valor — usar 60 s de histórico para prever slugging é insuficiente; o fenômeno se manifesta em escala de horas.

## Dados faltantes, congelados e não rotulados

Instâncias reais têm três problemas conhecidos:

- **Faltantes (NaN):** sensor não reportou naquele instante.
- **Congelados:** sensor reportou o mesmo valor por muito tempo (defeito de leitura, não é dado real).
- **Não rotulados:** observações sem classe atribuída pelo especialista.

Estratégias possíveis (a decidir na Fase 2):

- Faltantes: interpolação linear/temporal ou remoção da janela.
- Congelados: detectar por desvio padrão zerado em janela móvel; remover ou marcar.
- Não rotulados: geralmente descartar (não são úteis para treino supervisionado).

## Como carregar (código de referência)

```python
import pandas as pd
from pathlib import Path

DATASET_ROOT = Path("data/raw/3W/dataset")

def carregar_instancia(classe: int, nome_arquivo: str) -> pd.DataFrame:
    """Carrega uma única instância do 3W."""
    caminho = DATASET_ROOT / str(classe) / nome_arquivo
    return pd.read_parquet(caminho)

def listar_instancias(classe: int) -> list[Path]:
    """Lista todos os parquets de uma classe."""
    return sorted((DATASET_ROOT / str(classe)).glob("*.parquet"))

# Uso
normais = listar_instancias(0)
sluggings = listar_instancias(3)
print(f"Normais: {len(normais)} | Slugging: {len(sluggings)}")
```

## Identificação do poço (para divisão treino/teste)

O nome do arquivo real geralmente contém o identificador do poço (ex: `WELL-00001_20170101120000.parquet`). Extraia este identificador **antes** de dividir treino/teste, para garantir que o mesmo poço nunca apareça nos dois lados. Ver `armadilhas_comuns.md` para o padrão correto.

## Repositório oficial

- URL: https://github.com/petrobras/3W
- Documentação técnica: pasta `docs/` do repositório
- Licença: verificar antes de publicar código derivado


## Relacionados

[severe_slugging](severe_slugging.md) · [modelos_ml](modelos_ml.md) · [metodologia_fases](metodologia_fases.md) · [armadilhas_comuns](armadilhas_comuns.md) · [metodos_slugging_literatura](metodos_slugging_literatura.md) · [MOC - Mapa do Conhecimento](../../../mapa-do-conhecimento.md)
