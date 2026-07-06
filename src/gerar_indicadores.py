from pathlib import Path
import os

from src.configuracao import RAIZ_PROJETO

os.environ.setdefault("MPLCONFIGDIR", str(RAIZ_PROJETO / ".cache_matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(RAIZ_PROJETO / ".cache"))

import pandas as pd

from src.configuracao import (
    ARQUIVO_BASE_CONSOLIDADA,
    ARQUIVO_INDICADORES,
    DIRETORIO_GRAFICOS,
    DIRETORIO_TABELAS,
    ESTAGIO_EMPENHADO,
    ESTAGIO_LIQUIDADO,
    ESTAGIO_PAGO,
)


def carregar_base(caminho_base: Path = ARQUIVO_BASE_CONSOLIDADA) -> pd.DataFrame:
    if not caminho_base.exists():
        raise FileNotFoundError("Base consolidada não encontrada. Rode o tratamento antes.")
    return pd.read_parquet(caminho_base)


def calcular_indicadores_funcao(base: pd.DataFrame) -> pd.DataFrame:
    dados = base[
        (base["tipo_conta"] == "função")
        & (base["estagio_despesa"].isin([ESTAGIO_EMPENHADO, ESTAGIO_LIQUIDADO, ESTAGIO_PAGO]))
    ]

    indice = [
        "ano",
        "codigo_ibge",
        "capital",
        "uf",
        "regiao",
        "porte_populacional",
        "populacao",
        "codigo_funcao",
        "nome_funcao_oficial",
        "conta",
    ]
    tabela = (
        dados.pivot_table(index=indice, columns="estagio_despesa", values="valor", aggfunc="sum")
        .reset_index()
        .rename_axis(None, axis=1)
    )
    tabela = tabela.rename(
        columns={
            ESTAGIO_EMPENHADO: "valor_empenhado",
            ESTAGIO_LIQUIDADO: "valor_liquidado",
            ESTAGIO_PAGO: "valor_pago",
        }
    )

    for coluna in ["valor_empenhado", "valor_liquidado", "valor_pago"]:
        if coluna not in tabela:
            tabela[coluna] = 0.0

    tabela["diferenca_empenhado_pago"] = tabela["valor_empenhado"] - tabela["valor_pago"]
    tabela["taxa_execucao"] = tabela["valor_pago"] / tabela["valor_empenhado"]
    tabela["empenhado_per_capita"] = tabela["valor_empenhado"] / tabela["populacao"]
    tabela["pago_per_capita"] = tabela["valor_pago"] / tabela["populacao"]
    return tabela.sort_values(["ano", "uf", "codigo_funcao"])


def salvar_indicadores(indicadores: pd.DataFrame, caminho_saida: Path = ARQUIVO_INDICADORES) -> Path:
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    indicadores.to_parquet(caminho_saida, index=False)
    indicadores.to_csv(DIRETORIO_TABELAS / "indicadores_funcao.csv", index=False)
    return caminho_saida


def gerar_tabelas_analise(indicadores: pd.DataFrame) -> None:
    DIRETORIO_TABELAS.mkdir(parents=True, exist_ok=True)
    base_2024 = indicadores[indicadores["ano"] == 2024]

    for codigo, nome in [("10", "saude"), ("12", "educacao")]:
        ranking = (
            base_2024[base_2024["codigo_funcao"] == codigo]
            .sort_values("taxa_execucao", ascending=False)
            .loc[
                :,
                [
                    "capital",
                    "uf",
                    "regiao",
                    "porte_populacional",
                    "valor_empenhado",
                    "valor_pago",
                    "taxa_execucao",
                    "pago_per_capita",
                ],
            ]
        )
        ranking.to_csv(DIRETORIO_TABELAS / f"ranking_execucao_{nome}_2024.csv", index=False)

    maceio = indicadores[
        (indicadores["capital"] == "Maceió")
        & (indicadores["codigo_funcao"].isin(["10", "12"]))
        & (indicadores["ano"].between(2020, 2024))
    ]
    maceio.to_csv(DIRETORIO_TABELAS / "maceio_saude_educacao_2020_2024.csv", index=False)


def gerar_grafico_maceio(indicadores: pd.DataFrame) -> Path:
    import matplotlib.pyplot as plt

    DIRETORIO_GRAFICOS.mkdir(parents=True, exist_ok=True)
    dados = indicadores[
        (indicadores["capital"] == "Maceió")
        & (indicadores["codigo_funcao"].isin(["10", "12"]))
        & (indicadores["ano"].between(2020, 2024))
    ].copy()

    rotulos = {"10": "Saúde", "12": "Educação"}
    fig, ax = plt.subplots(figsize=(9, 5))
    for codigo, grupo in dados.groupby("codigo_funcao"):
        grupo = grupo.sort_values("ano")
        ax.plot(grupo["ano"], grupo["taxa_execucao"] * 100, marker="o", label=rotulos[codigo])

    ax.set_title("Maceió: taxa de execução em Saúde e Educação")
    ax.set_xlabel("Ano")
    ax.set_ylabel("Pago / Empenhado (%)")
    ax.set_xticks(sorted(dados["ano"].unique()))
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()

    caminho = DIRETORIO_GRAFICOS / "maceio_taxa_execucao_saude_educacao.png"
    fig.savefig(caminho, dpi=160)
    plt.close(fig)
    return caminho


if __name__ == "__main__":
    base_finbra = carregar_base()
    indicadores_funcao = calcular_indicadores_funcao(base_finbra)
    caminho = salvar_indicadores(indicadores_funcao)
    gerar_tabelas_analise(indicadores_funcao)
    grafico = gerar_grafico_maceio(indicadores_funcao)
    print(f"Indicadores salvos em {caminho}. Gráfico salvo em {grafico}.")
