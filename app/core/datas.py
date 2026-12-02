
"""Funções relacionadas a datas e horários."""

from datetime import datetime, timezone


def agora_utc() -> datetime:
    """Retorna a data e hora atuais com fuso horário UTC."""
    return datetime.now(timezone.utc)


def como_utc(valor: datetime) -> datetime:
    """Garante o fuso UTC numa data/hora lida do banco.

    O SQLite não guarda fuso e devolve a data sem fuso.
    Como a aplicação sempre grava em UTC, uma data sem
    fuso só pode estar em UTC.
    """
    return valor if valor.tzinfo else valor.replace(tzinfo=timezone.utc)
