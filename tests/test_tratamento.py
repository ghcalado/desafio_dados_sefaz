import pandas as pd

from src.tratar_dados import (
    carregar_fatores_ipca,
    classificar_conta,
    extrair_codigo_funcao,
    limpar_nome_capital,
)


def test_classifica_funcao_subfuncao_e_agregadas():
    assert classificar_conta("10 - Saúde") == "função"
    assert classificar_conta("10.301 - Atenção Básica") == "subfunção"
    assert classificar_conta("FU10 - Demais Subfunções") == "demais subfunções"
    assert classificar_conta("Despesas Exceto Intraorçamentárias") == "conta agregada"


def test_extrai_codigo_funcao_quando_existe():
    assert extrair_codigo_funcao("12 - Educação") == "12"
    assert extrair_codigo_funcao("12.365 - Educação Infantil") == "12"
    assert extrair_codigo_funcao("FU12 - Demais Subfunções") == "12"
    assert extrair_codigo_funcao("Despesas Intraorçamentárias") is None


def test_limpa_nome_da_capital():
    assert limpar_nome_capital("Prefeitura Municipal de Maceió - AL") == "Maceió"
    assert limpar_nome_capital("Prefeitura Municipal de São Paulo - SP") == "São Paulo"
    assert limpar_nome_capital("Prefeitura Municipal do Rio de Janeiro - RJ") == "Rio de Janeiro"


def test_valor_numerico_nao_vira_texto():
    tabela = pd.DataFrame({"valor": ["874885274.98"]})
    tabela["valor"] = pd.to_numeric(tabela["valor"], errors="raise")
    assert tabela["valor"].iloc[0] == 874885274.98


def test_fator_ipca_usa_2024_como_base():
    fatores = carregar_fatores_ipca()

    assert fatores[2024] == 1.0
    assert fatores[2020] > fatores[2021] > fatores[2022] > fatores[2023] > fatores[2024]
