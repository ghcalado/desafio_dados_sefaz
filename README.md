# Análise das despesas das capitais brasileiras

Projeto desenvolvido para o desafio de estágio em Análise de Dados da Sefaz Maceió.

O objetivo é comparar as despesas das capitais brasileiras por função orçamentária, com foco na diferença entre o valor empenhado e o valor efetivamente pago. A métrica central usada na análise é a taxa de execução financeira:

```text
taxa de execução = despesas pagas / despesas empenhadas
```

## Principais decisões

- Os arquivos originais em `dados_compactos/` foram mantidos como fonte bruta.
- A extração dos `.zip` é feita por código, sem descompactação manual.
- A leitura trata o formato do Siconfi: `latin-1`, separador `;`, decimal `,` e três linhas iniciais de metadados.
- A base consolidada é salva em Parquet, por ser um formato colunar, comprimido e mais rápido para reabrir em análises futuras.
- As contas foram classificadas em `função`, `subfunção`, `demais subfunções` e `conta agregada` para evitar dupla contagem.
- O ano de 2025 foi mantido na base, mas não foi usado como referência histórica porque contém apenas 11 capitais.
- O IPCA anual foi usado como enriquecimento auxiliar para permitir comparação em valores reais com base em 2024. A fonte é a API SIDRA/IBGE, tabela 1737, variável 63.

## Estrutura

```text
dados_compactos/      arquivos originais do desafio
dados_auxiliares/     IPCA anual usado no enriquecimento
dados_extraidos/      CSVs extraídos por código
dados_processados/    bases em Parquet
saidas/tabelas/       tabelas de validação e indicadores
saidas/graficos/      gráficos da análise
src/                  pipeline de extração, tratamento, validação e indicadores
tests/                testes das regras principais
```

## Como rodar

```bash
make instalar
make pipeline
make testes
make painel
```

Se preferir rodar sem `make`:

```bash
python3.11 -m venv .venv_dados
.venv_dados/bin/python -m pip install --upgrade pip
.venv_dados/bin/pip install -r requirements.txt
.venv_dados/bin/python -m src.executar_pipeline
.venv_dados/bin/python -m pytest
.venv_dados/bin/python -m streamlit run painel_streamlit.py
```

## Saídas geradas

- `dados_processados/finbra_consolidado.parquet`: base consolidada e enriquecida.
- `dados_processados/indicadores_funcao.parquet`: indicadores por ano, capital e função.
- `saidas/tabelas/capitais_por_ano.csv`: checagem de completude por ano.
- `saidas/tabelas/total_vs_funcoes_empenhado.csv`: comparação entre total declarado e soma das funções.
- `saidas/tabelas/ranking_execucao_saude_2024.csv`: ranking de execução em Saúde.
- `saidas/tabelas/ranking_execucao_educacao_2024.csv`: ranking de execução em Educação.
- `saidas/graficos/maceio_taxa_execucao_saude_educacao.png`: evolução de Maceió em Saúde e Educação.

## Painel interativo

O arquivo `painel_streamlit.py` abre um painel para explorar capital, função e ano. Ele prioriza comparação com pares justos: mesma região, mesmo porte populacional, Nordeste ou todas as capitais.

O painel também mostra alertas de qualidade, como 2025 incompleto, valores negativos e taxas de execução acima de 100%.

## Achados rápidos

- A base consolidada ficou com 50.334 linhas.
- De 2020 a 2024, todos os anos têm 26 capitais. Em 2025 há apenas 11, então o ano foi tratado como parcial.
- Não foram encontradas duplicidades pela chave `ano`, `capital`, `estágio da despesa` e `conta`.
- A soma das funções bate com o total de despesas empenhadas, com diferença máxima residual menor que R$ 0,01.
- Foram encontrados 114 valores negativos. Eles foram preservados, pois podem representar ajustes contábeis, mas ficaram documentados como ponto de atenção.
- Em 2024, Maceió teve execução alta em Saúde: 97,4%, quinta maior entre as capitais.
- Em Educação, Maceió ficou abaixo do padrão nacional em 2024: 85,5%, vigésima quarta entre as 26 capitais.

O relatório com interpretação dos resultados está em `relatorio_analise.md`.
