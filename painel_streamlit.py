import pandas as pd
import streamlit as st

from src.painel import (
    carregar_indicadores,
    carregar_tabela,
    encontrar_outliers_execucao,
    filtrar_pares,
    preparar_evolucao,
    resumir_comparacao,
)


st.set_page_config(
    page_title="FINBRA Capitais",
    page_icon="",
    layout="wide",
)


def formatar_reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_percentual(valor: float) -> str:
    return f"{valor * 100:.1f}%".replace(".", ",")


def escrever_interpretacao(resumo: dict, capital: str, criterio: str, funcao: str) -> None:
    diferenca = resumo["diferenca_pontos_percentuais"]
    direcao = "acima" if diferenca >= 0 else "abaixo"
    texto = (
        f"{capital} ficou {abs(diferenca):.1f} ponto percentual {direcao} da média do grupo "
        f"em {funcao}. O ranking mostrado usa apenas o recorte '{criterio}', evitando comparar "
        "realidades muito diferentes como se fossem equivalentes."
    )
    st.info(texto)


@st.cache_data
def carregar_dados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    indicadores = carregar_indicadores()
    capitais_por_ano = carregar_tabela("capitais_por_ano.csv")
    valores_suspeitos = carregar_tabela("valores_suspeitos.csv")
    totais_vs_funcoes = carregar_tabela("total_vs_funcoes_empenhado.csv")
    return indicadores, capitais_por_ano, valores_suspeitos, totais_vs_funcoes


indicadores, capitais_por_ano, valores_suspeitos, totais_vs_funcoes = carregar_dados()

st.title("Despesas das capitais brasileiras")
st.caption("FINBRA/Siconfi, despesas por função. Foco em empenhado versus pago.")

anos = sorted(indicadores["ano"].unique(), reverse=True)
capitais = sorted(indicadores["capital"].unique())
funcoes = (
    indicadores[["codigo_funcao", "nome_funcao_oficial"]]
    .drop_duplicates()
    .sort_values("codigo_funcao")
)
opcoes_funcao = {
    f"{linha.codigo_funcao} - {linha.nome_funcao_oficial}": linha.codigo_funcao
    for linha in funcoes.itertuples()
}

with st.sidebar:
    st.header("Filtros")
    ano = st.selectbox("Ano", anos, index=anos.index(2024) if 2024 in anos else 0)
    capital = st.selectbox("Capital", capitais, index=capitais.index("Maceió"))
    funcao_rotulo = st.selectbox(
        "Função",
        list(opcoes_funcao.keys()),
        index=list(opcoes_funcao.values()).index("10"),
    )
    criterio = st.radio(
        "Grupo de comparação",
        ["Mesma região", "Mesmo porte populacional", "Nordeste", "Todas as capitais"],
    )

codigo_funcao = opcoes_funcao[funcao_rotulo]
nome_funcao = funcao_rotulo.split(" - ", 1)[1]

if ano == 2025:
    st.warning("2025 está incompleto na base recebida. Use como acompanhamento parcial, não como conclusão histórica.")

pares = filtrar_pares(indicadores, ano, codigo_funcao, capital, criterio)
resumo = resumir_comparacao(pares, capital)

coluna_1, coluna_2, coluna_3, coluna_4 = st.columns(4)
coluna_1.metric("Taxa de execução", formatar_percentual(resumo["taxa_execucao"]))
coluna_2.metric(
    "Média dos pares",
    formatar_percentual(resumo["media_taxa_execucao"]),
    f"{resumo['diferenca_pontos_percentuais']:.1f} p.p.".replace(".", ","),
)
coluna_3.metric("Pago por habitante", formatar_reais(resumo["pago_per_capita"]))
coluna_4.metric("Ranking no grupo", f"{resumo['ranking']} de {resumo['total_pares']}")

escrever_interpretacao(resumo, capital, criterio, nome_funcao)

aba_comparacao, aba_evolucao, aba_qualidade = st.tabs(
    ["Comparação justa", "Evolução", "Qualidade dos dados"]
)

with aba_comparacao:
    st.subheader(f"{nome_funcao}: {capital} versus {criterio.lower()}")
    tabela = pares[
        [
            "capital",
            "uf",
            "regiao",
            "porte_populacional",
            "valor_empenhado",
            "valor_pago",
            "taxa_execucao",
            "pago_per_capita",
        ]
    ].copy()
    tabela["taxa_execucao"] = tabela["taxa_execucao"] * 100
    tabela = tabela.rename(
        columns={
            "capital": "Capital",
            "uf": "UF",
            "regiao": "Região",
            "porte_populacional": "Porte",
            "valor_empenhado": "Empenhado",
            "valor_pago": "Pago",
            "taxa_execucao": "Execução (%)",
            "pago_per_capita": "Pago por habitante",
        }
    )
    st.dataframe(
        tabela,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Empenhado": st.column_config.NumberColumn(format="R$ %.2f"),
            "Pago": st.column_config.NumberColumn(format="R$ %.2f"),
            "Execução (%)": st.column_config.NumberColumn(format="%.1f"),
            "Pago por habitante": st.column_config.NumberColumn(format="R$ %.2f"),
        },
    )

with aba_evolucao:
    st.subheader(f"Evolução de {capital} em {nome_funcao}")
    evolucao = preparar_evolucao(indicadores, capital, codigo_funcao, criterio)
    st.line_chart(evolucao, y=["capital", "média dos pares"], height=360)
    st.write(
        "A série usa apenas 2020 a 2024 para evitar misturar anos completos com 2025, "
        "que ainda está parcial no arquivo recebido."
    )

with aba_qualidade:
    st.subheader("Checagens de qualidade")
    coluna_a, coluna_b, coluna_c = st.columns(3)
    total_2025 = int(capitais_por_ano.loc[capitais_por_ano["ano"] == 2025, "quantidade_capitais"].iloc[0])
    valores_negativos = int(
        valores_suspeitos.loc[
            valores_suspeitos["regra"] == "valor negativo", "quantidade_linhas"
        ].iloc[0]
    )
    maior_diferenca = totais_vs_funcoes["diferenca"].abs().max()
    coluna_a.metric("Capitais em 2025", total_2025)
    coluna_b.metric("Valores negativos", valores_negativos)
    coluna_c.metric("Diferença total x funções", formatar_reais(maior_diferenca))

    st.write("Capitais disponíveis por ano")
    st.dataframe(capitais_por_ano, hide_index=True, use_container_width=True)

    st.write("Outliers: execução acima de 100%")
    outliers = encontrar_outliers_execucao(indicadores).copy()
    outliers["taxa_execucao"] = outliers["taxa_execucao"] * 100
    st.dataframe(
        outliers.head(30),
        hide_index=True,
        use_container_width=True,
        column_config={
            "valor_empenhado": st.column_config.NumberColumn("Empenhado", format="R$ %.2f"),
            "valor_pago": st.column_config.NumberColumn("Pago", format="R$ %.2f"),
            "taxa_execucao": st.column_config.NumberColumn("Execução (%)", format="%.1f"),
        },
    )
    st.write(
        "Esses casos não foram apagados. Eles podem indicar pagamentos ligados a exercícios anteriores, "
        "retificações ou particularidades de declaração."
    )
