"""Serviços de usuários do MS-AdminUsuarios."""

from alvo.admin_usuarios.exceptions import AdminUsuariosServiceError
from alvo.services import AlvoService


class AdminUsuariosService(AlvoService):
    """Orquestra chamadas ao MS-AdminUsuarios."""

    NOME_SERVICO = "MS-AdminUsuarios"
    CONFIG_URL = "ADMIN_USUARIOS_API_URL"
    CONFIG_API_KEY = "ADMIN_USUARIOS_API_KEY"
    erro = AdminUsuariosServiceError
