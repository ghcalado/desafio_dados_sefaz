from src.extrair_dados import extrair_todos
from src.gerar_indicadores import (
    calcular_indicadores_funcao,
    gerar_grafico_maceio,
    gerar_tabelas_analise,
    salvar_indicadores,
)
from src.tratar_dados import consolidar_dados, salvar_base_consolidada
from src.validar_dados import salvar_validacoes


def executar_pipeline() -> None:
    arquivos_extraidos = extrair_todos()
    base = consolidar_dados()
    salvar_base_consolidada(base)
    salvar_validacoes(base)

    indicadores = calcular_indicadores_funcao(base)
    salvar_indicadores(indicadores)
    gerar_tabelas_analise(indicadores)
    gerar_grafico_maceio(indicadores)

    print(f"Pipeline concluído. Arquivos extraídos: {len(arquivos_extraidos)}.")


if __name__ == "__main__":
    executar_pipeline()
