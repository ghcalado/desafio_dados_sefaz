from pathlib import Path

import pandas as pd

from src.configuracao import ARQUIVO_INDICADORES, DIRETORIO_TABELAS


def carregar_indicadores(caminho: Path = ARQUIVO_INDICADORES) -> pd.DataFrame:
    if not caminho.exists():
        raise FileNotFoundError("Indicadores não encontrados. Rode o pipeline antes do painel.")
    return pd.read_parquet(caminho)


def carregar_tabela(nome_arquivo: str) -> pd.DataFrame:
    caminho = DIRETORIO_TABELAS / nome_arquivo
    if not caminho.exists():
        raise FileNotFoundError(f"Tabela não encontrada: {nome_arquivo}")
    return pd.read_csv(caminho)


def obter_linha_capital(
    indicadores: pd.DataFrame,
    ano: int,
    capital: str,
    codigo_funcao: str,
) -> pd.Series:
    dados = indicadores[
        (indicadores["ano"] == ano)
        & (indicadores["capital"] == capital)
        & (indicadores["codigo_funcao"] == codigo_funcao)
    ]
    if dados.empty:
        raise ValueError("Não há dados para a combinação selecionada.")
    return dados.iloc[0]


def filtrar_pares(
    indicadores: pd.DataFrame,
    ano: int,
    codigo_funcao: str,
    capital_referencia: str,
    criterio: str,
) -> pd.DataFrame:
    dados = indicadores[
        (indicadores["ano"] == ano) & (indicadores["codigo_funcao"] == codigo_funcao)
    ].copy()
    referencia = obter_linha_capital(indicadores, ano, capital_referencia, codigo_funcao)

    if criterio == "Mesma região":
        dados = dados[dados["regiao"] == referencia["regiao"]]
    elif criterio == "Mesmo porte populacional":
        dados = dados[dados["porte_populacional"] == referencia["porte_populacional"]]
    elif criterio == "Nordeste":
        dados = dados[(dados["regiao"] == "Nordeste") | (dados["capital"] == capital_referencia)]

    return dados.sort_values("taxa_execucao", ascending=False)


def resumir_comparacao(pares: pd.DataFrame, capital: str) -> dict:
    linha = pares[pares["capital"] == capital]
    if linha.empty:
        raise ValueError("A capital selecionada não pertence ao grupo de comparação.")

    linha = linha.iloc[0]
    media_taxa = pares["taxa_execucao"].mean()
    media_per_capita = pares["pago_per_capita"].mean()
    ranking = int(pares["taxa_execucao"].rank(ascending=False, method="min").loc[linha.name])

    return {
        "taxa_execucao": linha["taxa_execucao"],
        "media_taxa_execucao": media_taxa,
        "diferenca_pontos_percentuais": (linha["taxa_execucao"] - media_taxa) * 100,
        "pago_per_capita": linha["pago_per_capita"],
        "media_pago_per_capita": media_per_capita,
        "ranking": ranking,
        "total_pares": len(pares),
    }


def preparar_evolucao(
    indicadores: pd.DataFrame,
    capital: str,
    codigo_funcao: str,
    criterio: str,
) -> pd.DataFrame:
    linhas = []
    anos = sorted(indicadores[indicadores["ano"] <= 2024]["ano"].unique())

    for ano in anos:
        try:
            pares = filtrar_pares(indicadores, ano, codigo_funcao, capital, criterio)
            capital_ano = obter_linha_capital(indicadores, ano, capital, codigo_funcao)
        except ValueError:
            continue

        linhas.append(
            {
                "ano": ano,
                "capital": capital_ano["taxa_execucao"] * 100,
                "média dos pares": pares["taxa_execucao"].mean() * 100,
            }
        )

    return pd.DataFrame(linhas).set_index("ano")


def encontrar_outliers_execucao(indicadores: pd.DataFrame) -> pd.DataFrame:
    colunas = [
        "ano",
        "capital",
        "uf",
        "conta",
        "valor_empenhado",
        "valor_pago",
        "taxa_execucao",
    ]
    return (
        indicadores[indicadores["taxa_execucao"] > 1]
        .loc[:, colunas]
        .sort_values("taxa_execucao", ascending=False)
    )
