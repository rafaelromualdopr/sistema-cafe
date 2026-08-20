"""Valores fixos do dominio. Equipes sao uma lista padrao definida pela igreja."""
from __future__ import annotations

from typing import Final

TEAMS: Final[tuple[str, ...]] = (
    "Apoio",
    "Cafezinho",
    "CG",
    "Cozinha",
    "Compras",
    "Lit. Externa",
    "Lit. Interna",
    "Ordem",
    "RP",
    "Sala",
    "Secretaria",
    "TIOS Externa",
)

DEFAULT_CATEGORY: Final[str] = "Geral"

PRODUCT_CATEGORIES: Final[tuple[str, ...]] = (
    "Bebidas",
    "Salgados",
    "Doces",
    DEFAULT_CATEGORY,
)

# Equipes do Mutirao de Pizza IX EJC Paraiso. Lista propria: o mutirao tem uma
# divisao de equipes diferente da usada nos pedidos do cafe.
ATTENDANCE_TEAMS: Final[tuple[str, ...]] = (
    "Apoio",
    "Cafezinho",
    "Compras",
    "Cozinha",
    "Lit. Externa",
    "Lit. Interna",
    "Ordem",
    "Sala / RP / CG",
    "Secretaria",
    "TIOS Externa",
)
