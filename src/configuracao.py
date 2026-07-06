from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parents[1]

DIRETORIO_DADOS_COMPACTOS = RAIZ_PROJETO / "dados_compactos"
DIRETORIO_DADOS_AUXILIARES = RAIZ_PROJETO / "dados_auxiliares"
DIRETORIO_DADOS_EXTRAIDOS = RAIZ_PROJETO / "dados_extraidos"
DIRETORIO_DADOS_PROCESSADOS = RAIZ_PROJETO / "dados_processados"
DIRETORIO_SAIDAS = RAIZ_PROJETO / "saidas"
DIRETORIO_TABELAS = DIRETORIO_SAIDAS / "tabelas"
DIRETORIO_GRAFICOS = DIRETORIO_SAIDAS / "graficos"

ARQUIVO_BASE_CONSOLIDADA = DIRETORIO_DADOS_PROCESSADOS / "finbra_consolidado.parquet"
ARQUIVO_INDICADORES = DIRETORIO_DADOS_PROCESSADOS / "indicadores_funcao.parquet"
ARQUIVO_IPCA_ANUAL = DIRETORIO_DADOS_AUXILIARES / "ipca_anual.csv"

ESTAGIO_EMPENHADO = "Despesas Empenhadas"
ESTAGIO_LIQUIDADO = "Despesas Liquidadas"
ESTAGIO_PAGO = "Despesas Pagas"

FUNCOES_OFICIAIS = {
    "01": "Legislativa",
    "02": "Judiciária",
    "03": "Essencial à Justiça",
    "04": "Administração",
    "05": "Defesa Nacional",
    "06": "Segurança Pública",
    "07": "Relações Exteriores",
    "08": "Assistência Social",
    "09": "Previdência Social",
    "10": "Saúde",
    "11": "Trabalho",
    "12": "Educação",
    "13": "Cultura",
    "14": "Direitos da Cidadania",
    "15": "Urbanismo",
    "16": "Habitação",
    "17": "Saneamento",
    "18": "Gestão Ambiental",
    "19": "Ciência e Tecnologia",
    "20": "Agricultura",
    "22": "Indústria",
    "23": "Comércio e Serviços",
    "24": "Comunicações",
    "25": "Energia",
    "26": "Transporte",
    "27": "Desporto e Lazer",
    "28": "Encargos Especiais",
}

REGIOES_POR_UF = {
    "AC": "Norte",
    "AL": "Nordeste",
    "AP": "Norte",
    "AM": "Norte",
    "BA": "Nordeste",
    "CE": "Nordeste",
    "DF": "Centro-Oeste",
    "ES": "Sudeste",
    "GO": "Centro-Oeste",
    "MA": "Nordeste",
    "MT": "Centro-Oeste",
    "MS": "Centro-Oeste",
    "MG": "Sudeste",
    "PA": "Norte",
    "PB": "Nordeste",
    "PR": "Sul",
    "PE": "Nordeste",
    "PI": "Nordeste",
    "RJ": "Sudeste",
    "RN": "Nordeste",
    "RS": "Sul",
    "RO": "Norte",
    "RR": "Norte",
    "SC": "Sul",
    "SP": "Sudeste",
    "SE": "Nordeste",
    "TO": "Norte",
}
