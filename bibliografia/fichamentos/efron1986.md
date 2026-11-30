# efron1986

**Citação (ABNT):** EFRON, B.; TIBSHIRANI, R. Bootstrap methods for standard errors, confidence intervals, and other measures of statistical accuracy. **Statistical Science**, v. 1, n. 1, p. 54-75, 1986.

- **DOI:** 10.1214/ss/1177013815 (https://doi.org/10.1214/ss/1177013815)
- **Acesso:** Aberto (Project Euclid; versão escaneada do JSTOR); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/Efron_Tibshirani_1986_bootstrap_StatSci.pdf`
- **Etapa da metodologia:** Bootstrap: número de rodadas para erro-padrão e intervalo de confiança
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 56 (seção 2): algoritmo do bootstrap (sortear B amostras com reposição, recalcular a estatística, tirar o desvio-padrão); para o erro-padrão, B entre 50 e 200 é suficiente na maioria das situações.
- p. 72 (seção 9, Bootstrap sample sizes): para o erro-padrão há pouca melhora acima de B = 100; para intervalos de confiança, B = 1000 é um mínimo aproximado para os intervalos BC e BCa; B = 250 já dá um intervalo percentil útil. Intervalos de confiança exigem mais rodadas que o erro-padrão.
- p. 62 (fim da seção 4): intervalos de confiança pedem da ordem de B = 1000 rodadas, contra 50 ou 100 para o erro-padrão (segunda confirmação do número).
- p. 62 (seção 5, More complicated data sets): quando os dados vêm de duas amostras independentes (F e G), o bootstrap sorteia cada amostra separadamente, mantendo os tamanhos m e n. Base para sortear separadamente os arquivos de cada grupo (bootstrap estratificado).
- p. 63 (seção 5, Fig. 8): o passo crucial é gerar os conjuntos bootstrap pelas mesmas regras que geraram os dados originais.
- Uso no TCC: 1.000 rodadas do bootstrap dos arquivos do treino (decisão do Caio, 30/11), para o erro-padrão da regra de desempate e para o intervalo de confiança de 95% da diferença de F1.
