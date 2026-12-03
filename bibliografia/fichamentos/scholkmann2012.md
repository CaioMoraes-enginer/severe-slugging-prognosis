# scholkmann2012

**Citação (ABNT):** SCHOLKMANN, F.; BOSS, J.; WOLF, M. An efficient algorithm for automatic peak detection in noisy periodic and quasi-periodic signals. **Algorithms**, v. 5, n. 4, p. 588-603, 2012.

- **DOI:** 10.3390/a5040588 (https://doi.org/10.3390/a5040588)
- **Acesso:** Aberto (MDPI, CC BY 3.0); PDF obtido pelo Caio
- **PDF local:** `PRH bolsa/Bibliografias/Scholkmann_2012_AMPD_peak_detection_Algorithms.pdf`
- **Etapa da metodologia:** Camada B: detector de picos sem parâmetros (AMPD), conferência do detector principal
- **Status:** ✅ conferido (trecho lido e página anotada)

## O que sustenta no TCC

- p. 589: o problema dos detectores de picos gerais é que, quanto mais gerais, mais parâmetros livres (tamanho de janela, limiar) o usuário precisa escolher. É exatamente o caso do find_peaks (D1).
- p. 589 e 590 (seção 2): o AMPD tira a tendência linear, monta o escalograma de máximos locais em todas as escalas, escolhe a escala com mais máximos (lambda) e marca como pico o ponto que é máximo em todas as escalas até lambda. Não tem nenhum parâmetro livre.
- p. 590 (limite achado empiricamente): em sinais quase periódicos, a maior frequência da oscilação não deve passar de 4 vezes a menor. Explica a discordância nos simulados irregulares com 'corcova' entre os ciclos.
- p. 592 a 598: validado em sinais simulados com ruído (0 a 25 dB) e em 5 sinais reais; todos os picos acertados, mas a conferência foi VISUAL (sem medida numérica), o que é uma limitação do próprio artigo.
- p. 597 e 598 (resultado que deu errado): na série da duração do dia, um pico de pouca amplitude sobre uma oscilação lenta foi perdido; os autores sugerem filtro passa-alta antes.
- p. 599: vantagens (sem parâmetros, robusto a ruído) e trabalho futuro: comparar com outros detectores, o que é o que o TCC faz (D1 × D2).
- Uso no TCC: D2, o detector de conferência sem parâmetros, para validar os picos do D1 e marcar os arquivos de detecção duvidosa (camada B, passo 1).
