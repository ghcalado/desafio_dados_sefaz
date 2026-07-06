import pandas as pd

from src.painel import filtrar_pares, resumir_comparacao


def test_filtra_pares_por_mesma_regiao():
    indicadores = tabela_indicadores()

    pares = filtrar_pares(indicadores, 2024, "10", "Maceió", "Mesma região")

    assert set(pares["capital"]) == {"Maceió", "Recife"}


def test_resumo_comparacao_calcula_ranking_e_diferenca():
    indicadores = tabela_indicadores()
    pares = filtrar_pares(indicadores, 2024, "10", "Maceió", "Todas as capitais")

    resumo = resumir_comparacao(pares, "Maceió")

    assert resumo["ranking"] == 2
    assert resumo["total_pares"] == 3
    assert round(resumo["diferenca_pontos_percentuais"], 2) == 3.33


def tabela_indicadores() -> pd.DataFrame:
    return pd.DataFrame(
        [
            linha("Maceió", "Nordeste", "1 a 2 milhões", 0.90, 900.0),
            linha("Recife", "Nordeste", "1 a 2 milhões", 0.95, 950.0),
            linha("Curitiba", "Sul", "1 a 2 milhões", 0.75, 750.0),
        ]
    )


def linha(
    capital: str,
    regiao: str,
    porte: str,
    taxa_execucao: float,
    pago_per_capita: float,
) -> dict:
    return {
        "ano": 2024,
        "capital": capital,
        "uf": "AL",
        "regiao": regiao,
        "porte_populacional": porte,
        "codigo_funcao": "10",
        "taxa_execucao": taxa_execucao,
        "pago_per_capita": pago_per_capita,
    }
