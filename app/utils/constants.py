"""Valores fixos do dominio. Equipes sao uma lista padrao definida pela igreja."""
from __future__ import annotations

from typing import Final

TEAMS: Final[tuple[str, ...]] = (
    "Louvor",
    "Midia",
    "Recepcao",
    "Infantil",
    "Intercessao",
    "Diaconia",
    "Visitante",
)

DEFAULT_CATEGORY: Final[str] = "Geral"

PRODUCT_CATEGORIES: Final[tuple[str, ...]] = (
    "Bebidas",
    "Salgados",
    "Doces",
    DEFAULT_CATEGORY,
)
