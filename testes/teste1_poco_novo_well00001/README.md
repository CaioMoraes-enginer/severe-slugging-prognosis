# Teste 1: slugging num poço novo, sem a pista do poço

**Data:** 30/11/2026 · **Script:** [`teste1.py`](teste1.py) · **Resultados:** [`resultados.csv`](resultados.csv), [`probabilidades.csv`](probabilidades.csv), [`figura_teste1.png`](figura_teste1.png)

## Pergunta

O modelo reconhece slugging num poço em que nunca viu slugging, quando o poço não pode servir de pista?

## Por que este teste

Na validação original, classe = poço (normal só do WELL-00001, slugging só do WELL-00014), e o XGBoost acertou 100% com 30 e com 12 features. Um teste assim não separa quem aprendeu o fenômeno de quem aprendeu a reconhecer o poço:

- reconhecer o sujeito, que é fácil, substitui reconhecer a doença, que é difícil (Saeb et al., 2017, p. 2);
- para prever em grupo novo, é preciso deixar o grupo inteiro de fora (Roberts et al., 2017, p. 916 e 919; Leinonen et al., 2024, p. 1).

## Desenho

| | O que entra |
|---|---|
| **Treino** | Todo o treino original **menos** o único arquivo de slugging do WELL-00001: WELL-00014 real, simulado e normais do WELL-00001. São 78.691 janelas (5.069 normais e 73.622 de slugging). |
| **Teste** | O arquivo de slugging do WELL-00001 (`WELL-00001_20170320120025`, 330 janelas) mais os 13 arquivos normais do WELL-00001 da validação (1.347 janelas). **Um poço só, as duas classes.** |
| **Modelo** | XGBoost com os padrões de Probst et al. (2019, p. 15) e `scale_pos_weight` = 0,0688, em duas versões (30 e 12 features), e o dummy como piso. |
| **Fora** | O teste oficial (`features_test.parquet`) não foi tocado. |

Garantias no código: nenhum arquivo do teste está no treino, e o teste tem um poço só.

## Resultado

| | Dummy | XGBoost 30 | XGBoost 12 (oscilação) |
|---|---|---|---|
| F1 slugging | 0,329 | 0,599 | **0,942** |
| F1 macro | 0,164 | 0,767 | **0,965** |
| PR-AUC (piso = 0,197) | 0,197 | 0,933 | **0,977** |
| ROC-AUC | 0,500 | 0,944 | **0,990** |
| Precisão | 0,197 | 1,000 | 1,000 |
| Recall | 1,000 | 0,427 | **0,891** |
| Falsos alarmes (FP) | 1.347 | **0** | **0** |
| Slugging perdido (FN, de 330) | 0 | 189 | 36 |

Onde estão os erros no arquivo de slugging (330 janelas de 30 min com passo de 1 min, cobrindo cerca de 6 h):

| | Janelas perdidas | Em que trecho | Probabilidade média por terço do arquivo |
|---|---|---|---|
| 30 features | 189 | espalhadas pelo arquivo inteiro (do minuto 0 ao 315) | 0,05 · 0,52 · 0,53 |
| 12 features | 36 | **só nos primeiros 40 min** | 0,65 · 0,99 · 0,98 |

![figura](figura_teste1.png)

## Discussão (para o texto)

1. **O teste diferenciou os modelos**, o que a validação original não conseguia (lá, 1,000 contra 1,000).
2. **O modelo de 30 features perde mais da metade do slugging no poço novo** (recall 0,43). As features de nível aprenderam como é o slugging "do WELL-00014": num poço em outro nível de temperatura e pressão, o modelo hesita. É o atalho medido na Parte 5, agora com efeito no desempenho: uma regra que vai bem no teste de sempre e falha em condição nova (Geirhos et al., 2020, p. 665 e 667).
3. **O modelo só com oscilação generaliza**: recall 0,89, nenhum falso alarme e ROC-AUC 0,99. Isso reforça que o slugging é um fenômeno de oscilação da pressão, e não de nível.
4. **Os erros do modelo de 12 ficam no começo do arquivo (primeiros 40 min).** Hipótese a verificar: o começo do arquivo pode ser o início do evento, com oscilação ainda em formação. Como o rótulo da classe 3 vale para o arquivo inteiro, essas janelas podem ser slugging "fraco" ou ainda não estabelecido. Para conferir, é preciso olhar o sinal da P-TPT desse trecho.
5. **Nenhum falso alarme nos dois modelos.** O normal do WELL-00001 é bem reconhecido, coerente com Marins et al. (2021, p. 7), para quem o falso alarme é o erro que mais tira a confiança do operador.

## Limitações

- **Estudo de caso, não estatística.** O slugging do teste é um único arquivo, com cerca de 12 janelas independentes (Roberts et al., 2017, p. 926). O resultado mostra uma direção, não uma taxa confiável.
- **A pista do poço saiu, mas a do tempo não.** As janelas normais e a de slugging do WELL-00001 são de datas diferentes.
- **Limiar fixo de 0,5.** Com outro limiar, o recall do modelo de 30 subiria, mas a separação (ROC-AUC de 0,944 contra 0,990) continua favorável ao de 12 (Johnson e Khoshgoftaar, 2019, p. 32: o limiar não muda a separação).
