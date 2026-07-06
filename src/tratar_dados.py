import re
from pathlib import Path

import pandas as pd

from src.configuracao import (
    ARQUIVO_BASE_CONSOLIDADA,
    ARQUIVO_IPCA_ANUAL,
    DIRETORIO_DADOS_EXTRAIDOS,
    FUNCOES_OFICIAIS,
    REGIOES_POR_UF,
)

PADRAO_FUNCAO = re.compile(r"^(\d{2}) - (.+)$")
PADRAO_SUBFUNCAO = re.compile(r"^(\d{2})\.(\d{3}) - (.+)$")
PADRAO_DEMAIS_SUBFUNCOES = re.compile(r"^FU(\d{2}) - Demais Subfunções$")

RENOMEAR_COLUNAS = {
    "Instituição": "instituicao",
    "Cod.IBGE": "codigo_ibge",
    "UF": "uf",
    "População": "populacao",
    "Coluna": "estagio_despesa",
    "Conta": "conta",
    "Identificador da Conta": "identificador_conta",
    "Valor": "valor",
}


def ler_csv_finbra(caminho_csv: Path) -> pd.DataFrame:
    tabela = pd.read_csv(
        caminho_csv,
        sep=";",
        skiprows=3,
        encoding="latin-1",
        decimal=",",
        thousands=".",
    )
    tabela = tabela.rename(columns=RENOMEAR_COLUNAS)
    tabela["ano"] = int(caminho_csv.parent.name)
    return tabela


def classificar_conta(conta: str) -> str:
    if PADRAO_FUNCAO.match(conta):
        return "função"
    if PADRAO_SUBFUNCAO.match(conta):
        return "subfunção"
    if PADRAO_DEMAIS_SUBFUNCOES.match(conta):
        return "demais subfunções"
    return "conta agregada"


def extrair_codigo_funcao(conta: str) -> str | None:
    for padrao in (PADRAO_FUNCAO, PADRAO_SUBFUNCAO, PADRAO_DEMAIS_SUBFUNCOES):
        resultado = padrao.match(conta)
        if resultado:
            return resultado.group(1)
    return None


def limpar_nome_capital(instituicao: str) -> str:
    nome = re.sub(r"^Prefeitura Municipal d[aeo] ", "", instituicao)
    return re.sub(r" - [A-Z]{2}$", "", nome)


def classificar_porte(populacao: int) -> str:
    if populacao < 500_000:
        return "até 500 mil habitantes"
    if populacao < 1_000_000:
        return "500 mil a 1 milhão"
    if populacao < 2_000_000:
        return "1 a 2 milhões"
    return "acima de 2 milhões"


def carregar_fatores_ipca(caminho_ipca: Path = ARQUIVO_IPCA_ANUAL, ano_base: int = 2024) -> dict[int, float]:
    ipca = pd.read_csv(caminho_ipca)
    ipca = ipca.sort_values("ano")
    taxas = dict(zip(ipca["ano"], ipca["ipca_anual_percentual"]))
    fatores = {}

    for ano in taxas:
        fator = 1.0
        if ano < ano_base:
            for ano_reajuste in range(ano + 1, ano_base + 1):
                fator *= 1 + taxas[ano_reajuste] / 100
        elif ano > ano_base:
            for ano_reajuste in range(ano_base + 1, ano + 1):
                fator /= 1 + taxas[ano_reajuste] / 100
        fatores[ano] = fator

    return fatores


def enriquecer_tabela(tabela: pd.DataFrame) -> pd.DataFrame:
    tabela = tabela.copy()
    fatores_ipca = carregar_fatores_ipca()
    tabela["tipo_conta"] = tabela["conta"].map(classificar_conta)
    tabela["codigo_funcao"] = tabela["conta"].map(extrair_codigo_funcao)
    tabela["nome_funcao_oficial"] = tabela["codigo_funcao"].map(FUNCOES_OFICIAIS)
    tabela["capital"] = tabela["instituicao"].map(limpar_nome_capital)
    tabela["regiao"] = tabela["uf"].map(REGIOES_POR_UF)
    tabela["porte_populacional"] = tabela["populacao"].map(classificar_porte)
    tabela["fator_ipca_base_2024"] = tabela["ano"].map(fatores_ipca)
    tabela["valor_real_2024"] = tabela["valor"] * tabela["fator_ipca_base_2024"]
    tabela["valor_per_capita"] = tabela["valor"] / tabela["populacao"]
    tabela["valor_real_2024_per_capita"] = tabela["valor_real_2024"] / tabela["populacao"]
    return tabela


def consolidar_dados(diretorio_csv: Path = DIRETORIO_DADOS_EXTRAIDOS) -> pd.DataFrame:
    arquivos_csv = sorted(diretorio_csv.glob("*/finbra.csv"))
    if not arquivos_csv:
        raise FileNotFoundError("Nenhum finbra.csv encontrado. Rode a extração antes.")

    tabelas = [ler_csv_finbra(caminho_csv) for caminho_csv in arquivos_csv]
    tabela = pd.concat(tabelas, ignore_index=True)
    tabela["valor"] = pd.to_numeric(tabela["valor"], errors="raise")
    tabela["populacao"] = pd.to_numeric(tabela["populacao"], errors="raise").astype("int64")
    tabela["codigo_ibge"] = tabela["codigo_ibge"].astype("int64")
    return enriquecer_tabela(tabela)


def salvar_base_consolidada(tabela: pd.DataFrame, caminho_saida: Path = ARQUIVO_BASE_CONSOLIDADA) -> Path:
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_parquet(caminho_saida, index=False)
    return caminho_saida


if __name__ == "__main__":
    base = consolidar_dados()
    caminho = salvar_base_consolidada(base)
    print(f"Base consolidada salva em {caminho}. Linhas: {len(base):,}".replace(",", "."))
