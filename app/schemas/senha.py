
"""Schemas de entrada e saída para recuperação de senha."""

from pydantic import EmailStr, Field, field_validator

from app.core.security import LIMITE_BYTES_SENHA
from app.schemas.base import EsquemaDeEntrada, EsquemaDeSaida


class EsqueciSenhaIn(EsquemaDeEntrada):
    """E-mail da conta que solicitou a recuperação."""
    email: EmailStr


class RedefinirSenhaIn(EsquemaDeEntrada):
    """Token recebido por e-mail e nova senha."""
    token: str = Field(min_length=1)
    nova_senha: str = Field(min_length=6)

    @field_validator("nova_senha")
    @classmethod
    def _senha_cabe_no_bcrypt(cls, senha: str) -> str:
        """Valida o limite de bytes aceito pelo bcrypt."""
        if len(senha.encode("utf-8")) > LIMITE_BYTES_SENHA:
            raise ValueError(
                f"A senha pode ter no máximo {LIMITE_BYTES_SENHA} bytes."
            )
        return senha


class MensagemOut(EsquemaDeSaida):
    """Mensagem devolvida pela API."""
    mensagem: str
