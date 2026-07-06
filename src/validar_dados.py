from pathlib import Path

import pandas as pd

from src.configuracao import (
    ARQUIVO_BASE_CONSOLIDADA,
    DIRETORIO_TABELAS,
    ESTAGIO_EMPENHADO,
)


def carregar_base(caminho_base: Path = ARQUIVO_BASE_CONSOLIDADA) -> pd.DataFrame:
    if not caminho_base.exists():
        raise FileNotFoundError("Base consolidada não encontrada. Rode o tratamento antes.")
    return pd.read_parquet(caminho_base)


def contar_capitais_por_ano(base: pd.DataFrame) -> pd.DataFrame:
    return (
        base.groupby("ano")["codigo_ibge"]
        .nunique()
        .reset_index(name="quantidade_capitais")
        .sort_values("ano")
    )


def encontrar_duplicidades(base: pd.DataFrame) -> pd.DataFrame:
    chaves = ["ano", "codigo_ibge", "estagio_despesa", "conta"]
    mascara = base.duplicated(chaves, keep=False)
    return base.loc[mascara, chaves + ["valor"]].sort_values(chaves)


def resumir_valores_suspeitos(base: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "regra": ["valor negativo", "valor zerado"],
            "quantidade_linhas": [
                int((base["valor"] < 0).sum()),
                int((base["valor"] == 0).sum()),
            ],
        }
    )


def comparar_total_com_funcoes(base: pd.DataFrame) -> pd.DataFrame:
    dados = base[base["estagio_despesa"] == ESTAGIO_EMPENHADO]
    totais = dados[dados["conta"] == "Despesas Exceto Intraorçamentárias"]
    funcoes = dados[dados["tipo_conta"] == "função"]

    soma_funcoes = (
        funcoes.groupby(["ano", "codigo_ibge"], as_index=False)["valor"]
        .sum()
        .rename(columns={"valor": "soma_funcoes"})
    )
    total_declarado = totais[
        ["ano", "codigo_ibge", "capital", "uf", "valor"]
    ].rename(columns={"valor": "total_declarado"})

    comparacao = total_declarado.merge(soma_funcoes, on=["ano", "codigo_ibge"], how="left")
    comparacao["diferenca"] = comparacao["total_declarado"] - comparacao["soma_funcoes"]
    comparacao["diferenca_percentual"] = comparacao["diferenca"] / comparacao["total_declarado"]
    return comparacao.sort_values(["ano", "uf"])


def salvar_validacoes(base: pd.DataFrame, diretorio_saida: Path = DIRETORIO_TABELAS) -> list[Path]:
    diretorio_saida.mkdir(parents=True, exist_ok=True)
    tabelas = {
        "capitais_por_ano.csv": contar_capitais_por_ano(base),
        "duplicidades.csv": encontrar_duplicidades(base),
        "valores_suspeitos.csv": resumir_valores_suspeitos(base),
        "total_vs_funcoes_empenhado.csv": comparar_total_com_funcoes(base),
    }

    caminhos = []
    for nome, tabela in tabelas.items():
        caminho = diretorio_saida / nome
        tabela.to_csv(caminho, index=False)
        caminhos.append(caminho)
    return caminhos


if __name__ == "__main__":
    base_finbra = carregar_base()
    arquivos = salvar_validacoes(base_finbra)
    print(f"{len(arquivos)} tabelas de validação salvas em saidas/tabelas/.")
