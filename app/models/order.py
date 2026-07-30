"""Entidades de Pedido. O resumo e sempre o que o banco devolveu, nunca recalculado."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.core.exceptions import ValidationError
from app.models.enums import OrderStatus, PaymentStatus
from app.utils.formatters import parse_timestamp, to_decimal

CUSTOMER_NAME_MIN_LENGTH = 2
CUSTOMER_NAME_MAX_LENGTH = 60


@dataclass(frozen=True)
class OrderItemSummary:
    product_name: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "OrderItemSummary":
        return cls(
            product_name=row.get("product_name", ""),
            quantity=int(row.get("quantity") or 0),
            unit_price=to_decimal(row.get("unit_price")),
            subtotal=to_decimal(row.get("subtotal")),
        )


@dataclass(frozen=True)
class OrderSummary:
    id: str
    order_number: int
    customer_name: str
    team: str
    room: str
    total: Decimal
    items: tuple[OrderItemSummary, ...]

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "OrderSummary":
        return cls(
            id=str(row.get("id")),
            order_number=int(row.get("order_number") or 0),
            customer_name=row.get("customer_name", ""),
            team=row.get("team", ""),
            room=row.get("room", ""),
            total=to_decimal(row.get("total")),
            items=tuple(OrderItemSummary.from_dict(item) for item in (row.get("items") or [])),
        )


@dataclass(frozen=True)
class OrderRequest:
    """Dados que o cliente informa para criar um pedido."""

    customer_name: str
    team: str
    room: str
    items: dict[str, int]
    notes: str | None = None

    def validate(self) -> None:
        nome = self.customer_name.strip()
        if not CUSTOMER_NAME_MIN_LENGTH <= len(nome) <= CUSTOMER_NAME_MAX_LENGTH:
            raise ValidationError("Informe seu nome.")
        if not self.team.strip():
            raise ValidationError("Selecione a sua equipe.")
        if not self.room.strip():
            raise ValidationError("Informe a sala de entrega.")
        if not self.items:
            raise ValidationError("Escolha ao menos um item do cardapio.")
        if any(quantidade <= 0 for quantidade in self.items.values()):
            raise ValidationError("As quantidades devem ser maiores que zero.")

    def to_payload(self) -> dict[str, Any]:
        return {
            "p_customer_name": self.customer_name.strip(),
            "p_team": self.team.strip(),
            "p_room": self.room.strip(),
            "p_items": [
                {"product_id": product_id, "quantity": quantidade}
                for product_id, quantidade in self.items.items()
            ],
            "p_notes": (self.notes or "").strip() or None,
        }


@dataclass(frozen=True)
class Order:
    """Pedido como a Equipe enxerga: dados do participante, itens e situacao."""

    id: str
    event_id: str
    order_number: int
    customer_name: str
    team: str
    room: str
    order_status: OrderStatus
    payment_status: PaymentStatus
    total: Decimal
    items: tuple[OrderItemSummary, ...]
    notes: str | None = None
    created_at: datetime | None = None

    @property
    def is_active(self) -> bool:
        """Ainda ocupa a fila da cozinha."""
        return not self.order_status.is_final

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Order":
        itens = row.get("order_items") or row.get("items") or []
        return cls(
            id=str(row.get("id")),
            event_id=str(row.get("event_id")),
            order_number=int(row.get("order_number") or 0),
            customer_name=row.get("customer_name", ""),
            team=row.get("team", ""),
            room=row.get("room", ""),
            order_status=OrderStatus(row.get("order_status", OrderStatus.EM_ESPERA.value)),
            payment_status=PaymentStatus(row.get("payment_status", PaymentStatus.PENDENTE.value)),
            total=to_decimal(row.get("total")),
            items=tuple(
                sorted(
                    (OrderItemSummary.from_dict(item) for item in itens),
                    key=lambda item: item.product_name,
                )
            ),
            notes=row.get("notes"),
            created_at=parse_timestamp(row.get("created_at")),
        )
