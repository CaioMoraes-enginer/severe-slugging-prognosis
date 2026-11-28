---
name: aprender-com-erros
description: Processo para APRENDER COM OS ERROS ao longo do TCC de Severe Slugging (Caio Moraes) — do código à metodologia. Use SEMPRE que um erro acontecer (bug, exceção, resultado estranho, decisão que deu errado, apontamento da banca) ou quando estiver prestes a repetir algo que já falhou. Ative ao mencionar: "deu erro", "não funcionou", "quebrou", "traceback", "por que falhou", "já tentamos isso", "não repete", "lição aprendida", ou antes de rodar experimentos/código novo. Trabalha junto do arquivo de memória de erros e complementa [tcc-slugging](../tcc-slugging/SKILL.md) (armadilhas técnicas) e [armadilhas_comuns](../tcc-slugging/references/armadilhas_comuns.md).
---

# Aprender com os erros — protocolo

Objetivo: transformar cada erro num **ativo** (uma regra que evita repeti-lo), em vez de só corrigir e seguir. Vale para erros de código, de dados, de metodologia e de escrita.

## Quando um erro acontece — os 5 passos

1. **Pare e nomeie o erro.** Descreva em uma frase o que deu errado (a mensagem exata, o comportamento inesperado, ou o apontamento recebido). Não parta pro conserto às cegas.
2. **Ache a causa-raiz (não o sintoma).** Pergunte "por quê?" até chegar na origem. Ex.: "o gráfico quebrou" → "argumento `labels` inválido" → "a API do matplotlib mudou na versão 3.11". A causa-raiz é a mudança de API, não o gráfico.
3. **Corrija e verifique.** Aplique a correção e **confirme** que funcionou (rode de novo, cheque a saída). Nunca declare resolvido sem verificar.
4. **Registre no arquivo de memória de erros.** Anote no `feedback-erros-a-evitar.md` (memória): o erro, a causa-raiz, a correção e a **regra de prevenção**. É isso que impede a repetição numa sessão nova.
5. **Generalize a regra.** Transforme o caso específico numa regra aplicável no futuro. Ex.: "sempre inspecionar o schema real dos dados antes de escrever código que depende de nomes de colunas".

## Categorias de erro a vigiar

- **Código/ambiente:** APIs que mudam de versão, dependências, caminhos, encoding. → *travar versões, verificar antes de usar.*
- **Dados:** assumir um schema/estrutura que não é o real, ignorar NaN/congelados, unidades erradas. → *inspecionar o dado antes de codar.*
- **Metodologia:** vazamento de dado, split errado, comparar resultados sem controlar variáveis (versão do dataset/bibliotecas). → *ver [armadilhas_comuns](../tcc-slugging/references/armadilhas_comuns.md) e [tcc-bibliografia](../tcc-bibliografia/SKILL.md).*
- **Interpretação:** apresentar um número sem checar sinal/unidade/ordem de grandeza (ex.: defasagem negativa). → *sanity-check antes de reportar.*
- **Processo:** refazer trabalho já feito, não anotar progresso, perder contexto entre sessões. → *usar a memória e o log de progresso.*

## Princípios

- **Errar é dado, repetir é desperdício.** O primeiro erro ensina; o segundo custa.
- **Causa-raiz > remendo.** Consertar o sintoma sem entender a origem convida o erro de volta.
- **Verificar sempre.** Um conserto não confirmado não é um conserto.
- **Escrever o erro é metade da solução.** Se não for registrado, será repetido.
- **Erro da banca vale ouro.** Todo apontamento vira uma regra e um trecho revisado.

## Como aplicar na prática
Quando detectar um erro, siga os 5 passos e **atualize o `feedback-erros-a-evitar.md`** com uma entrada nova. Antes de rodar código/experimento novo, **releia a lista de erros a evitar** — é uma checagem de 30 segundos que economiza horas.
