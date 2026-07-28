"""Entidade Produto e suas validacoes de formato."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.core.exceptions import ValidationError
from app.utils.constants import DEFAULT_CATEGORY
from app.utils.formatters import to_decimal

NAME_MIN_LENGTH = 2
NAME_MAX_LENGTH = 60


@dataclass
class Product:
    name: str
    price: Decimal
    category: str = DEFAULT_CATEGORY
    is_active: bool = True
    id: str | None = None
    created_at: datetime | None = field(default=None, repr=False)
    updated_at: datetime | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()
        self.category = (self.category or DEFAULT_CATEGORY).strip() or DEFAULT_CATEGORY
        self.price = to_decimal(self.price)

    def validate(self) -> None:
        if not NAME_MIN_LENGTH <= len(self.name) <= NAME_MAX_LENGTH:
            raise ValidationError(
                f"O nome do produto deve ter entre {NAME_MIN_LENGTH} e {NAME_MAX_LENGTH} caracteres."
            )
        if self.price <= Decimal("0"):
            raise ValidationError("O preco deve ser maior que zero.")

    def to_dict(self) -> dict[str, Any]:
        """Campos gravaveis. Id e timestamps sao responsabilidade do banco."""
        return {
            "name": self.name,
            "category": self.category,
            "price": str(self.price),
            "is_active": self.is_active,
        }

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Product":
        return cls(
            id=row.get("id"),
            name=row.get("name", ""),
            category=row.get("category") or DEFAULT_CATEGORY,
            price=to_decimal(row.get("price")),
            is_active=bool(row.get("is_active", True)),
            created_at=row.get("created_at"),
            updated_at=row.get("updated_at"),
        )
