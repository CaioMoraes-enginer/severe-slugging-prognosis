# Teste 3: o modelo consegue adivinhar a origem da janela?

**Data:** 30/11/2026 · **Script:** [`teste3.py`](teste3.py) · **Resultados:** [`resultados.csv`](resultados.csv) (por parte), [`importancia_30features.csv`](importancia_30features.csv), [`figura_teste3.png`](figura_teste3.png)

## Pergunta

As features carregam a "assinatura" da origem dos dados (real ou simulado)? Se um classificador acerta a origem muito acima do chute, as fontes têm diferenças sistemáticas que o modelo de slugging pode usar como atalho. A proposta é de Leinonen et al. (2024, p. 11 e 14), que recomendam checar esses efeitos de fonte como prática padrão (p. 16).

## Desenho

| | |
|---|---|
| **Dados** | Só janelas de **slugging**, do treino e da validação originais. São 75.523 janelas: 66.684 simuladas, de 74 arquivos, e 8.839 reais, de 28 arquivos (27 do WELL-00014 e 1 do WELL-00001). O teste oficial não foi tocado. |
| **Alvo** | A origem: 1 = simulado, 0 = real. A classe é a mesma em todas as janelas, então a única diferença é a origem. |
| **Validação** | 5 partes, com cada arquivo inteiro numa parte só e a proporção de real e simulado mantida em cada parte (Marins et al., 2021, p. 6; Kapoor e Narayanan, 2023, L3.2). |
| **Modelo** | O mesmo XGBoost dos outros testes (Probst et al., 2019, p. 15), em duas versões (30 e 12 features). |
| **Piso** | Chutar sempre a origem mais comum: 0,883 de acurácia, ou 0,5 de acurácia balanceada (Leinonen et al., 2024, p. 14). |

## Resultado (média ± desvio das 5 partes)

| | ROC-AUC | Acurácia | Piso | Acurácia balanceada (0,5 = chute) |
|---|---|---|---|---|
| 30 features | 0,996 ± 0,010 | 0,993 | 0,883 | 0,978 ± 0,045 |
| 12 features (oscilação) | 0,998 ± 0,002 | 0,984 | 0,883 | 0,972 ± 0,021 |

**O que o modelo de 30 usa para reconhecer a origem:** cerca de 85% do ganho vem do **nível da temperatura (T-JUS-CKP)**: média 0,186, máximo 0,152, mediana 0,151, Q3 0,146, Q1 0,129 e mínimo 0,082.

**O que denuncia a origem só na oscilação.** É a AUC de cada feature sozinha, real contra simulado:

| Feature | AUC sozinha | Mediana real | Mediana simulada |
|---|---|---|---|
| desvio da P-MON-CKP | 0,936 | 334 kPa | 23 kPa |
| amplitude da P-MON-CKP | 0,903 | 1.279 kPa | 92 kPa |
| assimetria da T-JUS-CKP | 0,720 | −0,57 | 0,12 |
| desvio da P-TPT | 0,678 | 401 kPa | 665 kPa |

![figura](figura_teste3.png)

## Discussão (para o texto)

1. **Real e simulado são quase perfeitamente distinguíveis**, com qualquer conjunto de features (acurácia balanceada de 0,97 a 0,98, contra 0,5 do chute). Existe um forte efeito de fonte, no sentido de Leinonen et al. (2024, p. 14 e 16).
2. **Com 30 features, a origem é reconhecida pelo nível da temperatura.** É o mesmo atalho do teste 1 e da Parte 5: o simulado de slugging fica em torno de 82 °C.
3. **Mesmo sem o nível, a oscilação denuncia a origem, e isso é física, não ruído.** No simulado, a pressão a montante do choke (P-MON-CKP) quase não oscila (desvio de 23 kPa, contra 334 kPa no real), e a P-TPT oscila mais que no real (665 contra 401 kPa). O OLGA concentra a oscilação em pontos diferentes do poço real. Isso é coerente com Marins et al. (2021, p. 8): os simulados não reproduzem bem os casos reais.
4. **Consequência para o modelo de slugging.** O treino é 84% simulado, então boa parte do que o modelo aprende como "slugging" tem a cara do OLGA. Mesmo assim, o teste 1 mostrou que o modelo de 12 reconhece o slugging real de um poço novo (recall 0,89). O simulado ajuda ou atrapalha? Essa é a pergunta do **teste 2**.

## Limitações

- O "real" aqui é quase todo o WELL-00014 (27 de 28 arquivos). Então "real × simulado" também é "WELL-00014 × OLGA".
- Uma das partes ficou com muito poucos arquivos reais, e isso aparece no desvio maior da acurácia balanceada do modelo de 30 (± 0,045).
