from pathlib import Path
from zipfile import BadZipFile, ZipFile

from src.configuracao import DIRETORIO_DADOS_COMPACTOS, DIRETORIO_DADOS_EXTRAIDOS


def encontrar_arquivos_zip(diretorio_origem: Path = DIRETORIO_DADOS_COMPACTOS) -> list[Path]:
    return sorted(diretorio_origem.glob("*/*.zip"))


def extrair_arquivo(zip_caminho: Path, diretorio_destino: Path = DIRETORIO_DADOS_EXTRAIDOS) -> Path:
    ano = zip_caminho.parent.name
    destino_ano = diretorio_destino / ano
    destino_ano.mkdir(parents=True, exist_ok=True)

    try:
        with ZipFile(zip_caminho) as arquivo_zip:
            nomes = arquivo_zip.namelist()
            if len(nomes) != 1:
                raise ValueError(f"{zip_caminho} deveria conter apenas um arquivo.")

            nome_extraido = nomes[0]
            arquivo_zip.extract(nome_extraido, destino_ano)
            caminho_extraido = destino_ano / nome_extraido
    except BadZipFile as erro:
        raise ValueError(f"Arquivo zip inválido: {zip_caminho}") from erro

    caminho_padrao = destino_ano / "finbra.csv"
    if caminho_extraido != caminho_padrao:
        caminho_extraido.replace(caminho_padrao)

    return caminho_padrao


def extrair_todos() -> list[Path]:
    arquivos_zip = encontrar_arquivos_zip()
    if not arquivos_zip:
        raise FileNotFoundError("Nenhum arquivo .zip encontrado em dados_compactos/.")

    return [extrair_arquivo(arquivo_zip) for arquivo_zip in arquivos_zip]


if __name__ == "__main__":
    arquivos = extrair_todos()
    print(f"{len(arquivos)} arquivos extraídos para dados_extraidos/.")
