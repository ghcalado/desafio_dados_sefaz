# Relatório de análise

## Escopo

A análise compara despesas empenhadas e pagas das capitais brasileiras entre 2020 e 2025, usando os dados FINBRA/Siconfi fornecidos no desafio.

Para comparações históricas, o recorte principal é 2020 a 2024. O ano de 2025 aparece na base, mas está incompleto: apenas 11 capitais declararam dados no arquivo recebido.

## Qualidade dos dados

| Ano | Capitais |
| --- | ---: |
| 2020 | 26 |
| 2021 | 26 |
| 2022 | 26 |
| 2023 | 26 |
| 2024 | 26 |
| 2025 | 11 |

Não foram encontradas duplicidades na combinação de ano, capital, estágio da despesa e conta.

A soma das funções bate com o total de despesas empenhadas em todas as combinações de ano e capital avaliadas. A maior diferença encontrada foi residual, menor que R$ 0,01, compatível com arredondamento numérico.

Foram encontrados 114 valores negativos. Eles não foram removidos automaticamente porque podem representar ajustes, cancelamentos ou retificações contábeis. Mantive esses registros na base e deixei o ponto documentado.

## Maceió em 2024

Em Saúde, Maceió empenhou aproximadamente R$ 1,30 bilhão e pagou R$ 1,26 bilhão. A taxa de execução foi de 97,4%, acima da média das capitais, que ficou em 94,2%. Entre as 26 capitais, Maceió ficou na quinta posição por taxa de execução.

Esse resultado sugere boa conversão do orçamento comprometido em pagamento dentro do ano. Em termos per capita, porém, Maceió ficou em posição intermediária: R$ 1.314,67 pagos por habitante, décima terceira entre as capitais.

Em Educação, o cenário é diferente. Maceió empenhou cerca de R$ 804,0 milhões e pagou R$ 687,6 milhões, com taxa de execução de 85,5%. A média das capitais foi de 92,9%, e a média do Nordeste foi de 90,0%.

Esse é o principal ponto de atenção da análise: em 2024, Maceió aparece entre as menores taxas de execução em Educação, na vigésima quarta posição entre as capitais.

## Leitura comparativa

Comparar apenas valores absolutos distorce a leitura, porque capitais como São Paulo e Rio de Janeiro têm escala muito maior. Por isso, a análise usa também valor per capita, região e porte populacional.

No grupo de capitais com população entre 1 e 2 milhões de habitantes, Maceió ficou acima da média em Saúde, mas abaixo da média em Educação. Essa comparação é mais justa do que olhar apenas o ranking geral.

## Pontos de atenção

Algumas taxas de execução acima de 100% apareceram em 2023 e 2024. Isso pode indicar pagamentos associados a despesas empenhadas em exercícios anteriores, retificações ou particularidades de declaração. Esses casos não foram descartados, mas devem ser lidos como outliers contábeis.

As maiores diferenças absolutas entre empenhado e pago em 2024 aparecem principalmente em capitais grandes, como São Paulo e Rio de Janeiro. Por isso, para diagnóstico local, o percentual executado e o valor per capita são mais informativos do que o saldo bruto.

## Recomendações

Para Maceió, a Saúde mostra um nível de execução forte em 2024. A leitura recomendada é investigar se esse padrão se mantém nos anos anteriores e em quais subfunções a execução foi mais consistente.

Na Educação, a taxa de execução menor merece uma análise mais detalhada por subfunção, principalmente em Educação Infantil e Ensino Fundamental. A pergunta prática é se a diferença entre empenhado e pago vem de atraso operacional, restos a pagar, contratos plurianuais ou alguma concentração específica de despesa.

O ano de 2025 deve ser usado apenas como acompanhamento parcial, não como comparação conclusiva com anos completos.
