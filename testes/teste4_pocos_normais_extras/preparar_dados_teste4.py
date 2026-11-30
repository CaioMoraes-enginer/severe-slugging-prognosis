# =============================================================================
# preparar_dados_teste4.py — Teste 4, etapa 1: preparar os 8 poços normais extras
# -----------------------------------------------------------------------------
# Fase 4 do TCC (Prognóstico de Severe Slugging, UNESP/FEG, PRH-ANP 34).
#
# Na Fase 2, o escopo foi restrito ao WELL-00014 (foco) e ao WELL-00001
# (controle) mais os simulados. Os arquivos normais (classe 0) dos outros 8 poços
# reais do 3W ficaram de fora. Este script os traz de volta SÓ para o teste 4,
# aplicando EXATAMENTE o mesmo tratamento do pipeline oficial:
#   1. limpeza da Fase 2   -> src/limpeza.py (limpar_instancia)
#   2. janelamento da Fase 3 -> src/janelamento.py (starts_validos: 30 min, passo 60 s, sem NaN)
#   3. 30 features da Fase 4 -> src/features_janela.py (estatisticas_do_lote)
#
# Os dados do pipeline oficial NÃO são alterados: tudo vai para pastas próprias.
# Saídas:
#   data/interim/teste4_limpo/0/*.parquet                 (arquivos limpos)
#   data/processed/teste4_normais_extras_features.parquet (30 features por janela)
#   (nesta pasta) sumario_limpeza_teste4.csv, contagem_por_poco.csv
# =============================================================================


# -----------------------------------------------------------------------------
# BLOCO 1 — Bibliotecas e módulos do próprio projeto
# -----------------------------------------------------------------------------
import sys  # sys: deixa o Python enxergar a pasta src/
from pathlib import Path  # Path: caminhos de pasta
import numpy as np  # NumPy: arrays (as janelas)
import pandas as pd  # pandas: tabelas

PASTA = Path(__file__).resolve().parent  # pasta deste teste
RAIZ = PASTA.parents[1]  # raiz do repositório
sys.path.insert(0, str(RAIZ / "src"))  # coloca src/ no caminho de importação
import eda_utils as eu  # funções de leitura do 3W (lista de arquivos, nome -> poço)
import limpeza  # limpeza da Fase 2 (mesmas regras do pipeline oficial)
import janelamento  # janelamento da Fase 3 (mesmos parâmetros: 1.800 s, passo 60 s, 3 sensores)
from features_janela import estatisticas_do_lote, nomes_das_colunas  # as 30 features da Fase 4


# -----------------------------------------------------------------------------
# BLOCO 2 — Desviar a saída da limpeza para uma pasta só deste teste
# -----------------------------------------------------------------------------
limpeza.OUT_DIR = RAIZ / "data" / "interim" / "teste4_limpo"  # NÃO escreve na pasta oficial data/interim/limpo
SAIDA_FEAT = RAIZ / "data" / "processed" / "teste4_normais_extras_features.parquet"  # tabela final deste teste
POCOS_JA_USADOS = {"WELL-00001", "WELL-00014"}  # os do pipeline oficial (ficam de fora aqui)


# -----------------------------------------------------------------------------
# BLOCO 3 — Listar os arquivos normais dos outros poços reais
# -----------------------------------------------------------------------------
arquivos = [f for f in eu.list_instances(0)  # todos os arquivos da classe 0 (normal)
            if eu.parse_filename(f.name)[0] == "REAL"  # só reais
            and eu.parse_filename(f.name)[1] not in POCOS_JA_USADOS]  # só os poços que ficaram de fora
print(f"arquivos normais dos poços extras: {len(arquivos)}")  # quantos


# -----------------------------------------------------------------------------
# BLOCO 4 — Limpar, janelar e extrair features, arquivo por arquivo
# -----------------------------------------------------------------------------
L = janelamento.LOOK_BACK  # tamanho da janela (1.800 amostras = 30 min)
SENSORES = janelamento.FEATURES  # ["P-MON-CKP", "P-TPT", "T-JUS-CKP"]
colunas = nomes_das_colunas(SENSORES)  # os 30 nomes de coluna, na mesma ordem do pipeline oficial
registros, tabelas = [], []  # sumário da limpeza e tabelas de features
for i, f in enumerate(arquivos, start=1):  # percorre os arquivos
    reg = limpeza.limpar_instancia(f)  # limpeza da Fase 2 (grava o parquet limpo na pasta do teste 4)
    registros.append(reg)  # guarda o sumário deste arquivo
    limpo = pd.read_parquet(limpeza.OUT_DIR / "0" / f.name)  # lê o arquivo limpo
    if not all(s in limpo.columns for s in SENSORES):  # se faltar algum dos 3 sensores
        continue  # não dá janela
    inicios = janelamento.starts_validos(limpo)  # inícios de janela sem NaN, passo de 60 s (Fase 3)
    if len(inicios) == 0:  # sem nenhuma janela válida
        continue  # passa para o próximo arquivo
    arr = limpo[SENSORES].to_numpy(dtype=np.float32)  # sinais em float32, como no pipeline oficial
    X = np.stack([arr[s:s + L] for s in inicios])  # monta as janelas deste arquivo (n_janelas, 1800, 3)
    F = estatisticas_do_lote(X)  # as 30 features (calculadas em float64 dentro da função)
    tab = pd.DataFrame(F.astype(np.float32), columns=colunas)  # tabela de features
    tab["y"] = 0  # todos normais
    tab["arquivo"] = f.name  # de qual arquivo veio a janela
    tab["poco"] = reg["poco"]  # de qual poço
    tab["origem"] = "REAL"  # origem
    tab["classe"] = 0  # classe do 3W
    tab["start_idx"] = inicios  # onde a janela começa no arquivo
    tabelas.append(tab)  # guarda
    if i % 50 == 0:  # de 50 em 50 arquivos
        print(f"  {i}/{len(arquivos)} arquivos", flush=True)  # andamento


# -----------------------------------------------------------------------------
# BLOCO 5 — Salvar e contar
# -----------------------------------------------------------------------------
sumario = pd.DataFrame(registros)  # sumário da limpeza
sumario.to_csv(PASTA / "sumario_limpeza_teste4.csv", index=False)  # salva
feats = pd.concat(tabelas, ignore_index=True)  # todas as janelas
SAIDA_FEAT.parent.mkdir(parents=True, exist_ok=True)  # garante a pasta
feats.to_parquet(SAIDA_FEAT)  # salva a tabela de features
contagem = (sumario.groupby("poco").size().rename("arquivos_no_3w").to_frame()  # arquivos por poço no 3W
            .join(feats.groupby("poco")["arquivo"].nunique().rename("arquivos_com_janela"))  # quantos deram janela
            .join(feats.groupby("poco").size().rename("janelas"))  # quantas janelas
            .fillna(0).astype(int))  # zeros onde não houve janela
contagem.to_csv(PASTA / "contagem_por_poco.csv")  # salva
print(contagem.to_string())  # mostra
print(f"total: {len(feats)} janelas de {feats['poco'].nunique()} poços -> {SAIDA_FEAT}")  # resumo
