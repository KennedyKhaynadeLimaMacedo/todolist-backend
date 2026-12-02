
"""Provedores de dependência da API para injeção no FastAPI."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy.orm import Session

from app.core.config import obter_configuracao
from app.core.email import (
    EnviadorDeEmail,
    EnviadorNoConsole,
    EnviadorResend,
)
from app.core.exceptions import NaoAutenticado
from app.core.security import HashBcrypt, HashDeSenha, TokenJWT
from app.db.database import obter_sessao
from app.models import Usuario
from app.repositories import (
    TarefaRepositorio,
    TokenRedefinicaoRepositorio,
    UsuarioRepositorio,
)
from app.services import (
    AnalyticsServico,
    SenhaServico,
    TarefaServico,
    UsuarioServico,
)


bearer = HTTPBearer(auto_error=False)


def obter_hasher() -> HashDeSenha:
    """Retorna a implementação de hash de senhas."""
    return HashBcrypt()


def obter_tokens() -> TokenJWT:
    """Cria o emissor e leitor de tokens JWT."""
    config = obter_configuracao()
    return TokenJWT(
        config.segredo_jwt(),
        config.jwt_expira_minutos,
    )


def obter_usuario_servico(
    sessao: Session = Depends(obter_sessao),
    hasher: HashDeSenha = Depends(obter_hasher),
) -> UsuarioServico:
    """Monta o serviço de usuários."""
    return UsuarioServico(
        UsuarioRepositorio(sessao),
        hasher,
        obter_tokens(),
    )


def obter_tarefa_servico(
    sessao: Session = Depends(obter_sessao),
) -> TarefaServico:
    """Monta o serviço de tarefas."""
    return TarefaServico(TarefaRepositorio(sessao))


def obter_analytics_servico(
    sessao: Session = Depends(obter_sessao),
) -> AnalyticsServico:
    """Monta o serviço de análises."""
    return AnalyticsServico(TarefaRepositorio(sessao))


def obter_enviador_de_email() -> EnviadorDeEmail:
    """Escolhe Resend ou envio pelo terminal."""
    config = obter_configuracao()

    if config.resend_api_key:
        return EnviadorResend(
            config.resend_api_key,
            config.email_remetente,
        )

    return EnviadorNoConsole()


def obter_senha_servico(
    sessao: Session = Depends(obter_sessao),
    hasher: HashDeSenha = Depends(obter_hasher),
    enviador: EnviadorDeEmail = Depends(obter_enviador_de_email),
) -> SenhaServico:
    """Monta o serviço de recuperação de senha."""
    config = obter_configuracao()

    return SenhaServico(
        UsuarioRepositorio(sessao),
        TokenRedefinicaoRepositorio(sessao),
        hasher,
        enviador,
        config.frontend_url,
        config.redefinicao_expira_minutos,
    )


def obter_usuario_atual(
    credenciais: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer),
    ],
    servico: Annotated[
        UsuarioServico,
        Depends(obter_usuario_servico),
    ],
) -> Usuario:
    """Identifica o usuário autenticado."""
    if credenciais is None:
        raise NaoAutenticado()

    return servico.usuario_do_token(credenciais.credentials)


UsuarioAtual = Annotated[
    Usuario,
    Depends(obter_usuario_atual),
]
