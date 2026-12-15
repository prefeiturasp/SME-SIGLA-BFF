"""Token JWT do usuário logado na request atual (repasse ao LOCUS)."""

from contextvars import ContextVar, Token

_autorizacao_usuario: ContextVar[str | None] = ContextVar(
    "autorizacao_usuario_locus",
    default=None,
)


def obter_autorizacao_usuario() -> str | None:
    """Devolve o header Authorization Bearer da request atual, se houver."""
    return _autorizacao_usuario.get()


def definir_autorizacao_usuario(valor: str | None) -> Token:
    """Define o Authorization da request atual no contexto."""
    return _autorizacao_usuario.set(valor)


def restaurar_autorizacao_usuario(token: Token) -> None:
    """Restaura o contexto anterior ao fim da request."""
    _autorizacao_usuario.reset(token)
