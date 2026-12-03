
"""Envio de e-mail: o contrato e as implementações.

Mesma ideia do HashDeSenha: o resto da aplicação depende do contrato
EnviadorDeEmail. Quem envia de verdade é o Resend; sem chave configurada,
o e-mail aparece no terminal.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import ssl

import httpx

from app.core.exceptions import FalhaNoEnvioDeEmail


def criar_contexto_ssl() -> ssl.SSLContext:
    """Carrega os certificados raiz confiáveis do Windows."""
    contexto = ssl.create_default_context()

    if hasattr(ssl, "enum_certificates"):
        certificados = ssl.enum_certificates("ROOT")

        certificados_pem = [
            ssl.DER_cert_to_PEM_cert(certificado)
            for certificado, encoding, _trust in certificados
            if encoding == "x509_asn"
        ]

        if certificados_pem:
            contexto.load_verify_locations(
                cadata="".join(certificados_pem)
            )

    return contexto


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
        if not self._chave:
            print("[Resend] ERRO: RESEND_API_KEY não configurada.")
            raise FalhaNoEnvioDeEmail()

        corpo = {
            "from": self._remetente,
            "to": [para],
            "subject": assunto,
            "html": html,
        }

        try:
            with httpx.Client(
                timeout=20,
                transport=self._transporte,
                verify=criar_contexto_ssl(),
            ) as cliente:
                resposta = cliente.post(
                    self.URL,
                    headers={
                        "Authorization": f"Bearer {self._chave}",
                        "Content-Type": "application/json",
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
                f"[Resend] Erro HTTP {resposta.status_code}: "
                f"{resposta.text}"
            )
            raise FalhaNoEnvioDeEmail()

        print(f"[Resend] E-mail aceito pela API: {resposta.text}")


class EnviadorNoConsole(EnviadorDeEmail):
    """Mostra o e-mail no terminal quando não há chave."""

    def enviar(self, para: str, assunto: str, html: str) -> None:
        print(
            "\n[E-mail NÃO enviado: RESEND_API_KEY vazia]"
            f"\nPara: {para}"
            f"\nAssunto: {assunto}"
            f"\n{html}\n"
        )
