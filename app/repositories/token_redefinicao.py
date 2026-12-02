
"""Repositório de tokens de redefinição de senha."""

from __future__ import annotations

from app.models import TokenRedefinicao
from app.repositories.base import RepositorioBase


class TokenRedefinicaoRepositorio(RepositorioBase[TokenRedefinicao]):
    """Realiza consultas e persistência de tokens de redefinição."""

    @property
    def modelo(self) -> type[TokenRedefinicao]:
        return TokenRedefinicao

    def buscar_por_id(self, identificador: int) -> TokenRedefinicao | None:
        return (
            self.sessao.query(TokenRedefinicao)
            .filter(TokenRedefinicao.id == identificador)
            .first()
        )

    def buscar_por_token(self, token: str) -> TokenRedefinicao | None:
        token_hash = TokenRedefinicao.calcular_hash(token)

        return (
            self.sessao.query(TokenRedefinicao)
            .filter(TokenRedefinicao.token_hash == token_hash)
            .first()
        )
