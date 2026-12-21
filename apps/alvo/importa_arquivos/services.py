"""Serviços de importação de arquivos do MS-ImportaArquivos."""

from alvo.importa_arquivos.exceptions import ImportaArquivosServiceError
from alvo.services import AlvoService


class ImportaArquivosService(AlvoService):
    """Orquestra chamadas ao MS-ImportaArquivos."""

    NOME_SERVICO = "MS-ImportaArquivos"
    CONFIG_URL = "IMPORTACAO_ARQUIVOS_API_URL"
    CONFIG_API_KEY = "IMPORTACAO_ARQUIVOS_API_KEY"
    erro = ImportaArquivosServiceError
