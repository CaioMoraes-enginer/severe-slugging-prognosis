# frenay2014

**Citação (ABNT):** FRÉNAY, B.; VERLEYSEN, M. Classification in the presence of label noise: a survey. **IEEE Transactions on Neural Networks and Learning Systems**, v. 25, n. 5, p. 845-869, 2014.

- **DOI:** 10.1109/TNNLS.2013.2292894 (https://doi.org/10.1109/TNNLS.2013.2292894)
- **Acesso:** IEEE (login UNESP); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/Frenay_Verleysen_2014_label_noise_survey_TNNLS.pdf`
- **Etapa da metodologia:** Camada B: ruído no rótulo (alvo errado por detecção duvidosa) e filtragem
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- ATENÇÃO: o artigo trata de CLASSIFICAÇÃO; na camada B o alvo é numérico (regressão). O uso é por analogia: um pico detectado errado gera um alvo errado, que é ruído no rótulo.
- p. 845: ruído no rótulo costuma prejudicar mais que ruído nas variáveis, porque há muitas variáveis e um só rótulo.
- p. 848: ruído que depende das variáveis e da classe (NNAR) é o caso mais geral e realista; no nosso caso, o erro de detecção depende do tipo de arquivo (ciclo irregular).
- p. 849 e 851 a 853: árvores de decisão e boosting são sensíveis a ruído no rótulo (o AdaBoost dá peso cada vez maior aos exemplos errados); métodos 'robustos' só bastam quando o ruído é pequeno. O XGBoost é boosting de árvores.
- p. 850 e 862 (resultado que preocupa): quando os dados de avaliação também têm rótulo errado, o erro estimado fica enviesado, e validação cruzada ou bootstrap podem escolher hiperparâmetros errados. Isso vale para a validação e o teste da camada B.
- p. 851: três caminhos: modelos robustos, filtragem antes do treino (tirar ou corrigir os suspeitos; barato, mas pode tirar dados demais) e modelos tolerantes.
- p. 854 e 855 (filtro por votação): usar vários classificadores e marcar como suspeito o exemplo em que eles discordam; o voto por consenso é conservador e tira poucos exemplos.
- p. 856: tirar os suspeitos costuma funcionar melhor que corrigi-los, mas limpar demais também piora; manter os errados pode prejudicar mais que tirar alguns certos. É preciso um meio-termo.
- p. 862 e 863: não se sabe qual tipo de ruído é o mais realista; a escolha do método é uma suposição sobre o que é ruído, e os filtros têm a vantagem de deixar ver o que foi tirado.
- Uso no TCC: base para decidir o que fazer com as janelas cujo próximo pico os dois detectores não confirmam (camada B, passo 1).
