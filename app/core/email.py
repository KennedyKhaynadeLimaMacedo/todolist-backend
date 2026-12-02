
"""Envio de e-mail: o contrato e as implementações."""

from __future__ import annotations

from abc import ABC, abstractmethod
import ssl

import httpx
import truststore

from app.core.exceptions import FalhaNoEnvioDeEmail


class EnviadorDeEmail(ABC):
    """Contrato de quem sabe enviar um e-mail."""

    @abstractmethod
    def enviar(self, para: str, assunto: str, html: str) -> None:
        """Envia o e-mail ou levanta FalhaNoEnvioDeEmail."""


class EnviadorResend(EnviadorDeEmail):
    """Envia pela API do Resend."""

    URL = "https://api.resend.com/emails"

    def __init__(
        self,
        chave: str,
        remetente: str,
        transporte: httpx.BaseTransport | None = None,
    ) -> None:
        self._chave = chave
        self._remetente = remetente
        self._transporte = transporte

    def enviar(self, para: str, assunto: str, html: str) -> None:
        corpo = {
            "from": self._remetente,
            "to": [para],
            "subject": assunto,
            "html": html,
        }

        contexto_ssl = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

        try:
            with httpx.Client(
                timeout=10,
                transport=self._transporte,
                verify=contexto_ssl,
            ) as cliente:
                resposta = cliente.post(
                    self.URL,
                    headers={
                        "Authorization": f"Bearer {self._chave}"
                    },
                    json=corpo,
                )
        except httpx.HTTPError as erro:
            print(
                f"[Resend] Erro de conexão: "
                f"{type(erro).__name__}: {erro}"
            )
            raise FalhaNoEnvioDeEmail() from erro

        if resposta.is_error:
            print(
                f"[Resend] {resposta.status_code}: "
                f"{resposta.text}"
            )
            raise FalhaNoEnvioDeEmail()


class EnviadorNoConsole(EnviadorDeEmail):
    """Mostra o e-mail no terminal quando não há chave."""

    def enviar(self, para: str, assunto: str, html: str) -> None:
        print(
            "\n[E-mail NÃO enviado: RESEND_API_KEY vazia]"
            f"\nPara: {para}"
            f"\nAssunto: {assunto}"
            f"\n{html}\n"
        )
