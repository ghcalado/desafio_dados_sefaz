import pandas as pd

from src.configuracao import ESTAGIO_EMPENHADO, ESTAGIO_LIQUIDADO, ESTAGIO_PAGO
from src.gerar_indicadores import calcular_indicadores_funcao


def test_calcula_taxa_de_execucao_por_funcao():
    base = pd.DataFrame(
        [
            linha(ESTAGIO_EMPENHADO, 100.0),
            linha(ESTAGIO_LIQUIDADO, 90.0),
            linha(ESTAGIO_PAGO, 75.0),
        ]
    )

    indicadores = calcular_indicadores_funcao(base)

    assert len(indicadores) == 1
    assert indicadores["valor_empenhado"].iloc[0] == 100.0
    assert indicadores["valor_pago"].iloc[0] == 75.0
    assert indicadores["taxa_execucao"].iloc[0] == 0.75
    assert indicadores["pago_per_capita"].iloc[0] == 0.075


def linha(estagio: str, valor: float) -> dict:
    return {
        "ano": 2024,
        "codigo_ibge": 2704302,
        "capital": "Maceió",
        "uf": "AL",
        "regiao": "Nordeste",
        "porte_populacional": "1 a 2 milhões",
        "populacao": 1000,
        "codigo_funcao": "10",
        "nome_funcao_oficial": "Saúde",
        "conta": "10 - Saúde",
        "tipo_conta": "função",
        "estagio_despesa": estagio,
        "valor": valor,
    }
