"""Formatacao para exibicao. Nenhuma regra de negocio aqui."""
from __future__ import annotations

from decimal import Decimal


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
