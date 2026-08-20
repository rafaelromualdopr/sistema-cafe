"""Formatacao para exibicao. Nenhuma regra de negocio aqui."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

LOCAL_TIMEZONE = ZoneInfo("America/Sao_Paulo")


def format_brl(value: Decimal | float | int | None) -> str:
    if value is None:
        return "R$ 0,00"
    texto = f"{Decimal(str(value)):,.2f}"
    return "R$ " + texto.replace(",", "_").replace(".", ",").replace("_", ".")


def to_decimal(value: Decimal | float | int | str | None) -> Decimal:
    """Converte para Decimal com 2 casas, evitando erros de ponto flutuante."""
    if value is None or value == "":
        return Decimal("0.00")
    return Decimal(str(value)).quantize(Decimal("0.01"))


def parse_timestamp(value: datetime | str | None) -> datetime | None:
    """Converte o timestamp devolvido pelo Supabase em datetime com fuso."""
    if value is None or isinstance(value, datetime):
        return value
    texto = value.replace("Z", "+00:00")
    try:
        convertido = datetime.fromisoformat(texto)
    except ValueError:
        return None
    return convertido if convertido.tzinfo else convertido.replace(tzinfo=timezone.utc)


def format_time(value: datetime | None) -> str:
    """Hora local no formato HH:MM. O banco grava em UTC."""
    if value is None:
        return "-"
    return value.astimezone(LOCAL_TIMEZONE).strftime("%H:%M")


def format_elapsed(value: datetime | None, now: datetime | None = None) -> str:
    """Ha quanto tempo o pedido esta na fila."""
    if value is None:
        return ""
    agora = now or datetime.now(timezone.utc)
    minutos = int((agora - value).total_seconds() // 60)
    if minutos < 1:
        return "agora"
    if minutos < 60:
        return f"ha {minutos} min"
    horas = minutos // 60
    return f"ha {horas}h{minutos % 60:02d}"


def format_local_datetime(value: datetime | None) -> str:
    """Data e hora locais no formato DD/MM/AAAA HH:MM. O banco grava em UTC."""
    if value is None:
        return ""
    return value.astimezone(LOCAL_TIMEZONE).strftime("%d/%m/%Y %H:%M")


def format_duration(minutes: int | None) -> str:
    """Duracao em horas e minutos, para leitura rapida na tela."""
    if minutes is None:
        return "-"
    return f"{minutes // 60}h{minutes % 60:02d}"
